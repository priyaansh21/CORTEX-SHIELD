import sqlite3
import json
from datetime import datetime
from .event import Event
from typing import List

class Database:
    def __init__(self, db_path="events.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        # Create events table
        c.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                timestamp TEXT,
                event_type TEXT,
                source TEXT,
                intent TEXT,
                decision TEXT,
                risk_score INTEGER,
                full_json TEXT
            )
        ''')
        # Create system state table for Trust Score
        c.execute('''
            CREATE TABLE IF NOT EXISTS system_state (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        # Init default trust score if not exists
        c.execute("INSERT OR IGNORE INTO system_state (key, value) VALUES ('trust_score', '10')") # Start low
        conn.commit()
        conn.close()

    def get_trust_score(self) -> int:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT value FROM system_state WHERE key='trust_score'")
        row = c.fetchone()
        conn.close()
        return int(row[0]) if row else 10

    def update_trust_score(self, delta: int):
        current = self.get_trust_score()
        new_score = max(0, min(100, current + delta)) # Clamp 0-100
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("UPDATE system_state SET value=? WHERE key='trust_score'", (str(new_score),))
        conn.commit()
        conn.close()

    def save_event(self, event: Event):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        data = event.to_dict()
        c.execute('''
            INSERT INTO events (id, timestamp, event_type, source, intent, decision, risk_score, full_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            event.id,
            event.timestamp.isoformat(),
            event.event_type,
            event.source,
            event.intent,
            event.decision,
            event.risk_score,
            json.dumps(data)
        ))
        conn.commit()
        conn.close()

    def get_recent_events(self, limit=50) -> List[Event]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT full_json FROM events ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = c.fetchall()
        conn.close()
        
        events = []
        for row in rows:
            data = json.loads(row[0])
            # Reconstruct Event object
            e = Event(
                event_type=data['event_type'],
                source=data['source'],
                payload=data['payload'],
                timestamp=datetime.fromisoformat(data['timestamp']),
                id=data['id']
            )
            e.intent = data['intent']
            e.decision = data['decision']
            e.risk_score = data['risk_score']
            e.reasoning = data.get('reasoning', '')
            e.confidence = data.get('confidence', 0.0)
            e.agent_votes = data.get('agent_votes', {}) # Load votes
            events.append(e)
            
        return events[::-1]
