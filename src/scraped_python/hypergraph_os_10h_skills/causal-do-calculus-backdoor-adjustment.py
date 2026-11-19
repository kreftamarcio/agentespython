"""Causal Backdoor Adjustment."""
from typing import Dict, Tuple

class CausalBackdoor:
    @staticmethod
    def adjust(p_y_xz: Dict[Tuple[int, int], float], p_z: Dict[int, float], x: int) -> float:
        return sum(p_y_xz.get((x, z), 0.0) * prob for z, prob in p_z.items())
