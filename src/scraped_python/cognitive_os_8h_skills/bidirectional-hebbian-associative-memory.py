"""Hebbian Associative Memory."""
from typing import List

class HebbianMemory:
    def __init__(self, d: int) -> None:
        self.d = d
        self.w = [[0.0 for _ in range(d)] for _ in range(d)]

    def train(self, pats: List[List[float]]) -> None:
        for p in pats:
            for i in range(self.d):
                for j in range(self.d):
                    if i != j:
                        self.w[i][j] += p[i] * p[j] / len(pats)

    def retrieve(self, s: List[float], iters: int = 3) -> List[float]:
        cur = list(s)
        for _ in range(iters):
            nxt = [1.0 if sum(self.w[i][j] * cur[j] for j in range(self.d)) >= 0 else -1.0 for i in range(self.d)]
            cur = nxt
        return cur
