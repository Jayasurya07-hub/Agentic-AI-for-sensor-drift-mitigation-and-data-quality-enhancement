import asyncio
import pandas as pd
from loguru import logger

class ManufacturingPipeline:
    def __init__(self, ingestion, engine, learning, health):
        self.ingestion = ingestion
        self.engine = engine
        self.learning = learning
        self.health = health
        self.running = False

    async def run_simulation(self, dataset_path, speed=0.1, websocket_callback=None):
        """
        Reads a dataset and pushes it through the system step-by-step.
        """
        try:
            df = pd.read_csv(dataset_path)
        except Exception as e:
            logger.error(f"Failed to load dataset: {e}")
            return

        self.running = True
        logger.info(f"Starting simulation with {dataset_path}")

        
        running_values = []

        for _, row in df.iterrows():
            if not self.running:
                break
            
            data_point = row.to_dict()
           
            await self.ingestion.stream_data(data_point)
            
            
            val = data_point.get("value")
            if val is not None and not pd.isna(val):
                running_values.append(val)
            if len(running_values) > 100:
                running_values.pop(0)
            
            history_mean = sum(running_values) / len(running_values) if running_values else 0
            
            
            result = self.engine.process(data_point, history_mean)
            
           
            issues = 0
            if result["status"] == "error": issues = 1
            score = self.health.calculate_score(issues, result.get("drift_detected"))
            result["health_score"] = score
            
            
            if result.get("healing"):
               
                self.learning.update_knowledge(result["diagnosis"]["root_cause"], True)

            
            if websocket_callback:
                await websocket_callback(result)
            
            await asyncio.sleep(speed)
            
        self.running = False
        logger.info("Simulation finished.")

    def stop(self):
        self.running = False
