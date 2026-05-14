import numpy as np
from loguru import logger

class DataQualityAgent:
    def __init__(self, spike_threshold=3.0, freeze_threshold=10):
        self.spike_threshold = spike_threshold
        self.freeze_threshold = freeze_threshold
        self.history = []
        logger.info("Data Quality Agent initialized.")

    def check_quality(self, data_point):
        """
        Checks for:
        1. Missing Values (NaN)
        2. Frozen Sensor (Repeated values)
        3. Sudden Spikes (Z-score inspired)
        """
        value = data_point.get("value")
        
        
        if value is None or np.isnan(value):
            return {"status": "error", "issue": "Missing Value"}

        
        self.history.append(value)
        if len(self.history) > 50:
            self.history.pop(0)

        
        if len(self.history) >= self.freeze_threshold:
            recent = self.history[-self.freeze_threshold:]
            if len(set(recent)) == 1:
                return {"status": "error", "issue": "Frozen Sensor"}

        
        if len(self.history) > 5:
            mean = np.mean(self.history[:-1])
            std = np.std(self.history[:-1]) + 1e-6 
            z_score = abs((value - mean) / std)
            if z_score > self.spike_threshold:
                 return {"status": "error", "issue": "Sudden Spike", "severity": z_score}

        return {"status": "ok"}
