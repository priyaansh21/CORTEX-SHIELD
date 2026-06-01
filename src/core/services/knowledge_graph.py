"""
CORTEX-SHIELD Knowledge Graph Service
System relationship mapping and visualization.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional, Tuple
from datetime import datetime
from collections import defaultdict


@dataclass
class Node:
    """A node in the knowledge graph."""
    id: str
    label: str
    node_type: str  # "system", "component", "team", "incident"
    properties: Dict = field(default_factory=dict)


@dataclass
class Edge:
    """An edge connecting two nodes."""
    source: str
    target: str
    relationship: str  # "depends_on", "owns", "caused", "affected"
    weight: float = 1.0


class KnowledgeGraph:
    """
    Knowledge graph for infrastructure and incident relationships.
    Supports Mermaid diagram generation for visualization.
    """
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.incident_connections: Dict[str, Set[str]] = defaultdict(set)
        
        # Initialize default infrastructure
        self._init_default_graph()
    
    def _init_default_graph(self):
        """Initialize with default system topology."""
        # Systems
        systems = [
            ("payment-api", "Payment API", "system"),
            ("auth-service", "Auth Service", "system"),
            ("checkout-ui", "Checkout UI", "system"),
            ("inventory-db", "Inventory DB", "system"),
            ("gateway", "API Gateway", "system"),
            ("redis-cache", "Redis Cache", "system"),
        ]
        
        for sid, label, ntype in systems:
            self.add_node(sid, label, ntype)
        
        # Teams
        teams = [
            ("team-payments", "Payments Team", "team"),
            ("team-auth", "Auth Team", "team"),
            ("team-infra", "Infra Team", "team"),
        ]
        
        for tid, label, ntype in teams:
            self.add_node(tid, label, ntype)
        
        # Dependencies
        deps = [
            ("checkout-ui", "payment-api", "depends_on"),
            ("checkout-ui", "auth-service", "depends_on"),
            ("payment-api", "gateway", "depends_on"),
            ("payment-api", "redis-cache", "depends_on"),
            ("auth-service", "gateway", "depends_on"),
            ("gateway", "inventory-db", "depends_on"),
        ]
        
        for src, tgt, rel in deps:
            self.add_edge(src, tgt, rel)
        
        # Ownership
        ownership = [
            ("team-payments", "payment-api", "owns"),
            ("team-payments", "checkout-ui", "owns"),
            ("team-auth", "auth-service", "owns"),
            ("team-infra", "gateway", "owns"),
            ("team-infra", "inventory-db", "owns"),
            ("team-infra", "redis-cache", "owns"),
        ]
        
        for src, tgt, rel in ownership:
            self.add_edge(src, tgt, rel)
    
    def add_node(self, node_id: str, label: str, node_type: str, 
                 properties: Optional[Dict] = None) -> Node:
        """Add a node to the graph."""
        node = Node(
            id=node_id,
            label=label,
            node_type=node_type,
            properties=properties or {}
        )
        self.nodes[node_id] = node
        return node
    
    def add_edge(self, source: str, target: str, relationship: str, 
                 weight: float = 1.0) -> Edge:
        """Add an edge between nodes."""
        edge = Edge(source=source, target=target, relationship=relationship, weight=weight)
        self.edges.append(edge)
        return edge
    
    def record_incident_impact(self, incident_id: str, issue_type: str, 
                               affected_systems: List[str]):
        """Record which systems an incident affected."""
        # Add incident node
        self.add_node(
            incident_id, 
            f"Incident: {issue_type}", 
            "incident",
            {"issue_type": issue_type, "timestamp": datetime.now().isoformat()}
        )
        
        # Connect to affected systems
        for system in affected_systems:
            if system in self.nodes:
                self.add_edge(incident_id, system, "affected", weight=1.0)
                self.incident_connections[incident_id].add(system)
    
    def get_blast_radius(self, system_id: str) -> List[str]:
        """Get all systems that depend on a given system (blast radius)."""
        dependents = []
        
        for edge in self.edges:
            if edge.target == system_id and edge.relationship == "depends_on":
                dependents.append(edge.source)
                # Recursive: get dependents of dependents
                dependents.extend(self.get_blast_radius(edge.source))
        
        return list(set(dependents))
    
    def get_root_cause_candidates(self, affected_systems: List[str]) -> List[str]:
        """Find potential root cause systems based on dependencies."""
        candidates = set()
        
        for system in affected_systems:
            # Find what this system depends on
            for edge in self.edges:
                if edge.source == system and edge.relationship == "depends_on":
                    candidates.add(edge.target)
        
        return list(candidates)
    
    def get_mermaid_diagram(self, focus_node: Optional[str] = None, 
                            include_incidents: bool = False) -> str:
        """
        Generate Mermaid diagram code for visualization.
        
        Args:
            focus_node: Optional node to highlight
            include_incidents: Whether to include incident nodes
            
        Returns:
            Mermaid diagram code string
        """
        lines = ["graph TD"]
        
        # Style definitions
        lines.append("    classDef system fill:#3B82F6,stroke:#1E40AF,color:#fff")
        lines.append("    classDef team fill:#22C55E,stroke:#15803D,color:#fff")
        lines.append("    classDef incident fill:#EF4444,stroke:#B91C1C,color:#fff")
        lines.append("    classDef focus fill:#A855F7,stroke:#7C3AED,color:#fff")
        
        # Add nodes
        added_nodes = set()
        for node in self.nodes.values():
            if node.node_type == "incident" and not include_incidents:
                continue
            
            shape_start, shape_end = "(", ")"
            if node.node_type == "system":
                shape_start, shape_end = "[", "]"
            elif node.node_type == "team":
                shape_start, shape_end = "{{", "}}"
            elif node.node_type == "incident":
                shape_start, shape_end = "((", "))"
            
            lines.append(f"    {node.id}{shape_start}{node.label}{shape_end}")
            added_nodes.add(node.id)
            
            # Apply class
            if node.id == focus_node:
                lines.append(f"    class {node.id} focus")
            else:
                lines.append(f"    class {node.id} {node.node_type}")
        
        # Add edges
        rel_labels = {
            "depends_on": "depends on",
            "owns": "owns",
            "affected": "affected",
            "caused": "caused"
        }
        
        for edge in self.edges:
            if edge.source not in added_nodes or edge.target not in added_nodes:
                continue
            
            label = rel_labels.get(edge.relationship, edge.relationship)
            arrow = "-->" if edge.relationship != "owns" else "-.->"
            lines.append(f"    {edge.source} {arrow}|{label}| {edge.target}")
        
        return "\n".join(lines)
    
    def get_graph_stats(self) -> Dict:
        """Get graph statistics."""
        node_types = defaultdict(int)
        for node in self.nodes.values():
            node_types[node.node_type] += 1
        
        rel_types = defaultdict(int)
        for edge in self.edges:
            rel_types[edge.relationship] += 1
        
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": dict(node_types),
            "relationship_types": dict(rel_types)
        }


# Global singleton
knowledge_graph = KnowledgeGraph()
