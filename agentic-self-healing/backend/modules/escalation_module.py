import time

class EscalationModule:
    """
    Escalation Agent: Monitors repeated healing failures and escalates to human operators
    if autonomous actions fail to resolve persistent issues.
    """
    def __init__(self, failure_threshold=3):
        self.failure_threshold = failure_threshold
        self.failure_counters = {}  # {component_id: count}
        self.escalation_log = []

    def check_escalation(self, sensor_id: str, current_status: str, healing_action: str = None):
        """
        Checks if the current situation requires escalation.
        """
        if current_status == "ok":
            self.failure_counters[sensor_id] = 0
            return {"escalated": False}

        # Increment failure counter if status is not 'ok'
        self.failure_counters[sensor_id] = self.failure_counters.get(sensor_id, 0) + 1
        
        count = self.failure_counters[sensor_id]
        is_escalated = count >= self.failure_threshold
        
        result = {
            "escalated": is_escalated,
            "failure_count": count,
            "threshold": self.failure_threshold,
            "message": f"Escalated to L2 Support: Repeated failure ({count}/{self.failure_threshold}) on {sensor_id}" if is_escalated else None
        }
        
        if is_escalated:
            self.escalation_log.append({
                "timestamp": time.time(),
                "sensor_id": sensor_id,
                "reason": f"Healing action '{healing_action}' failed {count} times."
            })
            
        return result

    def get_escalation_status(self, sensor_id):
        return self.failure_counters.get(sensor_id, 0)
