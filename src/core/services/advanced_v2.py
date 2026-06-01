"""
PART 3: ADVANCED FUNCTIONS (Continued)
5. No-Action Justification Engine
6. Incident Replay Mode
7. Multi-Team Notification Router
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

class NoActionJustificationEngine:
    """
    5️⃣ No-Action Justification Engine
    When system does nothing, produces a formal explanation.
    "We chose not to act because confidence < threshold and financial risk > tolerance."
    """
    
    @staticmethod
    def justify_hold(confidence: float, confidence_threshold: float,
                     risk_level: str, risk_tolerance: str,
                     conflicting_signals: int = 0) -> Dict:
        """
        Generate formal justification for holding/not acting.
        Returns structured reasoning.
        """
        reasons = []
        
        if confidence < confidence_threshold:
            reasons.append(f"Confidence ({confidence:.0%}) is below threshold ({confidence_threshold:.0%})")
        
        risk_order = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
        if risk_order.get(risk_level, 0) > risk_order.get(risk_tolerance, 1):
            reasons.append(f"Risk level ({risk_level}) exceeds tolerance ({risk_tolerance})")
        
        if conflicting_signals > 0:
            reasons.append(f"{conflicting_signals} conflicting signals detected")
        
        if not reasons:
            reasons.append("Situation requires human judgment")
        
        justification = {
            "decision": "HOLD",
            "reasons": reasons,
            "formal_statement": f"We chose not to act because: {'; '.join(reasons)}.",
            "what_would_change_decision": [
                f"Confidence increases above {confidence_threshold:.0%}",
                f"Risk level reduces to {risk_tolerance} or below",
                "Human explicitly approves action"
            ],
            "timestamp": datetime.now().isoformat()
        }
        
        return justification


class IncidentReplayEngine:
    """
    6️⃣ Incident Replay Mode
    Admins can replay a past incident step-by-step.
    Used for training and audits.
    """
    def __init__(self, db_path="data/replay_snapshots.json"):
        self.db_path = db_path
        self.snapshots = self._load()
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    return json.load(f)
            except:
                pass
        return {}
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump(self.snapshots, f, indent=2)
    
    def record_snapshot(self, incident_id: str, step: str, data: Dict):
        """
        Record a step in an incident for replay.
        Steps: SIGNAL, CONTEXT, HYPOTHESIS, RISK, DECISION, ACTION, OUTCOME
        """
        if incident_id not in self.snapshots:
            self.snapshots[incident_id] = {
                "created": datetime.now().isoformat(),
                "steps": []
            }
        
        snapshot = {
            "step": step,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        self.snapshots[incident_id]["steps"].append(snapshot)
        self.save()
    
    def get_incident_timeline(self, incident_id: str) -> List[Dict]:
        """Get all steps for an incident in order."""
        if incident_id in self.snapshots:
            return self.snapshots[incident_id]["steps"]
        return []
    
    def replay_step(self, incident_id: str, step_index: int) -> Optional[Dict]:
        """Get a specific step from an incident."""
        timeline = self.get_incident_timeline(incident_id)
        if 0 <= step_index < len(timeline):
            return timeline[step_index]
        return None
    
    def list_incidents(self) -> List[str]:
        """List all recorded incident IDs."""
        return list(self.snapshots.keys())


@dataclass
class TeamNotification:
    team: str
    message: str
    urgency: str
    context_level: str


class MultiTeamRouter:
    """
    7️⃣ Multi-Team Notification Router
    Ensures each team gets appropriate language:
    - Support → Merchant-safe language
    - Engineering → Technical context
    - Docs → Content gaps
    """
    
    def __init__(self):
        self.notification_log = []
    
    def route_notification(self, signal_type: str, hypothesis: str, 
                           confidence: float, decision: str,
                           affected_count: int) -> Dict[str, TeamNotification]:
        """
        Generate team-specific notifications.
        Returns Dict with support, engineering, docs keys.
        """
        notifications = {}
        
        # Support Team - Merchant-safe language
        if decision in ["RECOMMEND", "HOLD"]:
            support_msg = self._generate_support_message(signal_type, affected_count, confidence)
            notifications["support"] = TeamNotification(
                team="Support",
                message=support_msg,
                urgency="MEDIUM" if affected_count > 10 else "LOW",
                context_level="MERCHANT_SAFE"
            )
        
        # Engineering Team - Technical context
        if decision in ["RECOMMEND", "ESCALATE"]:
            eng_msg = self._generate_engineering_message(signal_type, hypothesis, confidence)
            notifications["engineering"] = TeamNotification(
                team="Engineering",
                message=eng_msg,
                urgency="HIGH" if confidence > 0.8 else "MEDIUM",
                context_level="TECHNICAL"
            )
        
        # Docs Team - Content gaps
        if "DOCUMENTATION" in signal_type.upper() or confidence < 0.6:
            docs_msg = self._generate_docs_message(signal_type, hypothesis)
            notifications["docs"] = TeamNotification(
                team="Documentation",
                message=docs_msg,
                urgency="LOW",
                context_level="CONTENT"
            )
        
        # Log all notifications
        for team, notif in notifications.items():
            self.notification_log.append({
                "timestamp": datetime.now().isoformat(),
                **asdict(notif)
            })
        
        return notifications
    
    def _generate_support_message(self, signal_type: str, affected_count: int, confidence: float) -> str:
        """Generate merchant-safe support message."""
        return (f"We've detected a {signal_type.lower().replace('_', ' ')} affecting "
                f"{affected_count} merchant(s). Our systems are monitoring the situation. "
                f"Estimated resolution confidence: {confidence:.0%}.")
    
    def _generate_engineering_message(self, signal_type: str, hypothesis: str, confidence: float) -> str:
        """Generate technical engineering message."""
        return (f"ALERT: {signal_type} detected. Primary hypothesis: {hypothesis} "
                f"(confidence: {confidence:.0%}). Review recommended.")
    
    def _generate_docs_message(self, signal_type: str, hypothesis: str) -> str:
        """Generate documentation team message."""
        return (f"Potential documentation gap identified related to {signal_type}. "
                f"Review content for: {hypothesis}")
    
    def get_notification_log(self, count: int = 10) -> List[Dict]:
        """Get recent notifications."""
        return self.notification_log[-count:]


# Global instances
no_action_engine = NoActionJustificationEngine()
replay_engine = IncidentReplayEngine()
team_router = MultiTeamRouter()
