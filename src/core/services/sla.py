"""
CORTEX-SHIELD SLA Tracking Service
Response time metrics and SLA compliance monitoring.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import statistics


@dataclass
class SLAMetrics:
    """SLA performance metrics."""
    mttr: float  # Mean Time To Resolve (minutes)
    mtta: float  # Mean Time To Acknowledge (minutes)
    mttd: float  # Mean Time To Detect (minutes)
    sla_compliance: float  # 0.0 to 1.0
    incidents_in_period: int
    breaches: int


@dataclass
class IncidentTimeline:
    """Timeline tracking for a single incident."""
    incident_id: str
    detected_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    sla_target_minutes: int = 60
    priority: str = "P2"


class SLATracker:
    """
    Tracks SLA metrics for incident response.
    Monitors MTTR, MTTA, MTTD and compliance rates.
    """
    
    # SLA targets by priority (minutes)
    SLA_TARGETS = {
        "P1": {"acknowledge": 5, "resolve": 30},    # Critical
        "P2": {"acknowledge": 15, "resolve": 60},   # High
        "P3": {"acknowledge": 30, "resolve": 240},  # Medium
        "P4": {"acknowledge": 60, "resolve": 480},  # Low
    }
    
    def __init__(self):
        self.incidents: Dict[str, IncidentTimeline] = {}
        self.resolved_incidents: List[IncidentTimeline] = []
        self.daily_metrics: Dict[str, SLAMetrics] = {}
    
    def start_incident(
        self, 
        incident_id: str, 
        priority: str = "P2",
        detected_at: Optional[datetime] = None
    ) -> IncidentTimeline:
        """Start tracking a new incident."""
        timeline = IncidentTimeline(
            incident_id=incident_id,
            detected_at=detected_at or datetime.now(),
            priority=priority,
            sla_target_minutes=self.SLA_TARGETS.get(priority, self.SLA_TARGETS["P2"])["resolve"]
        )
        self.incidents[incident_id] = timeline
        return timeline
    
    def acknowledge_incident(self, incident_id: str, ack_time: Optional[datetime] = None) -> bool:
        """Mark incident as acknowledged."""
        if incident_id not in self.incidents:
            return False
        
        self.incidents[incident_id].acknowledged_at = ack_time or datetime.now()
        return True
    
    def resolve_incident(self, incident_id: str, resolve_time: Optional[datetime] = None) -> bool:
        """Mark incident as resolved."""
        if incident_id not in self.incidents:
            return False
        
        incident = self.incidents[incident_id]
        incident.resolved_at = resolve_time or datetime.now()
        
        # Move to resolved list
        self.resolved_incidents.append(incident)
        del self.incidents[incident_id]
        return True
    
    def _calculate_duration(self, start: datetime, end: Optional[datetime]) -> float:
        """Calculate duration in minutes."""
        if not end:
            end = datetime.now()
        return (end - start).total_seconds() / 60
    
    def _check_breach(self, incident: IncidentTimeline) -> Dict[str, bool]:
        """Check if incident breached SLA targets."""
        targets = self.SLA_TARGETS.get(incident.priority, self.SLA_TARGETS["P2"])
        breaches = {}
        
        # Check acknowledge SLA
        if incident.acknowledged_at:
            ack_time = self._calculate_duration(incident.detected_at, incident.acknowledged_at)
            breaches["acknowledge"] = ack_time > targets["acknowledge"]
        
        # Check resolve SLA
        if incident.resolved_at:
            resolve_time = self._calculate_duration(incident.detected_at, incident.resolved_at)
            breaches["resolve"] = resolve_time > targets["resolve"]
        
        return breaches
    
    def get_current_metrics(self, period_hours: int = 24) -> SLAMetrics:
        """
        Calculate SLA metrics for a given period.
        
        Args:
            period_hours: Hours to look back for metrics
            
        Returns:
            SLAMetrics with MTTR, MTTA, compliance, etc.
        """
        cutoff = datetime.now() - timedelta(hours=period_hours)
        
        # Filter resolved incidents in period
        recent = [inc for inc in self.resolved_incidents 
                  if inc.resolved_at and inc.resolved_at > cutoff]
        
        if not recent:
            return SLAMetrics(
                mttr=0, mtta=0, mttd=0,
                sla_compliance=1.0, incidents_in_period=0, breaches=0
            )
        
        # Calculate times
        ttrs = []  # Time to resolve
        ttas = []  # Time to acknowledge
        breach_count = 0
        
        for inc in recent:
            # TTR
            ttr = self._calculate_duration(inc.detected_at, inc.resolved_at)
            ttrs.append(ttr)
            
            # TTA
            if inc.acknowledged_at:
                tta = self._calculate_duration(inc.detected_at, inc.acknowledged_at)
                ttas.append(tta)
            
            # Check breaches
            breaches = self._check_breach(inc)
            if breaches.get("resolve", False):
                breach_count += 1
        
        mttr = statistics.mean(ttrs) if ttrs else 0
        mtta = statistics.mean(ttas) if ttas else 0
        compliance = 1 - (breach_count / len(recent)) if recent else 1.0
        
        return SLAMetrics(
            mttr=round(mttr, 1),
            mtta=round(mtta, 1),
            mttd=round(mttr * 0.1, 1),  # Assume detection is ~10% of resolution
            sla_compliance=round(compliance, 2),
            incidents_in_period=len(recent),
            breaches=breach_count
        )
    
    def get_active_incidents(self) -> List[Dict]:
        """Get currently open incidents with elapsed time."""
        active = []
        now = datetime.now()
        
        for inc in self.incidents.values():
            elapsed = self._calculate_duration(inc.detected_at, now)
            targets = self.SLA_TARGETS.get(inc.priority, self.SLA_TARGETS["P2"])
            
            active.append({
                "incident_id": inc.incident_id,
                "priority": inc.priority,
                "elapsed_minutes": round(elapsed, 1),
                "sla_target": targets["resolve"],
                "at_risk": elapsed > targets["resolve"] * 0.8,
                "breached": elapsed > targets["resolve"],
                "acknowledged": inc.acknowledged_at is not None
            })
        
        return sorted(active, key=lambda x: x["elapsed_minutes"], reverse=True)
    
    def get_sla_gauge_data(self) -> Dict:
        """Get data for SLA gauge visualization."""
        metrics = self.get_current_metrics(24)
        
        return {
            "compliance_pct": metrics.sla_compliance * 100,
            "mttr_minutes": metrics.mttr,
            "mtta_minutes": metrics.mtta,
            "status": "good" if metrics.sla_compliance >= 0.95 else 
                     "warning" if metrics.sla_compliance >= 0.85 else "critical",
            "color": "#22C55E" if metrics.sla_compliance >= 0.95 else
                    "#F59E0B" if metrics.sla_compliance >= 0.85 else "#EF4444"
        }
    
    def format_duration(self, minutes: float) -> str:
        """Format duration as human-readable string."""
        if minutes < 60:
            return f"{minutes:.0f}m"
        elif minutes < 1440:
            return f"{minutes/60:.1f}h"
        else:
            return f"{minutes/1440:.1f}d"


# Global singleton
sla_tracker = SLATracker()

# Simulate some historical data
_sample_incidents = [
    ("INC-H1", "P1", 4, 25),   # Ack 4min, Resolve 25min
    ("INC-H2", "P2", 10, 45),
    ("INC-H3", "P2", 12, 55),
    ("INC-H4", "P3", 20, 180),
    ("INC-H5", "P1", 8, 40),   # SLA breach
]

for inc_id, pri, ack_min, res_min in _sample_incidents:
    now = datetime.now()
    sla_tracker.start_incident(inc_id, pri, now - timedelta(minutes=res_min))
    sla_tracker.acknowledge_incident(inc_id, now - timedelta(minutes=res_min - ack_min))
    sla_tracker.resolve_incident(inc_id, now)
