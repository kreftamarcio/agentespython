"""Reciprocal Rank Fusion across lexical and vector candidate lists."""
from typing import List, Dict, Tuple

class ReciprocalRankFusionEngine:
    def __init__(self, k_smoothing: int = 60) -> None:
        self.k = k_smoothing

    def fuse(self, bm25_ranks: List[str], dense_ranks: List[str]) -> List[Tuple[str, float]]:
        scores: Dict[str, float] = {}
        for rank, doc_id in enumerate(bm25_ranks):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (self.k + rank + 1))
        for rank, doc_id in enumerate(dense_ranks):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (self.k + rank + 1))
        sorted_docs = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        return [(doc, round(score, 6)) for doc, score in sorted_docs]

def evaluate_rrf_pipeline() -> List[Tuple[str, float]]:
    engine = ReciprocalRankFusionEngine(k_smoothing=60)
    bm25 = ["doc_A", "doc_B", "doc_C"]
    dense = ["doc_B", "doc_D", "doc_A"]
    return engine.fuse(bm25, dense)
