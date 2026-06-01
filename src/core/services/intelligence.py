"""
TIER 1: CORE INTELLIGENCE EVOLUTION - Highest Value Features
1. Causal Reasoning Graph
2. Counterfactual Reasoning
3. Confidence Calibration Engine
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class CausalNode:
    """A node in the causal graph."""
    name: str
    node_type: str  # EVENT, STATE, ACTION
    confidence: float = 1.0
    timestamp: str = ""


@dataclass 
class CausalEdge:
    """An edge representing causation."""
    source: str
    target: str
    strength: float  # 0.0 to 1.0
    evidence_count: int = 1


class CausalReasoningGraph:
    """
    1️⃣ Causal Reasoning Graph
    Builds cause → effect graphs, not just correlations.
    Example: Deployment X → API latency ↑ → Checkout failures → Ticket surge
    """
    def __init__(self, db_path="data/causal_graph.json"):
        self.db_path = db_path
        self.nodes: Dict[str, CausalNode] = {}
        self.edges: List[CausalEdge] = []
        self._load()
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    data = json.load(f)
                    for n in data.get("nodes", []):
                        self.nodes[n["name"]] = CausalNode(**n)
                    for e in data.get("edges", []):
                        self.edges.append(CausalEdge(**e))
            except:
                pass
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        data = {
            "nodes": [asdict(n) for n in self.nodes.values()],
            "edges": [asdict(e) for e in self.edges]
        }
        with open(self.db_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def add_causal_chain(self, chain: List[Tuple[str, str]]):
        """
        Add a causal chain. Each tuple is (event, event_type).
        Example: [("Deployment", "EVENT"), ("API Latency", "STATE"), ("Checkout Fail", "EVENT")]
        """
        for i, (name, node_type) in enumerate(chain):
            if name not in self.nodes:
                self.nodes[name] = CausalNode(
                    name=name,
                    node_type=node_type,
                    timestamp=datetime.now().isoformat()
                )
            
            # Create edge to next node
            if i < len(chain) - 1:
                next_name = chain[i + 1][0]
                existing = next((e for e in self.edges if e.source == name and e.target == next_name), None)
                if existing:
                    existing.evidence_count += 1
                    existing.strength = min(1.0, existing.strength + 0.1)
                else:
                    self.edges.append(CausalEdge(source=name, target=next_name, strength=0.5))
        
        self.save()
    
    def infer_root_cause(self, symptom: str) -> List[Dict]:
        """Trace backwards to find root causes."""
        causes = []
        visited = set()
        
        def trace_back(node_name: str, depth: int = 0):
            if node_name in visited or depth > 5:
                return
            visited.add(node_name)
            
            incoming = [e for e in self.edges if e.target == node_name]
            for edge in incoming:
                source_node = self.nodes.get(edge.source)
                if source_node:
                    causes.append({
                        "cause": edge.source,
                        "effect": node_name,
                        "strength": edge.strength,
                        "evidence_count": edge.evidence_count,
                        "depth": depth
                    })
                    trace_back(edge.source, depth + 1)
        
        trace_back(symptom)
        return sorted(causes, key=lambda x: (-x["strength"], x["depth"]))
    
    def get_chain_visualization(self, root: str) -> str:
        """Get ASCII visualization of causal chain."""
        chain_parts = []
        visited = set()
        
        def traverse(node_name: str):
            if node_name in visited:
                return
            visited.add(node_name)
            
            outgoing = [e for e in self.edges if e.source == node_name]
            for edge in outgoing:
                chain_parts.append(f"{node_name} → {edge.target} ({edge.strength:.0%})")
                traverse(edge.target)
        
        traverse(root)
        return "\n".join(chain_parts) if chain_parts else f"{root} (no downstream effects)"


class CounterfactualEngine:
    """
    2️⃣ Counterfactual Reasoning
    Simulates: what happens if we act vs don't act?
    Shows judgment, supports explainable inaction.
    """
    
    def __init__(self):
        # Historical outcome rates by action type
        self.action_outcomes = {
            "AUTO_FIX": {"success_rate": 0.85, "avg_resolution_time": 5},
            "ESCALATE": {"success_rate": 0.95, "avg_resolution_time": 30},
            "HOLD": {"success_rate": 0.60, "avg_resolution_time": 60},
            "MITIGATE": {"success_rate": 0.75, "avg_resolution_time": 15}
        }
        
        # Deterioration rates when not acting
        self.inaction_rates = {
            "CHECKOUT_BROKEN": 0.8,      # Fast deterioration
            "API_MISMATCH": 0.6,
            "AUTH_FAILURE": 0.5,
            "INFRA_DEGRADATION": 0.9,    # Very fast
            "UNKNOWN": 0.3               # Slow
        }
    
    def simulate_futures(self, signal_type: str, current_affected: int,
                         proposed_action: str, confidence: float) -> Dict:
        """
        Simulate two futures: with action vs without action.
        Returns comparison for decision support.
        """
        # Future WITHOUT action
        deterioration = self.inaction_rates.get(signal_type, 0.5)
        no_action_future = {
            "scenario": "NO_ACTION",
            "projected_affected_1h": int(current_affected * (1 + deterioration)),
            "projected_affected_4h": int(current_affected * (1 + deterioration * 3)),
            "projected_affected_24h": int(current_affected * (1 + deterioration * 10)),
            "risk_of_escalation": min(1.0, deterioration + 0.2),
            "expected_resolution": "Self-resolve possible but uncertain"
        }
        
        # Future WITH action
        action_stats = self.action_outcomes.get(proposed_action, {"success_rate": 0.7, "avg_resolution_time": 20})
        action_future = {
            "scenario": "WITH_ACTION",
            "success_probability": action_stats["success_rate"] * confidence,
            "expected_resolution_minutes": action_stats["avg_resolution_time"],
            "projected_affected_if_success": current_affected,  # No spread
            "projected_affected_if_failure": int(current_affected * (1 + deterioration * 0.5)),
            "expected_resolution": f"Resolution in ~{action_stats['avg_resolution_time']} minutes"
        }
        
        # Recommendation
        action_value = action_future["success_probability"]
        inaction_risk = no_action_future["risk_of_escalation"]
        
        recommendation = "ACT" if action_value > inaction_risk else "HOLD"
        
        return {
            "without_action": no_action_future,
            "with_action": action_future,
            "recommendation": recommendation,
            "reasoning": self._generate_reasoning(no_action_future, action_future, recommendation)
        }
    
    def _generate_reasoning(self, no_action: Dict, with_action: Dict, recommendation: str) -> str:
        """Generate natural language reasoning for the counterfactual."""
        if recommendation == "ACT":
            return (f"Acting is recommended. Without action, affected count could grow to "
                    f"{no_action['projected_affected_4h']} in 4 hours. With action, "
                    f"success probability is {with_action['success_probability']:.0%}.")
        else:
            return (f"Holding is recommended. The situation may self-resolve. "
                    f"Action success probability ({with_action['success_probability']:.0%}) "
                    f"does not sufficiently outweigh inaction risk ({no_action['risk_of_escalation']:.0%}).")


class ConfidenceCalibrationEngine:
    """
    3️⃣ Confidence Calibration Engine
    Recalibrates confidence based on outcomes.
    Prevents long-term overconfidence.
    """
    def __init__(self, db_path="data/calibration.json"):
        self.db_path = db_path
        self.calibration_data = self._load()
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    return json.load(f)
            except:
                pass
        return {
            "predictions": [],         # List of (predicted_confidence, actual_outcome)
            "calibration_error": 0.0,  # Running calibration error
            "adjustment_factor": 1.0   # Multiplier for future confidence
        }
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump(self.calibration_data, f, indent=2)
    
    def record_prediction(self, predicted_confidence: float, was_correct: bool):
        """Record a prediction and its outcome."""
        self.calibration_data["predictions"].append({
            "predicted": predicted_confidence,
            "actual": 1.0 if was_correct else 0.0,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep last 100 predictions
        self.calibration_data["predictions"] = self.calibration_data["predictions"][-100:]
        
        # Recalculate calibration
        self._recalibrate()
        self.save()
    
    def _recalibrate(self):
        """Recalculate calibration error and adjustment factor."""
        predictions = self.calibration_data["predictions"]
        if len(predictions) < 5:
            return
        
        # Calculate calibration error (predicted vs actual accuracy)
        total_predicted = sum(p["predicted"] for p in predictions)
        total_actual = sum(p["actual"] for p in predictions)
        
        avg_predicted = total_predicted / len(predictions)
        avg_actual = total_actual / len(predictions)
        
        self.calibration_data["calibration_error"] = avg_predicted - avg_actual
        
        # Adjustment factor: if overconfident, reduce; if underconfident, increase
        if avg_predicted > 0:
            self.calibration_data["adjustment_factor"] = avg_actual / avg_predicted
        else:
            self.calibration_data["adjustment_factor"] = 1.0
        
        # Bound the adjustment
        self.calibration_data["adjustment_factor"] = max(0.5, min(1.5, self.calibration_data["adjustment_factor"]))
    
    def calibrate(self, raw_confidence: float) -> float:
        """Apply calibration to a raw confidence score."""
        return min(1.0, max(0.0, raw_confidence * self.calibration_data["adjustment_factor"]))
    
    def get_calibration_status(self) -> Dict:
        """Get current calibration status."""
        return {
            "calibration_error": self.calibration_data["calibration_error"],
            "adjustment_factor": self.calibration_data["adjustment_factor"],
            "sample_count": len(self.calibration_data["predictions"]),
            "status": "OVERCONFIDENT" if self.calibration_data["calibration_error"] > 0.1 
                      else "UNDERCONFIDENT" if self.calibration_data["calibration_error"] < -0.1
                      else "WELL_CALIBRATED"
        }


# Global instances
causal_graph = CausalReasoningGraph()
counterfactual_engine = CounterfactualEngine()
calibration_engine = ConfidenceCalibrationEngine()
