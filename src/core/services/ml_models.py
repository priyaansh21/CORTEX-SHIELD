"""
ML MODELS MODULE - Sensors, Not Brains
1. Anomaly Detection Model
2. Text Intelligence Model (NLP)
3. Root-Cause Probability Model

These models INFORM the agent, they do NOT decide.

ML SIGNAL CONTRACT (Non-Negotiable):
- Every signal MUST include: confidence, uncertainty, expires_at, explainability_ref
- If uncertainty is missing → signal is rejected
- confidence + uncertainty ≤ 1.2
"""
import random
import math
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from collections import deque
from dataclasses import dataclass, asdict, field
import statistics


@dataclass
class MLSignal:
    """
    Base ML Signal Contract - All models must output this structure.
    This enforces ML humility.
    """
    signal_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    signal_category: str = "ml_signal"
    signal_type: str = ""
    model_name: str = ""
    model_version: str = "1.0.0"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    confidence: float = 0.0
    uncertainty: float = 0.0  # REQUIRED - signals without this are rejected
    expires_at: str = field(default_factory=lambda: (datetime.now() + timedelta(minutes=5)).isoformat())
    explainability_ref: str = ""  # Reference to explanation
    raw_evidence_ref: str = ""
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def is_valid(self) -> bool:
        """Validate signal meets contract requirements."""
        if self.uncertainty <= 0:
            return False  # Uncertainty is required
        if self.confidence + self.uncertainty > 1.2:
            return False  # Humility constraint
        return True


    """
    1️⃣ Anomaly Detection Model (EWMA-based + Statistical)
    Detects unusual behavior patterns early.
    
    Inputs: Checkout success rate, API latency, Webhook failures, Ticket volume
    Output: anomaly_score (0-1), severity, confidence
    """
    def __init__(self, window_size: int = 50):
        self.window_size = window_size
        self.metric_history: Dict[str, deque] = {}
        self.ewma_values: Dict[str, float] = {}
        self.ewma_alpha = 0.3  # Smoothing factor
    
    def _get_history(self, metric_name: str) -> deque:
        if metric_name not in self.metric_history:
            self.metric_history[metric_name] = deque(maxlen=self.window_size)
        return self.metric_history[metric_name]
    
    def _update_ewma(self, metric_name: str, value: float) -> float:
        """Update Exponentially Weighted Moving Average."""
        if metric_name not in self.ewma_values:
            self.ewma_values[metric_name] = value
        else:
            self.ewma_values[metric_name] = (
                self.ewma_alpha * value + 
                (1 - self.ewma_alpha) * self.ewma_values[metric_name]
            )
        return self.ewma_values[metric_name]
    
    def analyze(self, metric_name: str, value: float) -> Dict:
        """
        Analyze a metric value for anomalies.
        Returns anomaly score, severity, and confidence.
        """
        history = self._get_history(metric_name)
        history.append(value)
        ewma = self._update_ewma(metric_name, value)
        
        # Need at least 10 samples for statistical analysis
        if len(history) < 10:
            return {
                "signal_type": "anomaly",
                "metric": metric_name,
                "value": value,
                "anomaly_score": 0.0,
                "severity": "none",
                "confidence": 0.0,
                "reason": "Insufficient data for analysis",
                "timestamp": datetime.now().isoformat()
            }
        
        # Calculate statistics
        mean = statistics.mean(history)
        stdev = statistics.stdev(history) if len(history) > 1 else 0.1
        
        # Z-score based anomaly detection
        z_score = abs(value - mean) / stdev if stdev > 0 else 0
        
        # EWMA deviation
        ewma_deviation = abs(value - ewma) / (ewma + 0.01)
        
        # Combined anomaly score (0-1)
        anomaly_score = min(1.0, (z_score / 3 + ewma_deviation) / 2)
        
        # Severity classification
        if anomaly_score > 0.8:
            severity = "critical"
        elif anomaly_score > 0.6:
            severity = "high"
        elif anomaly_score > 0.4:
            severity = "medium"
        elif anomaly_score > 0.2:
            severity = "low"
        else:
            severity = "none"
        
        # Confidence increases with more data
        confidence = min(0.95, 0.5 + (len(history) / self.window_size) * 0.45)
        
        return {
            "signal_type": "anomaly",
            "metric": metric_name,
            "value": value,
            "anomaly_score": round(anomaly_score, 3),
            "severity": severity,
            "confidence": round(confidence, 3),
            "z_score": round(z_score, 2),
            "mean": round(mean, 3),
            "ewma": round(ewma, 3),
            "reason": f"Z-score: {z_score:.2f}, EWMA deviation: {ewma_deviation:.2%}",
            "timestamp": datetime.now().isoformat()
        }
    
    def batch_analyze(self, metrics: Dict[str, float]) -> List[Dict]:
        """Analyze multiple metrics at once."""
        results = []
        for name, value in metrics.items():
            result = self.analyze(name, value)
            if result["severity"] != "none":
                results.append(result)
        return results


class TextIntelligenceModel:
    """
    2️⃣ Text Intelligence Model (NLP)
    Understands what merchants are saying.
    
    Inputs: Ticket text, merchant sentiment
    Output: topic clusters, sentiment, key issues
    """
    def __init__(self):
        # Keyword clusters for topic detection
        self.topic_keywords = {
            "checkout_broken": ["checkout", "cart", "payment", "buy", "purchase", "complete order"],
            "api_issues": ["api", "endpoint", "request", "response", "timeout", "500", "error"],
            "authentication": ["login", "auth", "token", "session", "sso", "password", "access"],
            "migration": ["migration", "upgrade", "v3", "new version", "headless", "platform"],
            "performance": ["slow", "latency", "loading", "timeout", "performance", "lag"],
            "webhook": ["webhook", "callback", "notification", "event", "trigger"]
        }
        
        # Sentiment indicators
        self.negative_words = ["broken", "error", "fail", "down", "crash", "bug", "issue", "problem", "wrong", "cannot", "unable", "stuck"]
        self.urgent_words = ["urgent", "critical", "asap", "immediately", "emergency", "production", "live", "customers affected"]
    
    def analyze_text(self, text: str, merchant_id: str = None) -> Dict:
        """
        Analyze a support ticket or merchant message.
        Returns topic, sentiment, urgency, and extracted entities.
        """
        text_lower = text.lower()
        
        # Topic detection
        detected_topics = []
        for topic, keywords in self.topic_keywords.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                detected_topics.append({
                    "topic": topic,
                    "confidence": min(1.0, matches * 0.3)
                })
        
        # Sort by confidence
        detected_topics.sort(key=lambda x: x["confidence"], reverse=True)
        primary_topic = detected_topics[0]["topic"] if detected_topics else "general"
        
        # Sentiment analysis (simple keyword-based)
        negative_count = sum(1 for w in self.negative_words if w in text_lower)
        sentiment_score = max(-1.0, 0.5 - negative_count * 0.2)  # -1 to 0.5
        sentiment = "negative" if sentiment_score < 0 else "neutral" if sentiment_score < 0.3 else "positive"
        
        # Urgency detection
        urgency_count = sum(1 for w in self.urgent_words if w in text_lower)
        urgency = "critical" if urgency_count >= 2 else "high" if urgency_count == 1 else "normal"
        
        # Confidence based on text length and keyword matches
        confidence = min(0.95, 0.4 + len(detected_topics) * 0.15 + min(len(text) / 500, 0.3))
        
        return {
            "signal_type": "ticket_analysis",
            "primary_topic": primary_topic,
            "all_topics": detected_topics[:3],  # Top 3 topics
            "sentiment": sentiment,
            "sentiment_score": round(sentiment_score, 2),
            "urgency": urgency,
            "confidence": round(confidence, 2),
            "merchant_id": merchant_id,
            "text_length": len(text),
            "timestamp": datetime.now().isoformat()
        }
    
    def cluster_tickets(self, tickets: List[Dict]) -> Dict:
        """
        Cluster multiple tickets to find patterns.
        Input: List of {"text": str, "merchant_id": str}
        """
        topic_counts = {}
        urgency_counts = {"critical": 0, "high": 0, "normal": 0}
        merchants_by_topic = {}
        
        for ticket in tickets:
            analysis = self.analyze_text(ticket.get("text", ""), ticket.get("merchant_id"))
            topic = analysis["primary_topic"]
            
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
            urgency_counts[analysis["urgency"]] += 1
            
            if topic not in merchants_by_topic:
                merchants_by_topic[topic] = set()
            if analysis["merchant_id"]:
                merchants_by_topic[topic].add(analysis["merchant_id"])
        
        # Find dominant topic
        dominant_topic = max(topic_counts.items(), key=lambda x: x[1])[0] if topic_counts else "general"
        
        return {
            "signal_type": "ticket_cluster",
            "total_tickets": len(tickets),
            "topic_distribution": topic_counts,
            "dominant_topic": dominant_topic,
            "merchant_count": len(merchants_by_topic.get(dominant_topic, set())),
            "urgency_distribution": urgency_counts,
            "confidence": min(0.95, 0.3 + len(tickets) * 0.05),
            "timestamp": datetime.now().isoformat()
        }


class RootCauseProbabilityModel:
    """
    3️⃣ Root-Cause Probability Model
    Estimates likelihood of each hypothesis based on history.
    
    This BIASES the agent, it does NOT decide.
    """
    def __init__(self):
        # Prior probabilities based on historical patterns
        self.base_priors = {
            "merchant_misconfiguration": 0.35,
            "platform_regression": 0.25,
            "documentation_gap": 0.15,
            "external_dependency": 0.10,
            "migration_artifact": 0.10,
            "unknown": 0.05
        }
        
        # Signal-to-hypothesis associations
        self.signal_hypothesis_map = {
            "CHECKOUT_BROKEN": {"merchant_misconfiguration": 0.4, "platform_regression": 0.3, "migration_artifact": 0.2},
            "API_MISMATCH": {"platform_regression": 0.5, "migration_artifact": 0.3, "documentation_gap": 0.15},
            "AUTH_FAILURE": {"merchant_misconfiguration": 0.4, "platform_regression": 0.3, "external_dependency": 0.2},
            "INFRA_DEGRADATION": {"external_dependency": 0.5, "platform_regression": 0.3, "unknown": 0.15},
            "WEBHOOK_FAILURE": {"merchant_misconfiguration": 0.4, "external_dependency": 0.3, "platform_regression": 0.2}
        }
        
        # Historical outcomes (updated by learning)
        self.hypothesis_accuracy = {h: 0.5 for h in self.base_priors}
    
    def estimate_probabilities(self, signal_type: str, context: Dict = None) -> Dict:
        """
        Estimate probability of each hypothesis given signal type.
        Uses Bayesian-like reasoning.
        """
        # Start with base priors
        probabilities = self.base_priors.copy()
        
        # Update with signal-specific likelihoods
        if signal_type in self.signal_hypothesis_map:
            signal_probs = self.signal_hypothesis_map[signal_type]
            for hypothesis, likelihood in signal_probs.items():
                # Simple Bayesian update approximation
                probabilities[hypothesis] = min(0.95, probabilities[hypothesis] + likelihood * 0.5)
        
        # Adjust by historical accuracy
        for hypothesis in probabilities:
            accuracy_modifier = self.hypothesis_accuracy.get(hypothesis, 0.5)
            probabilities[hypothesis] *= (0.5 + accuracy_modifier)
        
        # Normalize
        total = sum(probabilities.values())
        probabilities = {h: p / total for h, p in probabilities.items()}
        
        # Sort by probability
        sorted_probs = sorted(probabilities.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "signal_type": signal_type,
            "hypothesis_probabilities": dict(sorted_probs),
            "most_likely": sorted_probs[0][0],
            "most_likely_probability": round(sorted_probs[0][1], 3),
            "confidence": round(sorted_probs[0][1] - sorted_probs[1][1], 3) if len(sorted_probs) > 1 else 0.5,
            "timestamp": datetime.now().isoformat()
        }
    
    def update_accuracy(self, hypothesis: str, was_correct: bool):
        """Update hypothesis accuracy based on outcome."""
        if hypothesis in self.hypothesis_accuracy:
            # Moving average update
            current = self.hypothesis_accuracy[hypothesis]
            self.hypothesis_accuracy[hypothesis] = current * 0.9 + (1.0 if was_correct else 0.0) * 0.1


# Global instances
anomaly_model = AnomalyDetectionModel()
text_intel_model = TextIntelligenceModel()
root_cause_model = RootCauseProbabilityModel()
