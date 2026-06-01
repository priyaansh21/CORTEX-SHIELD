"""
CORTEX-SHIELD Cost Impact Estimation Service
Business impact calculator for incidents.
"""
from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime, timedelta


@dataclass
class CostEstimate:
    """Business cost estimate for an incident."""
    incident_id: str
    hourly_impact: float  # $/hour
    estimated_duration_hours: float
    total_estimated_cost: float
    affected_users: int
    revenue_at_risk: float
    confidence: str  # "high", "medium", "low"
    breakdown: Dict[str, float]


class CostImpactEstimator:
    """
    Estimates business cost impact of incidents.
    Uses configured revenue rates and historical duration data.
    """
    
    # Default revenue rates per incident type ($/hour)
    DEFAULT_RATES = {
        "CHECKOUT_BROKEN": 50000,      # Payment system = high impact
        "API_MISMATCH": 15000,          # API issues = medium
        "AUTH_FAILURE": 25000,          # Auth = affects all users
        "DATABASE_SLOW": 20000,         # Performance degradation
        "INVENTORY_SYNC_FAIL": 10000,   # Backend sync issues
        "UNKNOWN": 5000                 # Unknown baseline
    }
    
    # Average duration by incident type (hours)
    HISTORICAL_DURATION = {
        "CHECKOUT_BROKEN": 0.5,
        "API_MISMATCH": 1.5,
        "AUTH_FAILURE": 0.75,
        "DATABASE_SLOW": 2.0,
        "INVENTORY_SYNC_FAIL": 1.0,
        "UNKNOWN": 1.0
    }
    
    # Average affected users percentage by type
    AFFECTED_USERS_PCT = {
        "CHECKOUT_BROKEN": 0.15,  # 15% of users
        "API_MISMATCH": 0.25,
        "AUTH_FAILURE": 1.0,      # All users
        "DATABASE_SLOW": 0.40,
        "INVENTORY_SYNC_FAIL": 0.10,
        "UNKNOWN": 0.05
    }
    
    def __init__(self, total_users: int = 100000, daily_revenue: float = 1000000):
        self.total_users = total_users
        self.daily_revenue = daily_revenue
        self.hourly_revenue = daily_revenue / 24
        self.custom_rates: Dict[str, float] = {}
    
    def set_custom_rate(self, incident_type: str, hourly_rate: float):
        """Set custom impact rate for an incident type."""
        self.custom_rates[incident_type] = hourly_rate
    
    def estimate_impact(
        self, 
        incident_id: str, 
        incident_type: str,
        affected_count: Optional[int] = None,
        severity_multiplier: float = 1.0
    ) -> CostEstimate:
        """
        Estimate business impact of an incident.
        
        Args:
            incident_id: Unique incident identifier
            incident_type: Type of incident
            affected_count: Known affected user count (optional)
            severity_multiplier: 0.5 to 2.0 for incident severity
            
        Returns:
            CostEstimate with detailed breakdown
        """
        # Get base rate
        base_rate = self.custom_rates.get(
            incident_type, 
            self.DEFAULT_RATES.get(incident_type, self.DEFAULT_RATES["UNKNOWN"])
        )
        
        # Apply severity multiplier
        adjusted_rate = base_rate * severity_multiplier
        
        # Estimate duration
        duration = self.HISTORICAL_DURATION.get(incident_type, 1.0)
        
        # Calculate affected users
        if affected_count:
            affected = affected_count
        else:
            pct = self.AFFECTED_USERS_PCT.get(incident_type, 0.05)
            affected = int(self.total_users * pct)
        
        # Calculate revenue at risk
        user_revenue = (affected / self.total_users) * self.hourly_revenue
        
        # Total cost estimate
        total_cost = adjusted_rate * duration
        
        # Determine confidence based on data quality
        confidence = "high" if incident_type in self.DEFAULT_RATES else "low"
        if affected_count:
            confidence = "medium" if confidence == "low" else "high"
        
        # Detailed breakdown
        breakdown = {
            "direct_revenue_loss": user_revenue * duration,
            "recovery_cost": adjusted_rate * 0.2,  # 20% of impact
            "reputation_cost": adjusted_rate * 0.1,  # 10% of impact
            "engineering_time": duration * 500,  # $500/hour engineering
        }
        
        return CostEstimate(
            incident_id=incident_id,
            hourly_impact=adjusted_rate,
            estimated_duration_hours=duration,
            total_estimated_cost=total_cost,
            affected_users=affected,
            revenue_at_risk=user_revenue * duration,
            confidence=confidence,
            breakdown=breakdown
        )
    
    def format_currency(self, amount: float) -> str:
        """Format amount as currency string."""
        if amount >= 1000000:
            return f"${amount/1000000:.1f}M"
        elif amount >= 1000:
            return f"${amount/1000:.1f}K"
        else:
            return f"${amount:.0f}"
    
    def get_impact_severity(self, estimate: CostEstimate) -> str:
        """Categorize impact severity based on cost."""
        if estimate.total_estimated_cost >= 50000:
            return "CRITICAL"
        elif estimate.total_estimated_cost >= 20000:
            return "HIGH"
        elif estimate.total_estimated_cost >= 5000:
            return "MEDIUM"
        else:
            return "LOW"
    
    def get_impact_badge_html(self, estimate: CostEstimate) -> str:
        """Generate HTML badge for cost impact display."""
        severity = self.get_impact_severity(estimate)
        color_map = {
            "CRITICAL": "#EF4444",
            "HIGH": "#F59E0B",
            "MEDIUM": "#FBBF24",
            "LOW": "#22C55E"
        }
        color = color_map.get(severity, "#64748B")
        
        return f"""
        <div style="display:inline-flex; align-items:center; gap:8px; 
                    background:rgba({','.join(str(int(color[i:i+2], 16)) for i in (1,3,5))}, 0.15);
                    padding:4px 10px; border-radius:6px; border:1px solid {color}40;">
            <span style="color:{color}; font-weight:600; font-size:0.85em;">💰 {self.format_currency(estimate.total_estimated_cost)}/incident</span>
            <span style="color:#64748B; font-size:0.75em;">({severity})</span>
        </div>
        """


# Global singleton
cost_estimator = CostImpactEstimator()
