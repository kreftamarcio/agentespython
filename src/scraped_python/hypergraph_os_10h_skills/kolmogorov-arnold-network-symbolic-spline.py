"""Kolmogorov-Arnold Spline Engine."""
from typing import List, Tuple

class KANSpline:
    @staticmethod
    def linear_spline(x: float, l: float, r: float) -> float:
        return (x - l) / (r - l) if (l <= x <= r and r > l) else 0.0

    @classmethod
    def eval_edge(cls, x: float, w: List[float], k: List[Tuple[float, float]]) -> float:
        return sum(weight * cls.linear_spline(x, kl, kr) for weight, (kl, kr) in zip(w, k))
