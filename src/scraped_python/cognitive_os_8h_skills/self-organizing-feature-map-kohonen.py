"""Kohonen Self-Organizing Map."""
import math
from typing import List

class KohonenSOM:
    def __init__(self, n: int, dim: int, lr: float = 0.3) -> None:
        self.w = [[0.1 * (i + 1) for _ in range(dim)] for i in range(n)]
        self.lr = lr

    def bmu(self, x: List[float]) -> int:
        best_i, min_d = 0, math.inf
        for i, weight in enumerate(self.w):
            d = sum((x[k] - weight[k]) ** 2 for k in range(len(x)))
            if d < min_d:
                best_i, min_d = i, d
        return best_i

    def train(self, x: List[float]) -> int:
        idx = self.bmu(x)
        for k in range(len(x)):
            self.w[idx][k] += self.lr * (x[k] - self.w[idx][k])
        return idx
