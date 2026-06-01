"""
LIVE FEED MANAGER - Real-Time Public API Integration
Connects to real, safe, read-only public APIs for live data.

Sources:
1. GitHub Status API - Platform health
2. Cloudflare Radar - Internet traffic/errors (simulated with public data)
3. Hacker News API - As proxy for "support tickets"
4. JSONPlaceholder - Mock API for testing
"""
import requests
import random
import time
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from threading import Thread, Lock


@dataclass
class LiveSource:
    """Configuration for a live data source."""
    name: str
    endpoint: str
    poll_interval_sec: int
    source_type: str  # metrics, status, tickets
    enabled: bool = True
    last_poll: str = ""
    status: str = "unknown"


class LiveFeedManager:
    """
    Manages real-time connections to live public APIs.
    Converts raw data into signals for CORTEX-SHIELD.
    """
    def __init__(self):
        self.sources: Dict[str, LiveSource] = {}
        self.signal_buffer: List[Dict] = []
        self.lock = Lock()
        self._init_default_sources()
    
    def _init_default_sources(self):
        """Initialize default public API sources."""
        self.sources = {
            "github_status": LiveSource(
                name="GitHub Status",
                endpoint="https://www.githubstatus.com/api/v2/summary.json",
                poll_interval_sec=30,
                source_type="status"
            ),
            "github_incidents": LiveSource(
                name="GitHub Incidents",
                endpoint="https://www.githubstatus.com/api/v2/incidents/unresolved.json",
                poll_interval_sec=60,
                source_type="incidents"
            ),
            "atlassian_status": LiveSource(
                name="Atlassian Status",
                endpoint="https://status.atlassian.com/api/v2/summary.json",
                poll_interval_sec=45,
                source_type="status"
            ),
            "jsonplaceholder": LiveSource(
                name="Mock Tickets API",
                endpoint="https://jsonplaceholder.typicode.com/posts",
                poll_interval_sec=45,
                source_type="tickets"
            ),
            "hn_top": LiveSource(
                name="HackerNews Feed",
                endpoint="https://hacker-news.firebaseio.com/v0/topstories.json",
                poll_interval_sec=120,
                source_type="activity"
            )
        }
    
    def poll_source(self, source_id: str) -> Optional[Dict]:
        """Poll a single source and convert to signal."""
        if source_id not in self.sources:
            return None
        
        source = self.sources[source_id]
        if not source.enabled:
            return None
        
        try:
            response = requests.get(source.endpoint, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            source.last_poll = datetime.now().isoformat()
            source.status = "healthy"
            
            # Convert based on source type
            if source.source_type == "status":
                return self._convert_status_data(source.name, data)
            elif source.source_type == "incidents":
                return self._convert_incident_data(source.name, data)
            elif source.source_type == "tickets":
                return self._convert_ticket_data(source.name, data)
            elif source.source_type == "activity":
                return self._convert_activity_data(source.name, data)
            
            return None
            
        except Exception as e:
            source.status = f"error: {str(e)[:50]}"
            return {
                "signal_type": "source_error",
                "source": source.name,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _convert_status_data(self, source_name: str, data: Dict) -> Dict:
        """Convert status page data to signal."""
        status = data.get("status", {})
        components = data.get("components", [])
        
        # Count degraded/outage components
        degraded = sum(1 for c in components if c.get("status") != "operational")
        
        severity = "critical" if degraded > 2 else "high" if degraded > 0 else "none"
        
        return {
            "signal_type": "platform_status",
            "source": source_name,
            "overall_status": status.get("indicator", "unknown"),
            "description": status.get("description", ""),
            "total_components": len(components),
            "degraded_components": degraded,
            "severity": severity,
            "ml_anomaly_score": degraded / max(len(components), 1),
            "timestamp": datetime.now().isoformat()
        }
    
    def _convert_incident_data(self, source_name: str, data: Dict) -> List[Dict]:
        """Convert incidents data to signals."""
        incidents = data.get("incidents", [])
        signals = []
        
        for incident in incidents[:5]:  # Limit to 5 latest
            signals.append({
                "signal_type": "active_incident",
                "source": source_name,
                "incident_id": incident.get("id", "unknown"),
                "name": incident.get("name", "Unknown incident"),
                "status": incident.get("status", "unknown"),
                "impact": incident.get("impact", "none"),
                "created_at": incident.get("created_at", ""),
                "severity": "high" if incident.get("impact") == "major" else "medium",
                "timestamp": datetime.now().isoformat()
            })
        
        return signals if signals else None
    
    def _convert_ticket_data(self, source_name: str, data: List) -> Dict:
        """Convert posts/tickets data to aggregated signal."""
        if not data:
            return None
        
        # Sample a few posts as "tickets"
        sample = data[:10] if len(data) > 10 else data
        
        # Simulate ticket analysis
        topics = {}
        for post in sample:
            title = post.get("title", "").lower()
            if "error" in title or "bug" in title:
                topics["errors"] = topics.get("errors", 0) + 1
            elif "api" in title or "request" in title:
                topics["api_issues"] = topics.get("api_issues", 0) + 1
            else:
                topics["general"] = topics.get("general", 0) + 1
        
        return {
            "signal_type": "ticket_volume",
            "source": source_name,
            "total_tickets": len(sample),
            "topic_distribution": topics,
            "severity": "high" if len(sample) > 8 else "medium" if len(sample) > 5 else "low",
            "ml_anomaly_score": min(1.0, len(sample) / 10),
            "timestamp": datetime.now().isoformat()
        }
    
    def _convert_activity_data(self, source_name: str, data: List) -> Dict:
        """Convert activity feed to volume signal."""
        if not data:
            return None
        
        return {
            "signal_type": "activity_volume",
            "source": source_name,
            "item_count": len(data),
            "sample_ids": data[:5] if len(data) > 5 else data,
            "severity": "low",
            "timestamp": datetime.now().isoformat()
        }
    
    def poll_all_sources(self) -> List[Dict]:
        """Poll all enabled sources."""
        signals = []
        for source_id in self.sources:
            result = self.poll_source(source_id)
            if result:
                if isinstance(result, list):
                    signals.extend(result)
                else:
                    signals.append(result)
        
        with self.lock:
            self.signal_buffer.extend(signals)
            # Keep buffer limited
            self.signal_buffer = self.signal_buffer[-100:]
        
        return signals
    
    def get_source_status(self) -> List[Dict]:
        """Get status of all sources."""
        return [asdict(s) for s in self.sources.values()]
    
    def get_buffered_signals(self) -> List[Dict]:
        """Get all buffered signals."""
        with self.lock:
            return list(self.signal_buffer)
    
    def register_source(self, name: str, endpoint: str, 
                        poll_interval: int, source_type: str) -> bool:
        """Register a new live source."""
        source_id = name.lower().replace(" ", "_")
        self.sources[source_id] = LiveSource(
            name=name,
            endpoint=endpoint,
            poll_interval_sec=poll_interval,
            source_type=source_type
        )
        return True
    
    def enable_source(self, source_id: str, enabled: bool):
        """Enable or disable a source."""
        if source_id in self.sources:
            self.sources[source_id].enabled = enabled


# Global instance
live_feed_manager = LiveFeedManager()
