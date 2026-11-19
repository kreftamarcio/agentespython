"""Topological Data Analysis H0."""
import math
from typing import List, Tuple

class TDAH0:
    @staticmethod
    def dist(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    @classmethod
    def persistence(cls, pts: List[Tuple[float, float]], r: float) -> int:
        n = len(pts)
        p = list(range(n))
        def find(i: int) -> int:
            if p[i] == i: return i
            p[i] = find(p[i])
            return p[i]
        for i in range(n):
            for j in range(i + 1, n):
                if cls.dist(pts[i], pts[j]) <= r:
                    ri, rj = find(i), find(j)
                    if ri != rj: p[ri] = rj
        return len(set(find(k) for k in range(n)))
