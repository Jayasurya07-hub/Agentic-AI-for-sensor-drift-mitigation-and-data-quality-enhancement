from loguru import logger
from datetime import datetime

class AlertModule:
    def __init__(self):
        self.alerts = []
        logger.info("Alert Module initialized.")

    def generate_alert(self, severity, message, source):
        """
        Generates and stores an alert.
        Severity: INFO, WARNING, CRITICAL
        """
        alert = {
            "timestamp": datetime.now().isoformat(),
            "severity": severity,
            "message": message,
            "source": source
        }
        self.alerts.append(alert)
        
        if len(self.alerts) > 100:
            self.alerts.pop(0)
            
        logger.log(severity.upper() if severity in ["INFO", "WARNING", "CRITICAL"] else "INFO", f"[{source}] {message}")
        return alert

    def get_recent_alerts(self, limit=10):
        return self.alerts[-limit:]
