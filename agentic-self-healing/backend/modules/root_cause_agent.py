from loguru import logger

class RootCauseAnalysisAgent:
    def __init__(self):
        logger.info("Root Cause Analysis Agent initialized.")

    def diagnose(self, issue_report):
        """
        Determines the root cause based on the issue type.
        """
        if not issue_report or issue_report.get("status") == "ok":
            return None

        issue = issue_report.get("issue")
        
        diagnosis = {
            "issue": issue,
            "root_cause": "Unknown",
            "confidence": 0.0
        }

        if issue == "Missing Value":
            diagnosis["root_cause"] = "Sensor Packet Loss / Connection Interruption"
            diagnosis["confidence"] = 0.9
        elif issue == "Frozen Sensor":
            diagnosis["root_cause"] = "Hardware Hang / Sensor Firmware Crash"
            diagnosis["confidence"] = 0.95
        elif issue == "Sudden Spike":
            diagnosis["root_cause"] = "Transient Electrical Noise / Physical Impact"
            diagnosis["confidence"] = 0.8
        elif issue == "Drift Detected":
            diagnosis["root_cause"] = "Sensor Wear & Tear / Calibration Loss"
            diagnosis["confidence"] = 0.85
            
        return diagnosis
