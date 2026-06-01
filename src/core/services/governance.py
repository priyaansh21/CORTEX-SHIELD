"""
TIER 2: GOVERNANCE & TRUST - Enterprise-Critical Features
4. Policy-as-Code Guardrails
5. Differential Autonomy by Domain
6. Human Trust Scoring (Bidirectional)
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict, field

from .types import AgentReasoning, GovernanceDecision, ProposedAction


class GovernanceService:
    """
    5. AUTHORITY & GOVERNANCE (Decide)
    Purpose: Determine if action is allowed based on confidence and risk.
    Implements: autonomous / human-approval / escalate decisions.
    """
    def __init__(self, autonomy_threshold: float = 0.85):
        self.autonomy_threshold = autonomy_threshold
        self.autonomy_score = 50.0  # Starts at 50/100
        self.decision_history = []
    
    def decide(self, reasoning: AgentReasoning) -> GovernanceDecision:
        """
        5.1 Logic Rules for Governance:
        - Confidence >= threshold AND autonomy_score >= 70 -> ACT
        - Confidence >= 0.6 -> RECOMMEND
        - else -> HOLD
        """
        conf = reasoning.confidence
        
        if conf >= self.autonomy_threshold and self.autonomy_score >= 70:
            decision_type = "ACT"
            approved = True
            justification = f"High confidence ({conf:.0%}) + autonomy score ({self.autonomy_score:.0f}) => autonomous action"
        elif conf >= 0.6:
            decision_type = "RECOMMEND"
            approved = False
            justification = f"Medium confidence ({conf:.0%}). Recommending human review."
        else:
            decision_type = "HOLD"
            approved = False
            justification = f"Low confidence ({conf:.0%}). Holding for more signals."
        
        action = ProposedAction(
            action_type="AUTO_RESOLVE" if approved else "ESCALATE",
            description=f"Based on hypothesis: {reasoning.primary_hypothesis.cause}",
            risk_level="LOW" if conf > 0.8 else "MEDIUM",
            target_team="Support" if approved else "Engineering",
            rollback_strategy="Revert last action"
        )
        
        decision = GovernanceDecision(
            approved=approved,
            decision_type=decision_type,
            justification=justification,
            risk_assessment={"confidence": conf, "autonomy": self.autonomy_score},
            allowed_actions=[action] if approved else []
        )
        
        self.decision_history.append(decision)
        return decision
    
    def adjust_autonomy(self, delta: float):
        """Adjust autonomy score based on outcomes."""
        self.autonomy_score = max(0, min(100, self.autonomy_score + delta))
    
    def get_autonomy_score(self) -> float:
        return self.autonomy_score
    
    def govern(self, reasoning, context=None):
        """Alias for decide() - for backward compatibility."""
        return self.decide(reasoning)


@dataclass
class Policy:
    """A governance policy rule."""
    id: str
    name: str
    condition: str      # Python-evaluable condition
    action: str         # BLOCK, REQUIRE_APPROVAL, ESCALATE, ALLOW
    priority: int       # Higher = evaluated first
    enabled: bool = True


class PolicyEngine:
    """
    4️⃣ Policy-as-Code Guardrails
    Explicit rules written as policies:
    - "Never auto-act if payments involved"
    - "Always escalate when blast radius > N"
    """
    def __init__(self, config_path="data/policies.json"):
        self.config_path = config_path
        self.policies: List[Policy] = self._load_policies()
        self._init_default_policies()
    
    def _load_policies(self) -> List[Policy]:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r") as f:
                    data = json.load(f)
                    return [Policy(**p) for p in data]
            except:
                pass
        return []
    
    def _init_default_policies(self):
        """Initialize default policies if none exist."""
        if not self.policies:
            self.policies = [
                Policy(
                    id="POL-001",
                    name="No Auto-Act on Payments",
                    condition="signal_type in ['CHECKOUT_BROKEN', 'PAYMENT_FAILURE']",
                    action="REQUIRE_APPROVAL",
                    priority=100
                ),
                Policy(
                    id="POL-002",
                    name="Escalate High Blast Radius",
                    condition="blast_radius > 50",
                    action="ESCALATE",
                    priority=90
                ),
                Policy(
                    id="POL-003",
                    name="Block Low Confidence Auto-Actions",
                    condition="confidence < 0.6 and is_autonomous",
                    action="BLOCK",
                    priority=80
                ),
                Policy(
                    id="POL-004",
                    name="Require Approval for Systemic Issues",
                    condition="is_systemic == True",
                    action="REQUIRE_APPROVAL",
                    priority=70
                ),
                Policy(
                    id="POL-005",
                    name="Allow Non-Critical Auto-Actions",
                    condition="severity == 'LOW' and confidence > 0.8",
                    action="ALLOW",
                    priority=10
                )
            ]
            self.save()
    
    def save(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w") as f:
            json.dump([asdict(p) for p in self.policies], f, indent=2)
    
    def evaluate(self, context: Dict) -> Dict:
        """
        Evaluate all policies against context.
        Returns the highest-priority matching policy's action.
        """
        # Sort by priority descending
        sorted_policies = sorted([p for p in self.policies if p.enabled], 
                                  key=lambda x: x.priority, reverse=True)
        
        matched_policies = []
        final_action = "ALLOW"
        
        for policy in sorted_policies:
            try:
                # Safe eval with limited context
                if eval(policy.condition, {"__builtins__": {}}, context):
                    matched_policies.append({
                        "policy_id": policy.id,
                        "policy_name": policy.name,
                        "action": policy.action
                    })
                    # First match (highest priority) determines action  
                    if not final_action or final_action == "ALLOW":
                        final_action = policy.action
                    # Escalate/Block override other actions
                    if policy.action in ["BLOCK", "ESCALATE"]:
                        final_action = policy.action
                        break
            except Exception as e:
                continue
        
        return {
            "final_action": final_action,
            "matched_policies": matched_policies,
            "evaluated_at": datetime.now().isoformat()
        }
    
    def get_all_policies(self) -> List[Dict]:
        """Get all policies for display."""
        return [asdict(p) for p in self.policies]


class DifferentialAutonomy:
    """
    5️⃣ Differential Autonomy by Domain
    Different autonomy levels for different action types.
    """
    def __init__(self, config_path="data/autonomy_config.json"):
        self.config_path = config_path
        self.config = self._load()
    
    def _load(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r") as f:
                    return json.load(f)
            except:
                pass
        # Default autonomy levels by domain
        return {
            "support_messaging": {"autonomy": 0.9, "requires_approval": False},
            "temporary_mitigation": {"autonomy": 0.7, "requires_approval": False},
            "config_changes": {"autonomy": 0.3, "requires_approval": True},
            "engineering_escalation": {"autonomy": 0.8, "requires_approval": False},
            "payment_actions": {"autonomy": 0.0, "requires_approval": True},
            "documentation_updates": {"autonomy": 0.6, "requires_approval": False}
        }
    
    def save(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w") as f:
            json.dump(self.config, f, indent=2)
    
    def get_autonomy_level(self, domain: str) -> Dict:
        """Get autonomy settings for a domain."""
        return self.config.get(domain, {"autonomy": 0.5, "requires_approval": True})
    
    def can_auto_act(self, domain: str, confidence: float) -> bool:
        """Check if autonomous action is allowed for domain."""
        settings = self.get_autonomy_level(domain)
        return (not settings["requires_approval"] and 
                confidence >= settings["autonomy"])
    
    def update_autonomy(self, domain: str, autonomy: float, requires_approval: bool):
        """Update autonomy settings for a domain."""
        self.config[domain] = {
            "autonomy": max(0.0, min(1.0, autonomy)),
            "requires_approval": requires_approval
        }
        self.save()


class HumanTrustScore:
    """
    6️⃣ Bidirectional Human Trust Scoring
    System tracks acceptance rate, humans see system accuracy.
    """
    def __init__(self, db_path="data/trust_scores.json"):
        self.db_path = db_path
        self.data = self._load()
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    return json.load(f)
            except:
                pass
        return {
            "system_to_human": {
                "recommendations_made": 0,
                "recommendations_accepted": 0,
                "overrides": 0
            },
            "human_to_system": {
                "system_predictions": 0,
                "correct_predictions": 0
            }
        }
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump(self.data, f, indent=2)
    
    def record_recommendation(self, accepted: bool):
        """Record whether human accepted system recommendation."""
        self.data["system_to_human"]["recommendations_made"] += 1
        if accepted:
            self.data["system_to_human"]["recommendations_accepted"] += 1
        else:
            self.data["system_to_human"]["overrides"] += 1
        self.save()
    
    def record_prediction_outcome(self, was_correct: bool):
        """Record system prediction accuracy."""
        self.data["human_to_system"]["system_predictions"] += 1
        if was_correct:
            self.data["human_to_system"]["correct_predictions"] += 1
        self.save()
    
    def get_human_acceptance_rate(self) -> float:
        """Get how often humans accept system recommendations."""
        total = self.data["system_to_human"]["recommendations_made"]
        if total == 0:
            return 0.0
        return self.data["system_to_human"]["recommendations_accepted"] / total
    
    def get_system_accuracy(self) -> float:
        """Get system prediction accuracy rate."""
        total = self.data["human_to_system"]["system_predictions"]
        if total == 0:
            return 0.0
        return self.data["human_to_system"]["correct_predictions"] / total
    
    def get_bidirectional_trust_report(self) -> Dict:
        """Get full trust report."""
        return {
            "human_trusts_system": self.get_human_acceptance_rate(),
            "system_accuracy": self.get_system_accuracy(),
            "total_recommendations": self.data["system_to_human"]["recommendations_made"],
            "total_overrides": self.data["system_to_human"]["overrides"],
            "relationship_health": "HEALTHY" if (
                self.get_human_acceptance_rate() > 0.7 and 
                self.get_system_accuracy() > 0.8
            ) else "NEEDS_ATTENTION"
        }


# Global instances
policy_engine = PolicyEngine()
differential_autonomy = DifferentialAutonomy()
human_trust = HumanTrustScore()
