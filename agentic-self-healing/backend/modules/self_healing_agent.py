from loguru import logger
import numpy as np

class SelfHealingAgent:
    def __init__(self):
        logger.info("Self-Healing Agent initialized.")

    def heal(self, diagnosis, current_value, history_mean, raw_sensors=None, active_idx="s1"):
        """
        Applies a fix based on the diagnosis.
        Now includes 'Agentic Switch' if backup sensors are healthy.
        """
        if not diagnosis:
            return None

        root_cause = diagnosis.get("root_cause")
        action_report = {"action": "None", "corrected_value": current_value}

        # Check for Sensor Switch possibility if we have redundancy data
        # We switch if current is failing (missing/frozen) OR if current has a spike and we have a clean backup
        if raw_sensors:
            is_critical = root_cause in ["Sensor Packet Loss / Connection Interruption", "Hardware Hang / Sensor Firmware Crash"]
            is_noisy = root_cause == "Transient Electrical Noise / Physical Impact"
            
            if is_critical or is_noisy:
                for s_id in ["s1", "s2", "s3"]:
                    if s_id != active_idx:
                        val = raw_sensors.get(f"{s_id}_raw")
                        if val is not None and not (isinstance(val, float) and np.isnan(val)):
                            # Only switch for noise if backup is actually "cleaner" (not too far from mean)
                            if is_noisy:
                                if abs(val - history_mean) > 10: # threshold for backup noise
                                    continue
                            
                            action_report["action"] = f"Switch to {s_id.upper()}"
                            action_report["corrected_value"] = val
                            action_report["switch_to"] = s_id
                            logger.info(f"Agentic Healing: Directed shift to {s_id} due to {root_cause}")
                            return action_report

        if root_cause == "Sensor Packet Loss / Connection Interruption":
            action_report["action"] = "Impute with Mean"
            action_report["corrected_value"] = history_mean
            
        elif root_cause == "Hardware Hang / Sensor Firmware Crash":
            action_report["action"] = "sensor_reset_command"
            action_report["corrected_value"] = history_mean 

        elif root_cause == "Transient Electrical Noise / Physical Impact":
            action_report["action"] = "Filter/Smooth Outlier"
            action_report["corrected_value"] = history_mean

        elif root_cause == "Sensor Wear & Tear / Calibration Loss":
            action_report["action"] = "Recalibrate Offset"
            action_report["corrected_value"] = history_mean

        logger.info(f"Self-Healing applied: {action_report['action']}")
        return action_report
