class HealthScoringAgent:
    def __init__(self):
        self.current_score = 100.0

    def calculate_score(self, issues_count, drift_detected):
        """
        Decay score based on issues. Recover slowly if no issues.
        """
        
        penalty = 0
        if issues_count > 0:
            penalty += 10 * issues_count
        if drift_detected:
            penalty += 15
            
        self.current_score -= penalty
        
        
        if penalty == 0:
            self.current_score += 5
            
        
        self.current_score = max(0.0, min(100.0, self.current_score))
        return self.current_score
