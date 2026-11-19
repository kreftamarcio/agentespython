"""Mixture of Depths entropy router."""
import math
from typing import List, Dict, Any

class DepthRouter:
    @staticmethod
    def entropy(probs: List[float]) -> float:
        return -sum(p * math.log2(p) for p in probs if p > 0.0)

    @classmethod
    def route_deep(cls, probs: List[float], th: float = 1.0) -> bool:
        return cls.entropy(probs) >= th

def test_depth() -> Dict[str, Any]:
    p1 = [0.99, 0.01]
    p2 = [0.5, 0.5]
    return {"skip": not DepthRouter.route_deep(p1), "deep": DepthRouter.route_deep(p2)}
