"""
CORTEX-SHIELD Predictive Alert Service
Time-series analysis for incident forecasting.
"""
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import math


@dataclass
class PredictiveAlert:
    """A predictive warning about potential incidents."""
    alert_id: str
    predicted_type: str
    probability: float  # 0.0 to 1.0
    time_horizon: str  # e.g. "2 hours", "30 minutes"
    confidence: float
    reasoning: str
    generated_at: datetime


class PredictionEngine:
    """
    Predictive alert engine using time-series pattern analysis.
    Detects recurring patterns and forecasts potential incidents.
    """
    
    def __init__(self):
        self.incident_timeline: List[Dict] = []
        self.hourly_counts: Dict[int, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.daily_patterns: Dict[str, List[float]] = {}
    
    def record_incident(self, incident_type: str, timestamp: Optional[datetime] = None):
        """Record an incident for pattern learning."""
        ts = timestamp or datetime.now()
        self.incident_timeline.append({
            "type": incident_type,
            "timestamp": ts,
            "hour": ts.hour,
            "day_of_week": ts.weekday()
        })
        
        # Update hourly counts
        self.hourly_counts[ts.hour][incident_type] += 1
    
    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate trend direction (-1 to 1)."""
        if len(values) < 2:
            return 0.0
        
        # Simple linear regression slope
        n = len(values)
        x_mean = (n - 1) / 2
        y_mean = sum(values) / n
        
        numerator = sum((i - x_mean) * (v - y_mean) for i, v in enumerate(values))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return 0.0
        
        slope = numerator / denominator
        # Normalize to -1 to 1 range
        max_slope = max(values) - min(values) if values else 1
        return max(-1, min(1, slope / (max_slope + 0.01)))
    
    def _get_recent_counts(self, hours: int = 6) -> Dict[str, List[int]]:
        """Get incident counts per type for recent hours."""
        now = datetime.now()
        cutoff = now - timedelta(hours=hours)
        
        counts = defaultdict(list)
        for h in range(hours):
            hour_ts = now - timedelta(hours=h)
            hour_counts = defaultdict(int)
            
            for inc in self.incident_timeline:
                if abs((inc["timestamp"] - hour_ts).total_seconds()) < 3600:
                    hour_counts[inc["type"]] += 1
            
            for itype in set(inc["type"] for inc in self.incident_timeline):
                counts[itype].append(hour_counts.get(itype, 0))
        
        return counts
    
    def get_predictions(self, horizon_hours: int = 2) -> List[PredictiveAlert]:
        """
        Generate predictive alerts based on current patterns.
        
        Args:
            horizon_hours: How far ahead to predict
            
        Returns:
            List of predictive alerts sorted by probability
        """
        alerts = []
        current_hour = datetime.now().hour
        
        # Analyze each incident type
        incident_types = set(inc["type"] for inc in self.incident_timeline)
        
        for itype in incident_types:
            # Get historical pattern for this hour
            historical_rate = self.hourly_counts.get(current_hour, {}).get(itype, 0)
            next_hour_rate = self.hourly_counts.get((current_hour + 1) % 24, {}).get(itype, 0)
            
            # Get recent trend
            recent = self._get_recent_counts(6)
            type_counts = recent.get(itype, [0])
            trend = self._calculate_trend(type_counts)
            
            # Calculate probability
            # High probability if: increasing trend + historical pattern shows incidents
            base_prob = min(0.9, (historical_rate + next_hour_rate) / 10)
            trend_modifier = 0.3 if trend > 0.3 else (-0.2 if trend < -0.3 else 0)
            
            probability = max(0, min(1, base_prob + trend_modifier))
            
            if probability > 0.3:  # Only alert if reasonably likely
                confidence = 0.7 if len(self.incident_timeline) > 10 else 0.4
                
                reasoning = f"Historical rate: {historical_rate}/hr at this time. "
                if trend > 0:
                    reasoning += f"Upward trend detected (+{trend:.0%}). "
                reasoning += f"Based on {len(self.incident_timeline)} incidents."
                
                alerts.append(PredictiveAlert(
                    alert_id=f"pred_{itype}_{datetime.now().strftime('%H%M')}",
                    predicted_type=itype,
                    probability=probability,
                    time_horizon=f"{horizon_hours} hours",
                    confidence=confidence,
                    reasoning=reasoning,
                    generated_at=datetime.now()
                ))
        
        # Sort by probability
        alerts.sort(key=lambda a: a.probability, reverse=True)
        return alerts
    
    def get_summary(self) -> Dict:
        """Get prediction engine summary statistics."""
        if not self.incident_timeline:
            return {"status": "learning", "incidents_recorded": 0}
        
        type_counts = defaultdict(int)
        for inc in self.incident_timeline:
            type_counts[inc["type"]] += 1
        
        return {
            "status": "active",
            "incidents_recorded": len(self.incident_timeline),
            "types_tracked": len(type_counts),
            "most_common": max(type_counts.items(), key=lambda x: x[1])[0] if type_counts else None,
            "prediction_confidence": "high" if len(self.incident_timeline) > 20 else "learning"
        }


# Global singleton
prediction_engine = PredictionEngine()
