"""ColPali late-interaction MaxSim and contextual token-level pooling."""
from typing import List, Dict, Any

class VisionPatchMaxSimMatcher:
    def calculate_maxsim(self, query_embs: List[List[float]], patch_embs: List[List[float]]) -> float:
        total_sim = 0.0
        for q in query_embs:
            best_patch = max(sum(qi * pi for qi, pi in zip(q, p)) for p in patch_embs)
            total_sim += best_patch
        return round(total_sim, 4)

class ContextualLateChunker:
    def average_span(self, full_hidden_state: List[List[float]], start: int, end: int) -> List[float]:
        span = full_hidden_state[start:end]
        if not span:
            return []
        dim = len(span[0])
        return [round(sum(vec[d] for vec in span) / len(span), 4) for d in range(dim)]

def match_visual_document_page() -> Dict[str, Any]:
    matcher = VisionPatchMaxSimMatcher()
    q = [[0.8, 0.2], [0.1, 0.9]]
    patches = [[0.7, 0.3], [0.2, 0.8], [0.5, 0.5]]
    score = matcher.calculate_maxsim(q, patches)
    return {"maxsim_score": score, "precision": "VISUAL_PATCH_SOTA"}
