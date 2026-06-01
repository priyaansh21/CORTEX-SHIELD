"""
CORTEX-SHIELD Incident Correlation Service
TF-IDF similarity matching to find related past incidents.
"""
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
import math
from collections import Counter


@dataclass
class CorrelatedIncident:
    """A correlated past incident with similarity score."""
    incident_id: str
    issue_type: str
    description: str
    similarity_score: float  # 0.0 to 1.0
    timestamp: datetime
    resolution: Optional[str] = None


class CorrelationEngine:
    """
    TF-IDF based incident correlation engine.
    Finds similar past incidents based on text similarity.
    """
    
    def __init__(self):
        self.incident_history: List[Dict] = []
        self.idf_cache: Dict[str, float] = {}
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization: lowercase and split."""
        return text.lower().replace("_", " ").split()
    
    def _compute_tf(self, tokens: List[str]) -> Dict[str, float]:
        """Compute term frequency."""
        counts = Counter(tokens)
        total = len(tokens)
        return {word: count / total for word, count in counts.items()}
    
    def _compute_idf(self, corpus: List[List[str]]) -> Dict[str, float]:
        """Compute inverse document frequency."""
        N = len(corpus)
        idf = {}
        all_words = set(word for doc in corpus for word in doc)
        
        for word in all_words:
            doc_count = sum(1 for doc in corpus if word in doc)
            idf[word] = math.log((N + 1) / (doc_count + 1)) + 1
        
        return idf
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Compute cosine similarity between two TF-IDF vectors."""
        common_words = set(vec1.keys()) & set(vec2.keys())
        
        if not common_words:
            return 0.0
        
        dot_product = sum(vec1[w] * vec2[w] for w in common_words)
        norm1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
        norm2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def add_incident(self, incident_id: str, issue_type: str, description: str, 
                     resolution: Optional[str] = None):
        """Add an incident to the correlation history."""
        self.incident_history.append({
            "incident_id": incident_id,
            "issue_type": issue_type,
            "description": description,
            "resolution": resolution,
            "timestamp": datetime.now(),
            "text": f"{issue_type} {description}"
        })
        # Invalidate IDF cache
        self.idf_cache = {}
    
    def find_correlated(self, issue_type: str, description: str, 
                        top_k: int = 5, min_similarity: float = 0.1) -> List[CorrelatedIncident]:
        """
        Find correlated past incidents.
        
        Args:
            issue_type: Current incident type
            description: Current incident description
            top_k: Maximum number of results
            min_similarity: Minimum similarity threshold
            
        Returns:
            List of correlated incidents sorted by similarity
        """
        if not self.incident_history:
            return []
        
        # Build corpus
        current_text = f"{issue_type} {description}"
        current_tokens = self._tokenize(current_text)
        
        corpus = [self._tokenize(inc["text"]) for inc in self.incident_history]
        corpus.append(current_tokens)
        
        # Compute IDF
        idf = self._compute_idf(corpus)
        
        # Compute TF-IDF for current incident
        current_tf = self._compute_tf(current_tokens)
        current_tfidf = {w: tf * idf.get(w, 1) for w, tf in current_tf.items()}
        
        # Find similarities
        correlations = []
        for i, inc in enumerate(self.incident_history):
            tokens = self._tokenize(inc["text"])
            tf = self._compute_tf(tokens)
            tfidf = {w: t * idf.get(w, 1) for w, t in tf.items()}
            
            similarity = self._cosine_similarity(current_tfidf, tfidf)
            
            if similarity >= min_similarity:
                correlations.append(CorrelatedIncident(
                    incident_id=inc["incident_id"],
                    issue_type=inc["issue_type"],
                    description=inc["description"][:100],
                    similarity_score=similarity,
                    timestamp=inc["timestamp"],
                    resolution=inc.get("resolution")
                ))
        
        # Sort by similarity
        correlations.sort(key=lambda x: x.similarity_score, reverse=True)
        return correlations[:top_k]
    
    def get_resolution_hints(self, correlated: List[CorrelatedIncident]) -> List[str]:
        """Extract resolution hints from correlated incidents."""
        hints = []
        for inc in correlated:
            if inc.resolution and inc.similarity_score > 0.5:
                hints.append(f"Similar incident resolved by: {inc.resolution}")
        return hints


# Global singleton
correlation_engine = CorrelationEngine()

# Pre-populate with sample historical data
_sample_history = [
    ("INC-001", "CHECKOUT_BROKEN", "Payment gateway timeout", "Restart payment service"),
    ("INC-002", "API_MISMATCH", "Schema validation failure", "Deploy schema fix"),
    ("INC-003", "AUTH_FAILURE", "SSO token expired", "Rotate OAuth keys"),
    ("INC-004", "CHECKOUT_BROKEN", "Credit card processor down", "Failover to backup"),
    ("INC-005", "DATABASE_SLOW", "Connection pool exhausted", "Increase pool size"),
    ("INC-006", "API_MISMATCH", "Breaking API change", "Rollback deployment"),
]

for inc_id, itype, desc, res in _sample_history:
    correlation_engine.add_incident(inc_id, itype, desc, res)
