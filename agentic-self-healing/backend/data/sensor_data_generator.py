import numpy as np
import pandas as pd
import random
from loguru import logger
import os

# Configuration
DATASET_DIR = "backend/datasets"
os.makedirs(DATASET_DIR, exist_ok=True)

class SensorDataGenerator:
    def __init__(self, sensor_id="sensor_01", seed=42):
        self.sensor_id = sensor_id
        np.random.seed(seed)
        random.seed(seed)
        self.time_step = 0

    def generate_normal(self, n=1000, mean=50, std=2):
        """Generates normal operating data."""
        data = np.random.normal(mean, std, n)
        return self._to_df(data, "normal")

    def generate_drift(self, n=1000, start_mean=50, drift_rate=0.05, noise_std=2):
        """Generates data with gradual concept drift (wear & tear)."""
        drift = np.linspace(0, drift_rate * n, n)
        data = np.random.normal(start_mean, noise_std, n) + drift
        return self._to_df(data, "drift_wear_tear")

    def generate_sudden_spike(self, n=1000, mean=50, std=2, num_spikes=20, spike_magnitude=20):
        """Generates normal data with sudden spikes."""
        data = np.random.normal(mean, std, n)
        spike_indices = np.random.choice(n, num_spikes, replace=False)
        data[spike_indices] += np.random.choice([-1, 1], num_spikes) * spike_magnitude
        return self._to_df(data, "spikes")

    def generate_frozen_sensor(self, n=1000, mean=50, std=2, freeze_start=500):
        """Generates data that freezes at a specific value halfway."""
        data = np.random.normal(mean, std, n)
        freeze_val = data[freeze_start]
        data[freeze_start:] = freeze_val
        return self._to_df(data, "frozen")

    def generate_missing_values(self, n=1000, mean=50, std=2, missing_ratio=0.1):
        """Generates data with NaN values representing packet loss."""
        data = np.random.normal(mean, std, n)
        # We'll represent missing as None in the raw generation for pandas to handle, 
        # but numpy array can't hold None directly if float. 
        # We will cast to object or use NaN
        data_series = pd.Series(data)
        mask = np.random.choice([True, False], size=n, p=[missing_ratio, 1-missing_ratio])
        data_series[mask] = np.nan
        return self._to_df(data_series.values, "missing_values")

    def _to_df(self, values, condition):
        timestamps = pd.date_range(start="2025-01-01", periods=len(values), freq="S")
        
        # Simulated redundant sensors (with slight variations)
        val_s1 = values
        val_s2 = values + np.random.normal(0, 0.5, len(values))
        val_s3 = values + np.random.normal(0, 0.5, len(values))
        
        # Inject intentional failures in S1 for "redundancy" dataset
        if condition == "redundancy_test":
            mask = np.zeros(len(values), dtype=bool)
            mask[200:400] = True # S1 fails for a period
            val_s1 = pd.Series(val_s1)
            val_s1[mask] = np.nan
            val_s1 = val_s1.values

        df = pd.DataFrame({
            "timestamp": timestamps,
            "sensor_id": self.sensor_id,
            "value_s1": val_s1,
            "value_s2": val_s2,
            "value_s3": val_s3,
            "condition": condition
        })
        return df

    def generate_redundancy_case(self, n=1000, mean=50, std=2):
        """Generates data specifically to test sensor redundancy/failover."""
        data = np.random.normal(mean, std, n)
        return self._to_df(data, "redundancy_test")

    def generate_agentic_switching(self, n=1000, mean=50, std=2):
        """Generates data to test complex agentic sensor switching (S1 fails, then S2 fails)."""
        data = np.random.normal(mean, std, n)
        
        timestamps = pd.date_range(start="2025-01-01", periods=len(data), freq="S")
        val_s1 = data.copy()
        val_s2 = data.copy() + np.random.normal(0, 0.5, len(data))
        val_s3 = data.copy() + np.random.normal(0, 0.5, len(data))
        
        # S1 fails from index 200 onwards
        val_s1 = pd.Series(val_s1)
        mask1 = np.zeros(len(data), dtype=bool)
        mask1[200:] = True
        val_s1[mask1] = np.nan
        val_s1 = val_s1.values
        
        # S2 fails from index 600 onwards
        val_s2 = pd.Series(val_s2)
        mask2 = np.zeros(len(data), dtype=bool)
        mask2[600:] = True
        val_s2[mask2] = np.nan
        val_s2 = val_s2.values

        df = pd.DataFrame({
            "timestamp": timestamps,
            "sensor_id": self.sensor_id,
            "value_s1": val_s1,
            "value_s2": val_s2,
            "value_s3": val_s3,
            "condition": "agentic_switching"
        })
        return df

def generate_all_datasets():
    gen = SensorDataGenerator()
    
    logger.info("Generating datasets...")
    
    datasets = {
        "normal_operation.csv": gen.generate_normal(),
        "drift_wear_tear.csv": gen.generate_drift(),
        "sudden_spikes.csv": gen.generate_sudden_spike(),
        "frozen_sensor.csv": gen.generate_frozen_sensor(),
        "missing_values.csv": gen.generate_missing_values(),
        "sensor_redundancy.csv": gen.generate_redundancy_case(),
        "agentic_sensor_switching.csv": gen.generate_agentic_switching()
    }

    for filename, df in datasets.items():
        path = os.path.join(DATASET_DIR, filename)
        df.to_csv(path, index=False)
        logger.info(f"Saved {filename} to {path}")

if __name__ == "__main__":
    generate_all_datasets()
