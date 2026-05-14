from river import drift
from loguru import logger

class DriftDetectionAgent:
    def __init__(self):
        self.adwin = drift.ADWIN(delta=0.002)
        self.drift_detected = False
        logger.info("Drift Detection Agent initialized (ADWIN).")

    def detect_drift(self, value):
        """Streaming drift detection."""
        if value is None:
            return False
            
        self.adwin.update(value)
        if self.adwin.drift_detected:
            self.drift_detected = True
            logger.warning(f"Drift detected! Value: {value}")
            return True
        return False
