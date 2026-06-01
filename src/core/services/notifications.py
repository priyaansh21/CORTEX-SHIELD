"""
CORTEX-SHIELD Notifications Service
Browser push notifications and audio alerts for critical incidents.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from enum import Enum
import json


class NotificationPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"  
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Notification:
    """Single notification payload."""
    id: str
    title: str
    message: str
    priority: NotificationPriority
    timestamp: datetime
    incident_id: Optional[str] = None
    action_url: Optional[str] = None
    acknowledged: bool = False


class NotificationService:
    """
    Manages browser notifications and audio alerts.
    Integrates with Streamlit via JavaScript injection.
    """
    
    def __init__(self):
        self.notifications: List[Notification] = []
        self.unread_count = 0
        self.audio_enabled = True
        self.browser_enabled = True
    
    def create_notification(
        self,
        title: str,
        message: str,
        priority: NotificationPriority = NotificationPriority.MEDIUM,
        incident_id: Optional[str] = None
    ) -> Notification:
        """Create and store a new notification."""
        notification = Notification(
            id=f"notif_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            title=title,
            message=message,
            priority=priority,
            timestamp=datetime.now(),
            incident_id=incident_id
        )
        self.notifications.append(notification)
        self.unread_count += 1
        return notification
    
    def get_recent(self, limit: int = 10) -> List[Notification]:
        """Get most recent notifications."""
        return sorted(
            self.notifications, 
            key=lambda n: n.timestamp, 
            reverse=True
        )[:limit]
    
    def acknowledge(self, notification_id: str) -> bool:
        """Mark notification as acknowledged."""
        for n in self.notifications:
            if n.id == notification_id:
                n.acknowledged = True
                self.unread_count = max(0, self.unread_count - 1)
                return True
        return False
    
    def acknowledge_all(self) -> int:
        """Mark all notifications as acknowledged."""
        count = 0
        for n in self.notifications:
            if not n.acknowledged:
                n.acknowledged = True
                count += 1
        self.unread_count = 0
        return count
    
    def get_browser_notification_js(self, notification: Notification) -> str:
        """
        Generate JavaScript for browser push notification.
        Returns JS code to inject via Streamlit.
        """
        icon_map = {
            NotificationPriority.CRITICAL: "🚨",
            NotificationPriority.HIGH: "⚠️",
            NotificationPriority.MEDIUM: "ℹ️",
            NotificationPriority.LOW: "📋"
        }
        icon = icon_map.get(notification.priority, "🔔")
        
        js_code = f"""
        <script>
        (function() {{
            if (Notification.permission === 'granted') {{
                new Notification("{icon} {notification.title}", {{
                    body: "{notification.message}",
                    icon: "https://cdn-icons-png.flaticon.com/512/2869/2869449.png",
                    tag: "{notification.id}",
                    requireInteraction: {'true' if notification.priority == NotificationPriority.CRITICAL else 'false'}
                }});
            }} else if (Notification.permission !== 'denied') {{
                Notification.requestPermission();
            }}
        }})();
        </script>
        """
        return js_code
    
    def get_audio_alert_js(self, priority: NotificationPriority) -> str:
        """Generate JavaScript for audio alert based on priority."""
        # Use Web Audio API for tones (no external files needed)
        freq_map = {
            NotificationPriority.CRITICAL: 800,  # High urgent tone
            NotificationPriority.HIGH: 600,
            NotificationPriority.MEDIUM: 400,
            NotificationPriority.LOW: 300
        }
        freq = freq_map.get(priority, 400)
        duration = 0.3 if priority == NotificationPriority.CRITICAL else 0.15
        
        js_code = f"""
        <script>
        (function() {{
            try {{
                const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
                const oscillator = audioCtx.createOscillator();
                const gainNode = audioCtx.createGain();
                
                oscillator.connect(gainNode);
                gainNode.connect(audioCtx.destination);
                
                oscillator.frequency.value = {freq};
                oscillator.type = 'sine';
                gainNode.gain.value = 0.3;
                
                oscillator.start();
                setTimeout(() => oscillator.stop(), {int(duration * 1000)});
            }} catch(e) {{ console.log('Audio not available'); }}
        }})();
        </script>
        """
        return js_code
    
    def get_notification_permission_js(self) -> str:
        """Generate JavaScript to request notification permission."""
        return """
        <script>
        (function() {
            if ('Notification' in window && Notification.permission === 'default') {
                Notification.requestPermission();
            }
        })();
        </script>
        """
    
    def notify_incident(self, decision_type: str, incident_id: str, issue_type: str) -> Notification:
        """Create notification for an incident decision."""
        priority_map = {
            "ACT": NotificationPriority.HIGH,
            "RECOMMEND": NotificationPriority.MEDIUM,
            "HOLD": NotificationPriority.LOW
        }
        priority = priority_map.get(decision_type, NotificationPriority.MEDIUM)
        
        title_map = {
            "ACT": f"🟢 AUTO-ACTION: {issue_type}",
            "RECOMMEND": f"🟡 ESCALATE: {issue_type}",
            "HOLD": f"🔴 HOLD: {issue_type}"
        }
        title = title_map.get(decision_type, f"Incident: {issue_type}")
        
        return self.create_notification(
            title=title,
            message=f"Incident {incident_id} requires attention",
            priority=priority,
            incident_id=incident_id
        )


# Global singleton
notification_service = NotificationService()
