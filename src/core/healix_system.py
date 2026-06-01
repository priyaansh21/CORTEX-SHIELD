
from dataclasses import asdict
from .services.types import SupportSignal, AgentReasoning, GovernanceDecision, ProposedAction, LearningOutcome
from .services.ingest import SignalIngestionService
from .services.context import ContextAggregationService
from .services.reasoning import HypothesisEngine
from .services.governance import GovernanceService
from .services.action import ActionCoordinationService
from .services.learning import LearningService, KnowledgeBase

class HealixSystem:
    """
    HEALIX PRIME ORCHESTRATOR
    Connects the 9 Logical Modules (Microservices)
    """
    def __init__(self):
        # Initialize Microservices
        self.kb = KnowledgeBase()
        self.svc_ingest = SignalIngestionService()
        self.svc_context = ContextAggregationService()
        self.svc_reason = HypothesisEngine(self.kb)
        self.svc_govern = GovernanceService()
        self.svc_act = ActionCoordinationService()
        self.svc_learn = LearningService(self.kb)
        
        self.audit_log = []
        
        # Initialize with System Startup Signal
        self.process_signal({
            "issue_type": "SYSTEM_STARTUP",
            "merchant_id": "INTERNAL",
            "affected_count": 0,
            "description": "Healix Prime Orchestrator Online"
        })

    def process_signal(self, raw_data: dict) -> dict:
        # 1. OBSERVE
        signal = self.svc_ingest.ingest(raw_data)
        
        # 2. CONTEXT
        context = self.svc_context.build_context(signal)
        
        # 3. REASON
        reasoning = self.svc_reason.reason(signal, context)
        
        # 4. DECIDE
        decision = self.svc_govern.govern(reasoning, context)
        
        # 6. ACT
        # Logic: If decision allows action, we propose then execute
        # In a real microservice, 'Propose' happens before 'Govern', 
        # but here we govern the *reasoning* to decide if we even generate an action.
        proposed_action = self.svc_act.propose_action(reasoning)
        result = self.svc_act.execute(proposed_action, decision)
        
        # 7. LEARN
        outcome = self.svc_learn.record_outcome(decision.decision_type, signal.issue_type)
        
        # 5. EXPLAIN (Log assembly)
        log_entry = {
            "signal": asdict(signal),
            "context": asdict(context),
            "reasoning": asdict(reasoning),
            "governance": asdict(decision),
            "execution_result": result,
            "outcome": asdict(outcome),
            "status": decision.decision_type if not decision.approved else "EXECUTED"
        }
        self.audit_log.append(log_entry)
        return log_entry

    def get_stats(self):
        return {
            "total_signals": len(self.svc_ingest.signal_buffer),
            "autonomy_score": self.kb.get_autonomy_score()
        }
