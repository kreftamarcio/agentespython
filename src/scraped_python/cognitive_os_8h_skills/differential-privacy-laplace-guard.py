"""Differential Privacy Laplace Guard."""
import math
import random

class LaplaceGuard:
    @staticmethod
    def noise(scale: float) -> float:
        u = random.random() - 0.5
        sgn = 1.0 if u >= 0 else -1.0
        return -scale * sgn * math.log(1.0 - 2.0 * abs(u) + 1e-12)

    @classmethod
    def privatize(cls, val: float, sens: float, eps: float) -> float:
        scale = sens / max(eps, 1e-6)
        return val + cls.noise(scale)
