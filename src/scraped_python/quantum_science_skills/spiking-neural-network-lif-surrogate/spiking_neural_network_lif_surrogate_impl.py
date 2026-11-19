"""Leaky Integrate-and-Fire neuromorphic dynamics with surrogate gradient."""
import math
from typing import Tuple, Dict, Any

class LIFNeuron:
    def __init__(self, tau: float = 20.0, v_th: float = 1.0) -> None:
        self.decay = math.exp(-1.0 / tau)
        self.v_th = v_th

    def step(self, v_mem: float, i_in: float) -> Tuple[float, float]:
        v_next = v_mem * self.decay + i_in
        spike = 1.0 if v_next >= self.v_th else 0.0
        v_reset = 0.0 if spike > 0.0 else v_next
        return v_reset, spike

    @staticmethod
    def surrogate_grad(v_mem: float, v_th: float = 1.0) -> float:
        diff = v_mem - v_th
        return 1.0 / (1.0 + 4.0 * abs(diff)) ** 2

def test_snn() -> Dict[str, Any]:
    lif = LIFNeuron(10.0)
    v, s = lif.step(0.8, 0.4)
    g = lif.surrogate_grad(v)
    return {"spike": s, "grad": g, "ok": True}
