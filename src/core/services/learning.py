
import os
import json
from .types import LearningOutcome

class KnowledgeBase:
    """
    3.9 MEMORY & LEARNING MODULE (Learn)
    Purpose: Improve future decisions without retraining models.
    """
    def __init__(self, db_path="data/memory.json"):
        self.db_path = db_path
        self.memory = self._load()
        
    def _load(self):
        if not os.path.exists(self.db_path):
            return {"confidence_modifiers": {}, "global_autonomy_score": 50.0}
        try:
            with open(self.db_path, "r") as f:
                return json.load(f)
        except:
            return {"confidence_modifiers": {}, "global_autonomy_score": 50.0}
            
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump(self.memory, f, indent=2)

    def get_modifier(self, issue_type: str) -> float:
        return self.memory["confidence_modifiers"].get(issue_type, 0.0)
        
    def update_modifier(self, issue_type: str, delta: float):
        curr = self.memory["confidence_modifiers"].get(issue_type, 0.0)
        # Cap logic could go here
        self.memory["confidence_modifiers"][issue_type] = curr + delta
        self.save()
        
    def get_autonomy_score(self) -> float:
        return self.memory["global_autonomy_score"]
        
    def update_autonomy(self, delta: float):
        self.memory["global_autonomy_score"] = max(0, min(100, self.memory["global_autonomy_score"] + delta))
        self.save()

class LearningService:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    def record_outcome(self, decision_type: str, issue_type: str) -> LearningOutcome:
        """
        9.1 Record Outcome
        Tracking 'Regret' and adjusting confidence.
        """
        if decision_type == "ACT":
             # Success! Reinforce
             self.kb.update_modifier(issue_type, +0.05)
             self.kb.update_autonomy(+2.5)
             return LearningOutcome("Auto-Fix", "RESOLVED", +0.05, self.kb.get_autonomy_score())
             
        elif decision_type == "HOLD":
             # Neutral
             return LearningOutcome("Hold", "PENDING", 0.0, self.kb.get_autonomy_score())
             
        # Escalate usually means we handled a crisis well so small bump
        return LearningOutcome("Escalate", "RESOLVED", +0.01, self.kb.get_autonomy_score())
