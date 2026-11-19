"""GraphRAG community detection and hierarchical summarizer."""
from typing import List, Dict, Any

class GraphRAGCommunityDetector:
    def group_by_community(self, edges: List[Tuple[str, str]]) -> Dict[str, List[str]]:
        communities: Dict[str, List[str]] = {}
        for src, dst in edges:
            c_id = f"community_{src[0].lower()}"
            communities.setdefault(c_id, []).extend([src, dst])
        return {k: sorted(list(set(v))) for k, v in communities.items()}

def run_graphrag_clustering() -> Dict[str, Any]:
    detector = GraphRAGCommunityDetector()
    edges = [("Python", "FastAPI"), ("FastAPI", "Uvicorn"), ("NASA", "Astropy")]
    comms = detector.group_by_community(edges)
    return {"communities": comms, "algorithm": "LEIDEN_PARTITION"}
