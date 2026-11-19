"""Temporal decay scoring for episodic agent memories."""
import math
import time
from typing import List, Dict, Any

class EpisodicMemoryStore:
    def __init__(self, half_life_seconds: float = 86400.0) -> None:
        self.memories: List[Dict[str, Any]] = []
        self.decay_constant = math.log(2.0) / half_life_seconds

    def store_memory(self, content: str, timestamp_epoch: float) -> None:
        self.memories.append({"content": content, "ts": timestamp_epoch})

    def query_with_recency(self, current_time: float) -> List[Dict[str, Any]]:
        results = []
        for m in self.memories:
            delta_t = max(0.0, current_time - m["ts"])
            weight = math.exp(-self.decay_constant * delta_t)
            results.append({"content": m["content"], "recency_weight": round(weight, 4)})
        return sorted(results, key=lambda x: x["recency_weight"], reverse=True)

def retrieve_salient_memories() -> List[Dict[str, Any]]:
    store = EpisodicMemoryStore(half_life_seconds=3600.0)
    now = time.time()
    store.store_memory("Error in module A fixed via AST parse", now - 600)
    store.store_memory("Initial handshake OK", now - 7200)
    return store.query_with_recency(now)
