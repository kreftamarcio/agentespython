"""Temporal knowledge graph decaying older factual edges."""
import math
import time
from typing import List, Dict, Any

class TemporalKnowledgeGraph:
    def __init__(self, half_life_days: float = 30.0) -> None:
        self.decay_const = math.log(2.0) / (half_life_days * 86400.0)
        self.edges: List[Dict[str, Any]] = []

    def add_fact(self, subj: str, pred: str, obj: str, epoch_time: float) -> None:
        self.edges.append({"subj": subj, "pred": pred, "obj": obj, "ts": epoch_time})

    def query_facts(self, current_time: float) -> List[Dict[str, Any]]:
        results = []
        for e in self.edges:
            dt = max(0.0, current_time - e["ts"])
            weight = round(math.exp(-self.decay_const * dt), 4)
            results.append({"fact": f"{e['subj']} {e['pred']} {e['obj']}", "validity_weight": weight})
        return sorted(results, key=lambda x: x["validity_weight"], reverse=True)

def test_temporal_graph() -> Dict[str, Any]:
    tkg = TemporalKnowledgeGraph(half_life_days=1.0)
    now = time.time()
    tkg.add_fact("Python", "released_version", "3.13", now - 3600)
    tkg.add_fact("Python", "released_version", "3.11", now - 86400 * 2)
    return {"valid_facts": tkg.query_facts(now)}
