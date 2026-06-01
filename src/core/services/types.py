
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import time

@dataclass
class SupportSignal:
    """1. SIGNAL INGESTION (Observe)"""
    ticket_id: str
    merchant_id: str
    issue_type: str
    migration_stage: str
    error_pattern: str
    severity: str
    timestamp: float
    affected_count: int
    description: str
    raw_payload: Dict = field(default_factory=dict)

@dataclass
class SituationContext:
    """2. CONTEXT AGGREGATION"""
    situation_id: str
    situation_type: str  # ISOLATED, CLUSTER, VIRAL
    affected_merchants: int
    is_systemic: bool
    related_signals: List[str] = field(default_factory=list)
    similarity_score: float = 0.0

@dataclass
class Hypothesis:
    """3. ROOT CAUSE HYPOTHESIS"""
    cause: str
    confidence: float
    evidence: List[str] # Supporting signal IDs
    blast_radius_est: int
    assumptions: List[str]

@dataclass
class RiskProfile:
    """4. IMPACT & RISK MODELING"""
    financial_risk: str # HIGH, MED, LOW
    trust_risk: str
    operational_risk: str
    reversibility: bool
    confidence_penalty: float

@dataclass
class AgentReasoning:
    primary_hypothesis: Hypothesis
    alternatives: List[Hypothesis]
    confidence: float
    context_summary: str
    risk_profile: Optional[RiskProfile] = None

@dataclass
class ProposedAction:
    """6. ACTION COORDINATION"""
    action_type: str
    description: str
    risk_level: str
    target_team: str
    rollback_strategy: str

@dataclass
class GovernanceDecision:
    """5. AUTHORITY & GOVERNANCE"""
    approved: bool
    decision_type: str # ACT, HOLD, ESCALATE
    justification: str
    risk_assessment: Dict
    allowed_actions: List[ProposedAction] = field(default_factory=list)

@dataclass
class LearningOutcome:
    """9. MEMORY & LEARNING"""
    action_taken: str
    outcome: str 
    confidence_adjustment: float
    current_autonomy_score: float
