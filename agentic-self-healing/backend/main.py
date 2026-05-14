from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from backend.modules.ingestion import DataIngestionAgent
from backend.modules.data_quality_agent import DataQualityAgent
from backend.modules.drift_detection_agent import DriftDetectionAgent
from backend.modules.root_cause_agent import RootCauseAnalysisAgent
from backend.modules.self_healing_agent import SelfHealingAgent
from backend.modules.alert_module import AlertModule
from backend.modules.learning_agent import LearningAgent
from backend.modules.health_scoring import HealthScoringAgent
from backend.modules.escalation_module import EscalationModule
from backend.services.decision_engine import DecisionEngine
from backend.services.pipeline import ManufacturingPipeline
import os
import asyncio
import json
import pandas as pd
import numpy as np

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


ingestion = DataIngestionAgent()
quality = DataQualityAgent()
drift = DriftDetectionAgent()
root = RootCauseAnalysisAgent()
heal = SelfHealingAgent()
alerts = AlertModule()
learning = LearningAgent()
health = HealthScoringAgent()
escalation = EscalationModule(failure_threshold=3)

engine = DecisionEngine(quality, drift, root, heal, alerts, escalation)
pipeline = ManufacturingPipeline(ingestion, engine, learning, health)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "datasets")

@app.get("/")
def read_root():
    return {"status": "System Online", "agents": "Active"}

@app.get("/datasets")
def get_datasets():
    if not os.path.exists(DATA_DIR):
        return {"datasets": [], "error": f"Directory not found: {DATA_DIR}"}
    files = [f for f in os.listdir(DATA_DIR) if f.endswith(".csv")]
    return {"datasets": files}

@app.get("/alerts")
def get_alerts():
    return {"alerts": alerts.get_recent_alerts(20)}


simulation_state = {
    "active": False,
    "dataset": None,
    "index": 0,
    "data": None
}

@app.get("/api/start-polling/{dataset_name}")
async def start_polling(dataset_name: str):
    file_path = os.path.join(DATA_DIR, dataset_name)
    if not os.path.exists(file_path):
        return {"error": "Dataset not found"}
    
    df = pd.read_csv(file_path)
    simulation_state["active"] = True
    simulation_state["dataset"] = df
    simulation_state["index"] = 0
    return {"status": "Polling session started"}

@app.get("/api/step")
async def get_step():
    if not simulation_state["active"] or simulation_state["dataset"] is None:
        return {"error": "No active simulation"}
    
    idx = simulation_state["index"]
    if idx >= len(simulation_state["dataset"]):
        simulation_state["active"] = False
        return {"status": "Simulation Complete"}
    
    row = simulation_state["dataset"].iloc[idx].to_dict()
    simulation_state["index"] += 1
    
    
    val = row.get("value")
    history_mean = simulation_state["dataset"]["value"].iloc[:idx+1].mean()
    result = engine.process(row, history_mean)
    
    issues = 1 if result["status"] == "error" else 0
    result["health_score"] = health.calculate_score(issues, result.get("drift_detected"))
    
   
    serialized_result = json.loads(pd.Series(result).to_json())
    return serialized_result

@app.websocket("/ws/simulation/{dataset_name}")
async def websocket_endpoint(websocket: WebSocket, dataset_name: str):
    await websocket.accept()
    
    file_path = os.path.join(DATA_DIR, dataset_name)
    if not os.path.exists(file_path):
        await websocket.send_json({"error": f"Dataset not found at {file_path}"})
        await websocket.close()
        return

    async def broadcast(data):
        try:
            
            serialized_data = json.loads(pd.Series(data).to_json())
            await websocket.send_json(serialized_data)
        except Exception as e:
            print(f"WS Error: {e}")

   
    engine.reset()
    await pipeline.run_simulation(file_path, speed=0.05, websocket_callback=broadcast)
    await websocket.send_json({"status": "Simulation Complete"})
    await websocket.close()
