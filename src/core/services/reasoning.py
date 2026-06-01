
from typing import List
from ..llm_bridge import neural_core
from .types import SupportSignal, SituationContext, Hypothesis, AgentReasoning

class HypothesisEngine:
    """
    3.3 ROOT CAUSE HYPOTHESIS ENGINE (Reason)
    Purpose: Generate and score multiple explanations.
    """
    def __init__(self, kb):
        self.kb = kb
        
    def reason(self, signal: SupportSignal, context: SituationContext) -> AgentReasoning:
        # 3.3 Logic Rules: Multiple Hypotheses coexist
        
        # LOGIC KERNEL (Hard Deterministic Logic)
        if signal.issue_type == "CHECKOUT_BROKEN" and not context.is_systemic:
            primary = Hypothesis("Merchant API Key Misconfig", 0.95, ["signal_1"], 1, ["Recent config change detected"])
            alts = [Hypothesis("Payment Gateway Outage", 0.05, [], 1000, ["No global alerts"])]
            base_conf = 0.95
        elif signal.issue_type == "API_MISMATCH" and context.is_systemic:
            primary = Hypothesis("V3 Platform Regression", 0.92, ["viral_signal_1"], 120, ["Viral spread detected"])
            alts = [Hypothesis("DDOS Attack", 0.08, [], 5000, ["Traffic analytics normal"])]
            base_conf = 0.92
        elif context.situation_type == "AMBIGUOUS":
             primary = Hypothesis("Transient Latency", 0.45, [], 5, ["Sporadic timeouts"])
             alts = [Hypothesis("ISP Outage", 0.30, [], 50, ["Regional traces mixed"])]
             base_conf = 0.45
        else:
            primary = Hypothesis(f"Generic {signal.issue_type} Anomaly", 0.70, [], 10, ["Standard pattern"])
            alts = []
            base_conf = 0.70

        # ADAPTIVE LEARNING Modifiers
        modifier = self.kb.get_modifier(signal.issue_type)
        final_conf = min(1.0, max(0.0, base_conf + modifier))

        # LLM EXPLAINABILITY
        llm_context = f"Signal: {signal.issue_type}. Context: {context.situation_type}. Systemic: {context.is_systemic}. Logic Hypothesis: {primary.cause}."
        cot_text = neural_core.generate_reasoning(llm_context, system_confidence=final_conf)
        
        if modifier != 0:
            cot_text += f"\n[MEMORY] Adjusted confidence by {modifier:+.2f} based on historical outcomes."

        return AgentReasoning(
            primary_hypothesis=primary,
            alternatives=alts,
            confidence=final_conf,
            context_summary=cot_text
        )
