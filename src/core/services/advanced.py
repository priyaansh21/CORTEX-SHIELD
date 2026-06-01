"""
PART 3: ADVANCED FUNCTIONS - Google-Level Features
1. Pattern Memory (Cross-Incident Intelligence)
2. Trust Score per Hypothesis Type
3. Blast Radius Simulator
4. Regret Detection Engine
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict

class PatternMemory:
    """
    1️⃣ Cross-Incident Intelligence
    Remembers past incident patterns across weeks/months.
    Prevents rediscovery of known failure modes.
    """
    def __init__(self, db_path="data/patterns.json"):
        self.db_path = db_path
        self.patterns = self._load()
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    return json.load(f)
            except:
                pass
        return {"incidents": [], "signatures": {}}
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump(self.patterns, f, indent=2)
    
    def record_incident(self, signal_type: str, context_type: str, hypothesis: str, outcome: str):
        """Record an incident pattern for future matching."""
        signature = f"{signal_type}|{context_type}|{hypothesis}"
        
        incident = {
            "timestamp": datetime.now().isoformat(),
            "signal_type": signal_type,
            "context_type": context_type,
            "hypothesis": hypothesis,
            "outcome": outcome,
            "signature": signature
        }
        self.patterns["incidents"].append(incident)
        
        # Track signature frequency
        if signature not in self.patterns["signatures"]:
            self.patterns["signatures"][signature] = {"count": 0, "success": 0, "failure": 0}
        self.patterns["signatures"][signature]["count"] += 1
        if outcome == "RESOLVED":
            self.patterns["signatures"][signature]["success"] += 1
        else:
            self.patterns["signatures"][signature]["failure"] += 1
        
        self.save()
    
    def find_similar(self, signal_type: str, context_type: str) -> List[Dict]:
        """Find similar past incidents."""
        similar = []
        for incident in self.patterns["incidents"][-100:]:  # Last 100
            if incident["signal_type"] == signal_type or incident["context_type"] == context_type:
                similar.append(incident)
        return similar[-5:]  # Return top 5 recent matches
    
    def get_signature_stats(self, signature: str) -> Dict:
        """Get stats for a specific pattern signature."""
        return self.patterns["signatures"].get(signature, {"count": 0, "success": 0, "failure": 0})


class TrustScoreEngine:
    """
    2️⃣ Trust Score per Hypothesis Type
    Tracks how often each hypothesis type was correct.
    Used to bias future reasoning.
    """
    def __init__(self, db_path="data/trust_scores.json"):
        self.db_path = db_path
        self.scores = self._load()
    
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
            json.dump(self.scores, f, indent=2)
    
    def record_outcome(self, hypothesis_type: str, was_correct: bool):
        """Record whether a hypothesis type was correct."""
        if hypothesis_type not in self.scores:
            self.scores[hypothesis_type] = {"correct": 0, "total": 0, "trust": 0.5}
        
        self.scores[hypothesis_type]["total"] += 1
        if was_correct:
            self.scores[hypothesis_type]["correct"] += 1
        
        # Recalculate trust score
        total = self.scores[hypothesis_type]["total"]
        correct = self.scores[hypothesis_type]["correct"]
        self.scores[hypothesis_type]["trust"] = correct / total if total > 0 else 0.5
        
        self.save()
    
    def get_trust(self, hypothesis_type: str) -> float:
        """Get trust score for a hypothesis type (0.0 to 1.0)."""
        if hypothesis_type in self.scores:
            return self.scores[hypothesis_type]["trust"]
        return 0.5  # Default neutral trust
    
    def get_all_scores(self) -> Dict:
        """Get all trust scores."""
        return self.scores


class BlastRadiusSimulator:
    """
    3️⃣ Blast Radius Simulator
    Before action, simulates how many merchants could be affected if wrong.
    """
    def __init__(self):
        # Risk multipliers based on signal type
        self.risk_factors = {
            "CHECKOUT_BROKEN": 0.1,      # Likely isolated
            "API_MISMATCH": 0.7,         # Likely systemic
            "AUTH_FAILURE": 0.4,         # Medium spread
            "INFRA_DEGRADATION": 0.9,    # High spread
            "UNKNOWN": 0.5               # Unknown risk
        }
    
    def simulate(self, signal_type: str, affected_count: int, is_systemic: bool) -> Dict:
        """
        Simulate blast radius.
        Returns: min, expected, max affected merchants
        """
        risk_factor = self.risk_factors.get(signal_type, 0.5)
        if is_systemic:
            risk_factor = min(1.0, risk_factor + 0.3)
        
        # Calculate ranges
        min_affected = affected_count
        expected_affected = int(affected_count * (1 + risk_factor * 5))
        max_affected = int(affected_count * (1 + risk_factor * 20))
        
        return {
            "min": min_affected,
            "expected": expected_affected,
            "max": max_affected,
            "risk_factor": risk_factor,
            "warning": max_affected > 50,
            "severity": "HIGH" if max_affected > 100 else "MEDIUM" if max_affected > 20 else "LOW"
        }


class RegretDetectionEngine:
    """
    4️⃣ Regret Detection Engine
    If an action worsens metrics, marks as regret event.
    Reduces autonomy and flags for review.
    """
    def __init__(self, db_path="data/regrets.json"):
        self.db_path = db_path
        self.regrets = self._load()
        self.autonomy_penalty = 0.0
    
    def _load(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    data = json.load(f)
                    self.autonomy_penalty = data.get("autonomy_penalty", 0.0)
                    return data.get("events", [])
            except:
                pass
        return []
    
    def save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w") as f:
            json.dump({"events": self.regrets, "autonomy_penalty": self.autonomy_penalty}, f, indent=2)
    
    def record_regret(self, decision_id: str, action_taken: str, impact: str, reason: str):
        """Record a regret event when action worsens situation."""
        regret = {
            "timestamp": datetime.now().isoformat(),
            "decision_id": decision_id,
            "action_taken": action_taken,
            "impact": impact,
            "reason": reason
        }
        self.regrets.append(regret)
        
        # Increase autonomy penalty
        self.autonomy_penalty = min(0.5, self.autonomy_penalty + 0.05)
        
        self.save()
        return regret
    
    def get_autonomy_modifier(self) -> float:
        """Get current autonomy penalty (negative modifier)."""
        return -self.autonomy_penalty
    
    def get_recent_regrets(self, count: int = 5) -> List[Dict]:
        """Get recent regret events."""
        return self.regrets[-count:]
    
    def should_block_autonomy(self) -> bool:
        """Check if autonomy should be blocked due to regrets."""
        return self.autonomy_penalty > 0.3


# Global instances
pattern_memory = PatternMemory()
trust_engine = TrustScoreEngine()
blast_simulator = BlastRadiusSimulator()
regret_engine = RegretDetectionEngine()
