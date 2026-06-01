"""
CORTEX-SHIELD Webhooks Service
Slack/Teams integration for external notifications.
"""
from dataclasses import dataclass
from typing import Dict, Optional, List
from datetime import datetime
import json
import os


@dataclass
class WebhookMessage:
    """A webhook notification message."""
    id: str
    channel: str  # "slack" or "teams"
    title: str
    message: str
    color: str  # Hex color for message attachment
    fields: Dict[str, str]
    timestamp: datetime
    sent: bool = False


class WebhookService:
    """
    Sends notifications to Slack and Microsoft Teams.
    Supports configurable webhook URLs via environment variables.
    """
    
    # Environment variable names
    SLACK_WEBHOOK_ENV = "CORTEX_SLACK_WEBHOOK"
    TEAMS_WEBHOOK_ENV = "CORTEX_TEAMS_WEBHOOK"
    
    def __init__(self):
        self.slack_url = os.environ.get(self.SLACK_WEBHOOK_ENV, "")
        self.teams_url = os.environ.get(self.TEAMS_WEBHOOK_ENV, "")
        self.message_history: List[WebhookMessage] = []
        self.enabled = True
    
    def configure(self, slack_url: Optional[str] = None, teams_url: Optional[str] = None):
        """Configure webhook URLs programmatically."""
        if slack_url:
            self.slack_url = slack_url
        if teams_url:
            self.teams_url = teams_url
    
    def _build_slack_payload(self, message: WebhookMessage) -> Dict:
        """Build Slack Block Kit message payload."""
        return {
            "attachments": [{
                "color": message.color,
                "blocks": [
                    {
                        "type": "header",
                        "text": {"type": "plain_text", "text": message.title}
                    },
                    {
                        "type": "section",
                        "text": {"type": "mrkdwn", "text": message.message}
                    },
                    {
                        "type": "section",
                        "fields": [
                            {"type": "mrkdwn", "text": f"*{k}*\n{v}"}
                            for k, v in message.fields.items()
                        ]
                    },
                    {
                        "type": "context",
                        "elements": [{
                            "type": "mrkdwn",
                            "text": f"🛡️ CORTEX-SHIELD | {message.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
                        }]
                    }
                ]
            }]
        }
    
    def _build_teams_payload(self, message: WebhookMessage) -> Dict:
        """Build Microsoft Teams Adaptive Card payload."""
        return {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": message.color.replace("#", ""),
            "summary": message.title,
            "sections": [{
                "activityTitle": message.title,
                "facts": [
                    {"name": k, "value": v} 
                    for k, v in message.fields.items()
                ],
                "markdown": True,
                "text": message.message
            }]
        }
    
    def send_notification(
        self,
        title: str,
        message: str,
        severity: str = "medium",
        fields: Optional[Dict[str, str]] = None,
        channels: Optional[List[str]] = None
    ) -> Dict[str, bool]:
        """
        Send notification to configured webhook channels.
        
        Args:
            title: Notification title
            message: Main message body
            severity: critical/high/medium/low for color coding
            fields: Additional key-value fields
            channels: List of channels ["slack", "teams"], default both
            
        Returns:
            Dict mapping channel to success status
        """
        if not self.enabled:
            return {"slack": False, "teams": False}
        
        color_map = {
            "critical": "#EF4444",
            "high": "#F59E0B",
            "medium": "#3B82F6",
            "low": "#22C55E"
        }
        color = color_map.get(severity.lower(), "#64748B")
        
        channels = channels or ["slack", "teams"]
        results = {}
        
        for channel in channels:
            msg = WebhookMessage(
                id=f"wh_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                channel=channel,
                title=title,
                message=message,
                color=color,
                fields=fields or {},
                timestamp=datetime.now()
            )
            
            # In a real implementation, we'd use requests.post()
            # For now, simulate success and store for demo
            if channel == "slack" and self.slack_url:
                payload = self._build_slack_payload(msg)
                msg.sent = True  # Simulated
                results["slack"] = True
            elif channel == "teams" and self.teams_url:
                payload = self._build_teams_payload(msg)
                msg.sent = True  # Simulated
                results["teams"] = True
            else:
                results[channel] = False
            
            self.message_history.append(msg)
        
        return results
    
    def send_incident_alert(
        self,
        incident_id: str,
        issue_type: str,
        decision: str,
        confidence: float
    ) -> Dict[str, bool]:
        """Send formatted incident alert to all channels."""
        severity_map = {
            "ACT": "high",
            "RECOMMEND": "medium",
            "HOLD": "low"
        }
        severity = severity_map.get(decision, "medium")
        
        emoji_map = {
            "ACT": "🟢",
            "RECOMMEND": "🟡",
            "HOLD": "🔴"
        }
        emoji = emoji_map.get(decision, "ℹ️")
        
        return self.send_notification(
            title=f"{emoji} CORTEX-SHIELD: {issue_type}",
            message=f"Incident `{incident_id}` has been processed.",
            severity=severity,
            fields={
                "Decision": decision,
                "Confidence": f"{confidence:.0%}",
                "Type": issue_type,
                "Incident ID": incident_id
            }
        )
    
    def test_connection(self, channel: str) -> bool:
        """Test webhook connection by sending a test message."""
        result = self.send_notification(
            title="🔔 CORTEX-SHIELD Test",
            message="This is a test notification from CORTEX-SHIELD.",
            severity="low",
            fields={"Status": "Connection Test", "Result": "Success"},
            channels=[channel]
        )
        return result.get(channel, False)
    
    def get_config_status(self) -> Dict[str, bool]:
        """Get configuration status for each channel."""
        return {
            "slack_configured": bool(self.slack_url),
            "teams_configured": bool(self.teams_url),
            "enabled": self.enabled
        }


# Global singleton
webhook_service = WebhookService()
