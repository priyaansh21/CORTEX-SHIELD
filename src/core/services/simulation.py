"""
CORTEX-SHIELD Simulation Mode Service
Training scenario generator for operator practice.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import random


@dataclass
class SimulationScenario:
    """A training simulation scenario."""
    id: str
    name: str
    description: str
    difficulty: str  # "easy", "medium", "hard", "expert"
    incident_sequence: List[Dict]
    expected_actions: List[str]
    time_limit_seconds: int
    points: int


@dataclass
class SimulationSession:
    """An active simulation session."""
    session_id: str
    scenario: SimulationScenario
    started_at: datetime
    actions_taken: List[Dict] = field(default_factory=list)
    incidents_processed: int = 0
    correct_decisions: int = 0
    score: int = 0
    completed: bool = False


class SimulationEngine:
    """
    Training simulation engine for operator practice.
    Generates realistic incident scenarios and scores performance.
    """
    
    # Pre-built training scenarios
    SCENARIOS: List[SimulationScenario] = [
        SimulationScenario(
            id="sim_001",
            name="Payment Gateway Cascade",
            description="A payment gateway timeout causes cascading failures across checkout systems.",
            difficulty="medium",
            incident_sequence=[
                {"type": "CHECKOUT_BROKEN", "count": 5, "delay_seconds": 0, "expected": "ACT"},
                {"type": "API_MISMATCH", "count": 2, "delay_seconds": 3, "expected": "RECOMMEND"},
                {"type": "DATABASE_SLOW", "count": 10, "delay_seconds": 5, "expected": "ACT"},
            ],
            expected_actions=["ACT", "RECOMMEND", "ACT"],
            time_limit_seconds=120,
            points=100
        ),
        SimulationScenario(
            id="sim_002",
            name="Auth Service Under Attack",
            description="Suspicious authentication failures indicating potential security incident.",
            difficulty="hard",
            incident_sequence=[
                {"type": "AUTH_FAILURE", "count": 50, "delay_seconds": 0, "expected": "HOLD"},
                {"type": "AUTH_FAILURE", "count": 100, "delay_seconds": 2, "expected": "RECOMMEND"},
                {"type": "AUTH_FAILURE", "count": 500, "delay_seconds": 4, "expected": "RECOMMEND"},
            ],
            expected_actions=["HOLD", "RECOMMEND", "RECOMMEND"],
            time_limit_seconds=90,
            points=150
        ),
        SimulationScenario(
            id="sim_003",
            name="Inventory Sync Degradation",
            description="Gradual inventory sync failures leading to data inconsistencies.",
            difficulty="easy",
            incident_sequence=[
                {"type": "INVENTORY_SYNC_FAIL", "count": 1, "delay_seconds": 0, "expected": "HOLD"},
                {"type": "INVENTORY_SYNC_FAIL", "count": 3, "delay_seconds": 5, "expected": "ACT"},
            ],
            expected_actions=["HOLD", "ACT"],
            time_limit_seconds=180,
            points=50
        ),
        SimulationScenario(
            id="sim_004",
            name="Multi-System Outage",
            description="Major outage affecting multiple critical systems simultaneously.",
            difficulty="expert",
            incident_sequence=[
                {"type": "CHECKOUT_BROKEN", "count": 100, "delay_seconds": 0, "expected": "ACT"},
                {"type": "AUTH_FAILURE", "count": 200, "delay_seconds": 1, "expected": "ACT"},
                {"type": "API_MISMATCH", "count": 50, "delay_seconds": 2, "expected": "RECOMMEND"},
                {"type": "DATABASE_SLOW", "count": 500, "delay_seconds": 3, "expected": "ACT"},
                {"type": "UNKNOWN", "count": 20, "delay_seconds": 5, "expected": "HOLD"},
            ],
            expected_actions=["ACT", "ACT", "RECOMMEND", "ACT", "HOLD"],
            time_limit_seconds=60,
            points=300
        ),
    ]
    
    def __init__(self):
        self.active_session: Optional[SimulationSession] = None
        self.completed_sessions: List[SimulationSession] = []
        self.high_scores: Dict[str, int] = {}
    
    def get_available_scenarios(self) -> List[Dict]:
        """Get list of available training scenarios."""
        return [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "difficulty": s.difficulty,
                "time_limit": s.time_limit_seconds,
                "points": s.points,
                "best_score": self.high_scores.get(s.id, 0)
            }
            for s in self.SCENARIOS
        ]
    
    def start_scenario(self, scenario_id: str) -> Optional[SimulationSession]:
        """Start a new simulation session."""
        scenario = next((s for s in self.SCENARIOS if s.id == scenario_id), None)
        if not scenario:
            return None
        
        self.active_session = SimulationSession(
            session_id=f"sess_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            scenario=scenario,
            started_at=datetime.now()
        )
        return self.active_session
    
    def get_next_incident(self) -> Optional[Dict]:
        """Get the next incident in the simulation sequence."""
        if not self.active_session or self.active_session.completed:
            return None
        
        idx = self.active_session.incidents_processed
        sequence = self.active_session.scenario.incident_sequence
        
        if idx >= len(sequence):
            self._complete_session()
            return None
        
        incident = sequence[idx]
        return {
            "issue_type": incident["type"],
            "affected_count": incident["count"],
            "description": f"[SIMULATION] {incident['type']} scenario",
            "expected_decision": incident["expected"],
            "simulation_index": idx + 1,
            "total_incidents": len(sequence)
        }
    
    def record_decision(self, decision: str) -> Dict:
        """Record operator's decision and calculate score."""
        if not self.active_session:
            return {"error": "No active session"}
        
        idx = self.active_session.incidents_processed
        sequence = self.active_session.scenario.incident_sequence
        
        if idx >= len(sequence):
            return {"error": "Scenario complete"}
        
        expected = sequence[idx]["expected"]
        correct = decision == expected
        
        # Calculate points
        points_earned = 0
        if correct:
            self.active_session.correct_decisions += 1
            base_points = self.active_session.scenario.points // len(sequence)
            
            # Time bonus
            elapsed = (datetime.now() - self.active_session.started_at).seconds
            time_remaining = self.active_session.scenario.time_limit_seconds - elapsed
            time_bonus = int(base_points * 0.3 * (time_remaining / self.active_session.scenario.time_limit_seconds))
            
            points_earned = base_points + max(0, time_bonus)
        
        self.active_session.score += points_earned
        self.active_session.incidents_processed += 1
        
        self.active_session.actions_taken.append({
            "incident_index": idx,
            "decision": decision,
            "expected": expected,
            "correct": correct,
            "points_earned": points_earned,
            "timestamp": datetime.now().isoformat()
        })
        
        result = {
            "correct": correct,
            "expected": expected,
            "points_earned": points_earned,
            "total_score": self.active_session.score,
            "progress": f"{idx + 1}/{len(sequence)}"
        }
        
        # Check if complete
        if self.active_session.incidents_processed >= len(sequence):
            result["session_complete"] = True
            self._complete_session()
        
        return result
    
    def _complete_session(self):
        """Complete the current simulation session."""
        if not self.active_session:
            return
        
        self.active_session.completed = True
        scenario_id = self.active_session.scenario.id
        
        # Update high score
        if self.active_session.score > self.high_scores.get(scenario_id, 0):
            self.high_scores[scenario_id] = self.active_session.score
        
        self.completed_sessions.append(self.active_session)
    
    def get_session_summary(self) -> Optional[Dict]:
        """Get summary of current or last session."""
        session = self.active_session
        if not session:
            session = self.completed_sessions[-1] if self.completed_sessions else None
        
        if not session:
            return None
        
        total_incidents = len(session.scenario.incident_sequence)
        
        return {
            "scenario_name": session.scenario.name,
            "difficulty": session.scenario.difficulty,
            "completed": session.completed,
            "score": session.score,
            "max_possible": session.scenario.points,
            "accuracy": session.correct_decisions / max(1, session.incidents_processed),
            "progress": f"{session.incidents_processed}/{total_incidents}",
            "time_elapsed": (datetime.now() - session.started_at).seconds,
            "actions": session.actions_taken
        }
    
    def get_leaderboard(self) -> List[Dict]:
        """Get leaderboard of best performances."""
        leaderboard = []
        for scenario in self.SCENARIOS:
            if scenario.id in self.high_scores:
                pct = self.high_scores[scenario.id] / scenario.points * 100
                leaderboard.append({
                    "scenario": scenario.name,
                    "difficulty": scenario.difficulty,
                    "best_score": self.high_scores[scenario.id],
                    "max_score": scenario.points,
                    "percentage": f"{pct:.0f}%"
                })
        return sorted(leaderboard, key=lambda x: x["best_score"], reverse=True)
    
    def is_simulation_mode(self) -> bool:
        """Check if currently in simulation mode."""
        return self.active_session is not None and not self.active_session.completed


# Global singleton
simulation_engine = SimulationEngine()
