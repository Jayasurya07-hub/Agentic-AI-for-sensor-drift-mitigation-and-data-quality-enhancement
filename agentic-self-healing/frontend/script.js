const ctx = document.getElementById('sensorChart').getContext('2d');
let sensorChart;
let socket;
let isSimulationRunning = false;

const logsContainer = document.getElementById('logs');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');

// Hardcoded backend address to work with file:// protocol
const BACKEND_URL = "http://localhost:8000";
const WS_URL = "ws://localhost:8000";

function initChart() {
    sensorChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Processed Signal',
                data: [],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                fill: true,
                tension: 0.3,
                pointRadius: 0,
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { display: false },
                y: {
                    beginAtZero: false,
                    grid: { color: '#f1f5f9' }
                }
            }
        }
    });
}

async function loadDatasets() {
    try {
        const response = await fetch(`${BACKEND_URL}/datasets`);
        const data = await response.json();
        const select = document.getElementById('datasetSelect');
        select.innerHTML = '';
        data.datasets.forEach(ds => {
            const option = document.createElement('option');
            option.value = ds;
            option.textContent = ds.replace('.csv', '').replace(/_/g, ' ').toUpperCase();
            select.appendChild(option);
        });
    } catch (e) {
        console.error("Backend not reachable", e);
        logMessage("System", "Backend not reachable at localhost:8000.", "CRITICAL");
    }
}

function startSimulation() {
    if (isSimulationRunning) return;

    const dataset = document.getElementById('datasetSelect').value;
    if (!dataset) return;

    sensorChart.data.labels = [];
    sensorChart.data.datasets[0].data = [];
    sensorChart.update();
    logsContainer.innerHTML = '';

    isSimulationRunning = true;
    startBtn.disabled = true;
    stopBtn.disabled = false;

    socket = new WebSocket(`${WS_URL}/ws/simulation/${dataset}`);

    socket.onopen = () => {
        logMessage("System", `Simulation started: ${dataset}`, "INFO");
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        updateDashboard(data);
    };

    socket.onclose = () => {
        isSimulationRunning = false;
        startBtn.disabled = false;
        stopBtn.disabled = true;
        logMessage("System", "Simulation shut down", "INFO");
    };

    socket.onerror = (e) => {
        logMessage("System", "WebSocket Error. Check backend connection.", "WARNING");
    }
}

function stopSimulation() {
    if (socket) {
        socket.close();
    }
}

function updatePipelineStatus(data) {
    const sensors = ['s1', 's2', 's3'];
    sensors.forEach(sid => {
        const el = document.getElementById(`pip-${sid}`);
        if (!el) return;

        const val = data[`${sid}_raw`];
        const isActive = data.active_sensor === sid;

        // Reset classes
        el.className = 'sensor-pip-item';
        if (isActive) el.classList.add('active');

        if (val === null || val === undefined || isNaN(val)) {
            el.classList.add('failed');
        } else if (val < 20 || val > 80) {
            el.classList.add('unhealthy');
        } else {
            el.classList.add('healthy');
        }
    });
}

function updateDashboard(data) {
    if (data.status === "Simulation Complete") return;

    const timestamp = new Date().toLocaleTimeString();
    if (sensorChart.data.labels.length > 50) {
        sensorChart.data.labels.shift();
        sensorChart.data.datasets[0].data.shift();
    }

    sensorChart.data.labels.push(timestamp);

    // Final processed value (healed or switched)
    const finalVal = data.healing ? data.healing.corrected_value : data.original_value;
    sensorChart.data.datasets[0].data.push(finalVal);
    sensorChart.update();

    updatePipelineStatus(data);

    document.getElementById('healthScore').textContent = Math.round(data.health_score || 100);
    document.getElementById('currentValue').textContent = (finalVal !== null && finalVal !== undefined) ? finalVal.toFixed(2) : "N/A";

    highlightAgent('agent-ingestion');

    if (data.status !== "ok") {
        highlightAgent('agent-quality', 'warning');
        const msg = data.quality_check?.status === "error" ?
            `Quality Alert: ${data.quality_check.issue}` :
            "Drift Detected by ADWIN";
        logMessage("Monitor", msg, data.status === "drift" ? "INFO" : "WARNING");

        if (data.status === "drift") highlightAgent('agent-drift', 'warning');
    }

    if (data.escalation) {
        if (data.escalation.escalated) {
            highlightAgent('agent-escalation', 'critical');
            logMessage("Escalation", data.escalation.message, "CRITICAL");
        } else if (data.escalation.failure_count > 0) {
            logMessage("System", `Correction failed (${data.escalation.failure_count}/3). Retrying...`, "WARNING");
        }
    }

    if (data.diagnosis) {
        highlightAgent('agent-root');
        logMessage("Diagnostics", `${data.diagnosis.root_cause} (Conf: ${(data.diagnosis.confidence * 100).toFixed(0)}%)`, "INFO");
    }

    if (data.healing) {
        highlightAgent('agent-healing', 'success');
        logMessage("Self-Healing", `Action: ${data.healing.action}`, "INFO");
        highlightAgent('agent-learning');
    }
}

function highlightAgent(id, type = 'active') {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add('flash');
    setTimeout(() => el.classList.remove('flash'), 500);
}

function logMessage(source, message, severity) {
    const entry = document.createElement('div');
    entry.className = `log-entry ${severity}`;
    entry.innerHTML = `<span style="opacity: 0.5">[${new Date().toLocaleTimeString()}]</span> <strong>${source}:</strong> ${message}`;
    logsContainer.appendChild(entry);
    logsContainer.scrollTop = logsContainer.scrollHeight;
}

window.addEventListener('DOMContentLoaded', () => {
    initChart();
    loadDatasets();
    startBtn.onclick = startSimulation;
    stopBtn.onclick = stopSimulation;
});
