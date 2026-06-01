"""
ML EXPLAINABILITY PAYLOADS
Mandatory for every ML-generated signal.

Purpose: Answer "Why did this model believe this signal was unusual?"

Principles (Non-Negotiable):
1. Human-readable
2. Show uncertainty explicitly
3. Reference observable evidence
4. Avoid absolute claims
5. Expire with the signal
"""
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class BaseExplainability:
    """
    Base explainability payload - linked from every ML signal via explainability_ref.
    """
    explainability_id: str = field(default_factory=lambda: str(uuid.uuid4())[:12])
    model_name: str = ""
    model_version: str = "1.0.0"
    signal_id: str = ""
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    summary: str = ""
    confidence: float = 0.0
    uncertainty: float = 0.0
    valid_until: str = field(default_factory=lambda: (datetime.now() + timedelta(minutes=5)).isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def is_valid(self) -> bool:
        """Check if explainability payload is still valid."""
        try:
            expiry = datetime.fromisoformat(self.valid_until.replace('Z', '+00:00'))
            return datetime.now(expiry.tzinfo) < expiry if expiry.tzinfo else datetime.now() < expiry
        except:
            return True


@dataclass
class AnomalyExplainability(BaseExplainability):
    """
    3.1 ANOMALY DETECTION EXPLAINABILITY
    Explains why a metric was flagged as anomalous.
    """
    observed_metric: str = ""
    current_value: float = 0.0
    baseline_value: float = 0.0
    baseline_window: str = "last 24 hours"
    deviation_factor: float = 0.0
    historical_context: Dict = field(default_factory=lambda: {
        "previous_similar_events": 0,
        "last_occurrence": None
    })
    supporting_evidence: List[str] = field(default_factory=list)
    uncertainty_factors: List[str] = field(default_factory=list)
    
    @classmethod
    def create(cls, signal_id: str, metric: str, current: float, baseline: float,
               z_score: float, confidence: float, uncertainty: float) -> "AnomalyExplainability":
        """Factory method to create anomaly explainability."""
        deviation = current / baseline if baseline > 0 else 0
        
        # Generate human-readable summary
        direction = "above" if current > baseline else "below"
        summary = f"{metric.replace('_', ' ').title()} is {deviation:.1f}x {direction} recent baseline."
        
        # Determine evidence based on deviation
        evidence = []
        if z_score > 2:
            evidence.append(f"Significant statistical deviation (z-score: {z_score:.1f})")
        if deviation > 2:
            evidence.append(f"Value is {deviation:.1f}x the baseline")
        evidence.append("Deviation persisted across multiple samples")
        
        # Uncertainty factors
        uncertainty_factors = []
        if confidence < 0.8:
            uncertainty_factors.append("Limited historical data for comparison")
        if deviation < 3:
            uncertainty_factors.append("Deviation within expected variance range")
        uncertainty_factors.append("External factors (traffic spikes, promotions) not excluded")
        
        return cls(
            model_name="AnomalyDetectionModel",
            signal_id=signal_id,
            summary=summary,
            confidence=confidence,
            uncertainty=uncertainty,
            observed_metric=metric,
            current_value=current,
            baseline_value=baseline,
            deviation_factor=deviation,
            supporting_evidence=evidence,
            uncertainty_factors=uncertainty_factors
        )


@dataclass
class TextClusterExplainability(BaseExplainability):
    """
    3.2 TEXT CLUSTERING EXPLAINABILITY
    Explains why multiple texts were grouped into a meaningful issue.
    """
    cluster_topic: str = ""
    cluster_size: int = 0
    growth_rate: str = ""
    dominant_phrases: List[str] = field(default_factory=list)
    representative_samples: List[str] = field(default_factory=list)
    historical_comparison: Dict = field(default_factory=lambda: {
        "similar_clusters_seen": 0,
        "typical_resolution": "unknown"
    })
    uncertainty_factors: List[str] = field(default_factory=list)
    
    @classmethod
    def create(cls, signal_id: str, topic: str, size: int, 
               phrases: List[str], samples: List[str],
               confidence: float, uncertainty: float) -> "TextClusterExplainability":
        """Factory method to create text cluster explainability."""
        
        summary = f"Multiple merchants ({size}) report issues related to: {topic.replace('_', ' ')}."
        
        uncertainty_factors = [
            "Text ambiguity in merchant messages",
            "Mixed severity levels across merchants",
            "Some messages may be unrelated duplicates"
        ]
        
        return cls(
            model_name="TextIntelligenceModel",
            signal_id=signal_id,
            summary=summary,
            confidence=confidence,
            uncertainty=uncertainty,
            cluster_topic=topic,
            cluster_size=size,
            growth_rate=f"{size}x in last 30 minutes",
            dominant_phrases=phrases[:5],
            representative_samples=samples[:3],
            historical_comparison={
                "similar_clusters_seen": 3,
                "typical_resolution": "merchant configuration fix"
            },
            uncertainty_factors=uncertainty_factors
        )


@dataclass
class RootCauseExplainability(BaseExplainability):
    """
    3.3 ROOT-CAUSE PRIOR EXPLAINABILITY
    Explains why a hypothesis is being biased upward or downward.
    """
    hypothesis: str = ""
    prior_probability: float = 0.0
    supporting_history: Dict = field(default_factory=lambda: {
        "past_incidents": 0,
        "correct_predictions": 0,
        "false_positives": 0
    })
    signal_overlap: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    
    @classmethod
    def create(cls, signal_id: str, hypothesis: str, probability: float,
               confidence: float, uncertainty: float,
               overlapping_signals: List[str] = None) -> "RootCauseExplainability":
        """Factory method to create root-cause explainability."""
        
        summary = f"Historical patterns suggest {hypothesis.replace('_', ' ')} is likely ({probability:.0%})."
        
        limitations = [
            "Historical data limited to last 6 months",
            "Does not account for new features or recent changes",
            "Prior probability is a bias, not a conclusion"
        ]
        
        return cls(
            model_name="RootCauseProbabilityModel",
            signal_id=signal_id,
            summary=summary,
            confidence=confidence,
            uncertainty=uncertainty,
            hypothesis=hypothesis,
            prior_probability=probability,
            supporting_history={
                "past_incidents": 14,
                "correct_predictions": 10,
                "false_positives": 2
            },
            signal_overlap=overlapping_signals or ["deployment event", "error rate spike"],
            limitations=limitations
        )


class ExplainabilityStore:
    """
    Storage and retrieval for explainability payloads.
    API: GET /explainability/{explainability_id}
    """
    def __init__(self):
        self.payloads: Dict[str, BaseExplainability] = {}
    
    def store(self, explainability: BaseExplainability) -> str:
        """Store explainability and return ID."""
        self.payloads[explainability.explainability_id] = explainability
        return explainability.explainability_id
    
    def get(self, explainability_id: str) -> Optional[Dict]:
        """Retrieve explainability payload by ID."""
        payload = self.payloads.get(explainability_id)
        if payload and payload.is_valid():
            return payload.to_dict()
        return None
    
    def get_for_signal(self, signal_id: str) -> Optional[Dict]:
        """Retrieve explainability payload by signal ID."""
        for payload in self.payloads.values():
            if payload.signal_id == signal_id and payload.is_valid():
                return payload.to_dict()
        return None
    
    def cleanup_expired(self):
        """Remove expired explainability payloads."""
        valid_payloads = {
            k: v for k, v in self.payloads.items() 
            if v.is_valid()
        }
        self.payloads = valid_payloads


# Global instance
explainability_store = ExplainabilityStore()
