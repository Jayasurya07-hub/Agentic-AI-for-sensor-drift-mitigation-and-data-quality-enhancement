# Agentic AI Self-Healing Manufacturing Framework

A simulation of an autonomous monitoring and self-healing system for smart manufacturing sensors. The system detects drift, data quality issues, and failures, and autonomously applies corrective actions using a multi-agent architecture.

## Features
- **Sensor Drift Detection**: Uses `river` (ADWIN) to detect concept drift.
- **Data Quality Monitoring**: Detects missing values, spikes, and frozen sensors.
- **Root Cause Analysis**: Diagnoses issues based on symptom patterns.
- **Self-Healing**: Simulates corrective actions (imputation, recalibration, reset).
- **Real-time Dashboard**: Visualizes sensor streams, health scores, and agent logs.

## Folder Structure
```
/agentic-self-healing/
│
├── backend/
│   ├── main.py                 # FastAPI Entry Point
│   ├── modules/                # Agent Implementations
│   ├── services/               # Orchestration & Pipeline
│   ├── data/                   # Data Generators
│   └── datasets/               # Generated CSV Datasets
│
├── frontend/
│   ├── index.html              # Dashboard
│   ├── script.js               # Logic
│   └── styles.css              # Styling
│
└── requirements.txt            # Dependencies
```

## Setup & Running

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Install Dependencies
```bash
pip install -r backend/requirements.txt
```

### 3. Generate Datasets
The system needs synthetic data to simulate failures.
```bash
python backend/data/sensor_data_generator.py
```

### 4. Run the Backend API
Start the FastAPI server (run from the `agentic-self-healing` root directory):
```bash
uvicorn backend.main:app --reload
```
*The API will be available at `http://localhost:8000`.*

### 5. Run the Frontend
Simply open `frontend/index.html` in your web browser. 
- Select a dataset (e.g., `drift_wear_tear.csv`).
- Click **Start Simulation**.

## Simulation Scenarios
- **Normal Operation**: Baseline behavior.
- **Drift (Wear & Tear)**: Value gradually deviates. System detects drift -> Recalibrates.
- **Sudden Spikes**: Random outliers. System detects -> Filters/Smoothes.
- **Frozen Sensor**: Value gets stuck. System detects -> Resets sensor (simulated).
- **Missing Values**: Data gaps. System detects -> Imputes data.
