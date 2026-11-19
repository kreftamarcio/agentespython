"""Actor Critic TD Lambda."""
from typing import List

class ACTDLambda:
    def __init__(self, n: int, gamma: float = 0.9, lambd: float = 0.8) -> None:
        self.v = [0.0] * n
        self.e = [0.0] * n
        self.gamma = gamma
        self.lambd = lambd

    def step(self, s: int, r: float, sn: int, alpha: float = 0.1) -> float:
        delta = r + self.gamma * self.v[sn] - self.v[s]
        self.e[s] += 1.0
        for i in range(len(self.v)):
            self.v[i] += alpha * delta * self.e[i]
            self.e[i] *= self.gamma * self.lambd
        return delta
