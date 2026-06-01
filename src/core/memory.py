from typing import List, Dict, Optional
from .event import Event
from .database import Database

class SharedMemory:
    """
    Short-term memory stores recent events.
    Phase 2 Upgrade: Now uses persistent SQLite storage.
    """
    def __init__(self, max_history: int = 100):
        self.db = Database()
        self.max_history = max_history

    def add_event(self, event: Event):
        self.db.save_event(event)

    def get_recent_events(self, count: int = 5) -> List[Event]:
        # Delegate to DB
        # Note: DB returns newest first, so we might need to reverse if logic expects chronological
        events = self.db.get_recent_events(limit=count)
        return events

    def get_events_by_type(self, event_type: str) -> List[Event]:
        # Basic filter (In real app, add SQL query)
        all_events = self.get_recent_events(limit=100)
        return [e for e in all_events if e.event_type == event_type]

