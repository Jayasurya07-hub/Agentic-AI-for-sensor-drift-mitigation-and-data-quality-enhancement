from loguru import logger

class LearningAgent:
    def __init__(self):
        
        self.knowledge_base = {} 
        logger.info("Learning Agent initialized.")

    def update_knowledge(self, root_cause, successful):
        """
        Reinforcement Learning-lite: Track success of fixes.
        """
        if root_cause not in self.knowledge_base:
            self.knowledge_base[root_cause] = {"attempts": 0, "successes": 0}
        
        self.knowledge_base[root_cause]["attempts"] += 1
        if successful:
            self.knowledge_base[root_cause]["successes"] += 1
            
    def get_stats(self):
        return self.knowledge_base
