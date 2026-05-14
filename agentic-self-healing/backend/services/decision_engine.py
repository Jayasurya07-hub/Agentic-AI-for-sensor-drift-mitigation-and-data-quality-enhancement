from loguru import logger

class DecisionEngine:
    def __init__(self, quality_agent, drift_agent, root_cause_agent, healing_agent, alert_agent, escalation_agent):
        self.quality = quality_agent
        self.drift = drift_agent
        self.root_cause = root_cause_agent
        self.healing = healing_agent
        self.alerts = alert_agent
        self.escalation = escalation_agent
        self.active_sensor = "s1"
        logger.info(f"Decision Engine initialized. Active sensor: {self.active_sensor}")

    def reset(self):
        self.active_sensor = "s1"
        logger.info("Decision Engine state reset to S1.")

    def process(self, data_point, history_mean):
        """
        Orchestration logic: 
        Monitor -> Detect -> Alert -> Diagnose -> Heal (Switch Sensor)
        """
        # Inject all raw values into result for frontend health indicators
        results = {
            "s1_raw": data_point.get("s1_raw", data_point.get("value_s1")),
            "s2_raw": data_point.get("s2_raw", data_point.get("value_s2")),
            "s3_raw": data_point.get("s3_raw", data_point.get("value_s3")),
            "active_sensor": self.active_sensor,
            "original_value": data_point.get(f"{self.active_sensor}_raw", data_point.get(f"value_{self.active_sensor}")),
            "status": "ok",
            "quality_check": None,
            "drift_detected": False,
            "diagnosis": None,
            "healing": None,
            "alert": None
        }
        
        # Override data_point value with the one from our active sensor for downstream agents
        data_point["value"] = results["original_value"]

        
        q_res = self.quality.check_quality(data_point)
        results["quality_check"] = q_res
        
        if q_res["status"] == "error":
            results["status"] = "error"
            self.alerts.generate_alert("WARNING", f"Data Quality Issue: {q_res['issue']}", "QualityAgent")
            
            diagnosis = self.root_cause.diagnose(q_res)
            results["diagnosis"] = diagnosis
            
            if diagnosis:
                heal_res = self.healing.heal(
                    diagnosis, 
                    data_point.get("value"), 
                    history_mean,
                    raw_sensors=results,
                    active_idx=self.active_sensor
                )
                results["healing"] = heal_res
                
                if heal_res and "switch_to" in heal_res:
                    self.active_sensor = heal_res["switch_to"]
                    results["active_sensor"] = self.active_sensor # Update current result too
                    logger.warning(f"Engine performing Agentic Switch: New Active Sensor -> {self.active_sensor}")
                
                # Escalation Check
                esc_res = self.escalation.check_escalation(
                    data_point.get("sensor_id", "ST-001"), 
                    results["status"], 
                    heal_res.get("action") if heal_res else "None"
                )
                results["escalation"] = esc_res
                if esc_res["escalated"]:
                    self.alerts.generate_alert("CRITICAL", esc_res["message"], "EscalationAgent")

            return results

        # Drift Check
        drift = self.drift.detect_drift(data_point.get("value"))
        results["drift_detected"] = drift
        
        if drift:
            results["status"] = "drift"
            self.alerts.generate_alert("INFO", "Concept Drift Detected", "DriftAgent")
            
            diagnosis = self.root_cause.diagnose({"issue": "Drift Detected", "status": "drift"})
            results["diagnosis"] = diagnosis
            
            if diagnosis:
                heal_res = self.healing.heal(
                    diagnosis, 
                    data_point.get("value"), 
                    history_mean,
                    raw_sensors=results,
                    active_idx=self.active_sensor
                )
                results["healing"] = heal_res
                
                if heal_res and "switch_to" in heal_res:
                    self.active_sensor = heal_res["switch_to"]
                
                # Escalation Check for drift
                esc_res = self.escalation.check_escalation(
                    data_point.get("sensor_id", "ST-001"), 
                    results["status"], 
                    heal_res.get("action") if heal_res else "None"
                )
                results["escalation"] = esc_res

        # Clear escalation counter if status is ok
        if results["status"] == "ok":
            self.escalation.check_escalation(data_point.get("sensor_id", "ST-001"), "ok")

        return results
