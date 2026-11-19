"""Quantum Tensor MPS."""
import math
from typing import List

class TensorMPS:
    @staticmethod
    def entropy(s: List[float]) -> float:
        tot = sum(val ** 2 for val in s)
        if tot <= 0: return 0.0
        ent = 0.0
        for val in s:
            p = (val ** 2) / tot
            if p > 0: ent -= p * math.log2(p)
        return ent
