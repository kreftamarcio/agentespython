"""H2O KV-cache pruning maintaining heavy hitters and recency window."""
from typing import List, Dict, Any

class H2OKVCachePruner:
    def __init__(self, heavy_hitter_budget: int = 3, recency_budget: int = 2) -> None:
        self.hh_budget = heavy_hitter_budget
        self.recency_budget = recency_budget

    def prune_cache(self, cumulative_attention: List[float]) -> List[int]:
        n = len(cumulative_attention)
        if n <= (self.hh_budget + self.recency_budget):
            return list(range(n))
        # Seleciona os mais recentes
        recent_indices = set(range(n - self.recency_budget, n))
        # Seleciona os heavy hitters entre os restantes
        other_indices = [i for i in range(n) if i not in recent_indices]
        sorted_others = sorted(other_indices, key=lambda idx: cumulative_attention[idx], reverse=True)
        hh_indices = set(sorted_others[:self.hh_budget])
        return sorted(list(recent_indices | hh_indices))

def run_h2o_pruning() -> Dict[str, Any]:
    pruner = H2OKVCachePruner()
    scores = [1.2, 8.5, 0.4, 0.1, 9.2, 0.3, 0.2]
    kept = pruner.prune_cache(scores)
    return {"kept_indices": kept, "compression_ratio": round(len(scores) / len(kept), 2)}
