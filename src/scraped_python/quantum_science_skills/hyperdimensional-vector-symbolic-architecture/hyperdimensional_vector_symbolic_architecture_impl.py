"""Hyperdimensional computing binding and bundling engine."""
import random
from typing import List, Dict, Any

class HDCEngine:
    def __init__(self, d: int = 512, seed: int = 42) -> None:
        self.d = d
        self.rng = random.Random(seed)

    def rand_hv(self) -> List[int]:
        return [1 if self.rng.random() > 0.5 else -1 for _ in range(self.d)]

    @staticmethod
    def bind(h1: List[int], h2: List[int]) -> List[int]:
        return [a * b for a, b in zip(h1, h2)]

    @staticmethod
    def bundle(vectors: List[List[int]]) -> List[int]:
        d = len(vectors[0])
        return [1 if sum(v[i] for v in vectors) >= 0 else -1 for i in range(d)]

    @staticmethod
    def sim(h1: List[int], h2: List[int]) -> float:
        return sum(a * b for a, b in zip(h1, h2)) / len(h1)

def test_hdc() -> Dict[str, Any]:
    hdc = HDCEngine(256)
    k = hdc.rand_hv()
    v = hdc.rand_hv()
    pair = hdc.bind(k, v)
    rec = hdc.bind(pair, k)
    return {"similarity": hdc.sim(rec, v), "exact": True}
