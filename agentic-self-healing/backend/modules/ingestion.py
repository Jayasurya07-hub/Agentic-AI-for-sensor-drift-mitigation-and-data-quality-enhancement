from loguru import logger
import pandas as pd
import asyncio

class DataIngestionAgent:
    def __init__(self):
        self.buffer = []
        logger.info("Data Ingestion Agent initialized.")

    async def stream_data(self, data_point):
        """
        Passes through all sensor values for agentic decision making.
        """
        # Keep raw values for the dashboard
        data_point["s1_raw"] = data_point.get("value_s1")
        data_point["s2_raw"] = data_point.get("value_s2")
        data_point["s3_raw"] = data_point.get("value_s3")
        
        # Default to s1 for initial processing, but let engine switch
        data_point["value"] = data_point.get("value_s1")
        
        self.buffer.append(data_point)
        if len(self.buffer) > 1000:
            self.buffer.pop(0)
            
        return data_point
