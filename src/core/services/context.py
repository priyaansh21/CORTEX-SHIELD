
import time
from .types import SupportSignal, SituationContext

class ContextAggregationService:
    """
    3.2 CONTEXT AGGREGATION MODULE
    Purpose: Transform isolated signals into situations.
    """
    def build_context(self, signal: SupportSignal) -> SituationContext:
        """
        Groups signals by merchant, error signature, and time window.
        """
        # Logic: Simple heuristic for prototype (Production would use Flink/Kafka Streams)
        is_systemic = signal.affected_count > 10
        situation = "ISOLATED"
        
        similarity_score = 0.1
        if signal.affected_count > 50: 
            situation = "VIRAL"
            similarity_score = 0.95
        elif signal.affected_count > 10: 
            situation = "CLUSTER"
            similarity_score = 0.75
        elif signal.issue_type == "UNKNOWN": 
            situation = "AMBIGUOUS"
            similarity_score = 0.3
            
        return SituationContext(
            situation_id=f"CTX-{signal.issue_type[:3]}-{int(time.time())}",
            situation_type=situation,
            affected_merchants=signal.affected_count,
            is_systemic=is_systemic,
            related_signals=[signal.ticket_id],
            similarity_score=similarity_score
        )
