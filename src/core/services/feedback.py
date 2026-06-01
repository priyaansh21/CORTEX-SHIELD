
"""
PHASE 2: Intelligence Upgrades
Operator Feedback System - Thumbs Up/Down on Decisions
"""
import json
import os
from datetime import datetime
from typing import Optional

class FeedbackSystem:
    """
    Tracks operator feedback on AI decisions.
    Used to recalibrate autonomy score and agent weights.
    """
    def __init__(self, db_path="data/feedback.json"):
        self.db_path = db_path
        self.feedback_log = self._load()
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    return json.load(f)
            except:
                pass
        return {"entries": [], "stats": {"positive": 0, "negative": 0, "total": 0}}
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump(self.feedback_log, f, indent=2)
    
    def record_feedback(self, signal_id: str, decision_type: str, is_positive: bool, operator_notes: Optional[str] = None):
        """
        Record operator feedback on a decision.
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "signal_id": signal_id,
            "decision_type": decision_type,
            "feedback": "positive" if is_positive else "negative",
            "notes": operator_notes
        }
        self.feedback_log["entries"].append(entry)
        
        # Update stats
        if is_positive:
            self.feedback_log["stats"]["positive"] += 1
        else:
            self.feedback_log["stats"]["negative"] += 1
        self.feedback_log["stats"]["total"] += 1
        
        self.save()
        return entry
    
    def get_approval_rate(self) -> float:
        total = self.feedback_log["stats"]["total"]
        if total == 0:
            return 1.0  # No feedback = assume good
        return self.feedback_log["stats"]["positive"] / total
    
    def get_recent_feedback(self, count: int = 10):
        return self.feedback_log["entries"][-count:]
    
    def calculate_regret_events(self) -> int:
        """
        Count decisions that were marked negative (regret events).
        """
        return self.feedback_log["stats"]["negative"]

# Global instance
feedback_system = FeedbackSystem()
