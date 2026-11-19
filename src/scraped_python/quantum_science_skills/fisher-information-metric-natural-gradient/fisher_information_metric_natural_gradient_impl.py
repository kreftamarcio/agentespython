"""Fisher Information Metric and Natural Gradient calculator."""
from typing import List, Tuple, Dict, Any

class InformationGeometry:
    @staticmethod
    def fisher_diagonal(sigma: float) -> Tuple[float, float]:
        if sigma <= 0.0:
            raise ValueError("Sigma must be positive")
        return 1.0 / (sigma * sigma), 2.0 / (sigma * sigma)

    @classmethod
    def natural_step(cls, g_mu: float, g_sigma: float, sigma: float, lr: float = 0.01) -> Tuple[float, float]:
        f_mu, f_sigma = cls.fisher_diagonal(sigma)
        return lr * (g_mu / f_mu), lr * (g_sigma / f_sigma)

def test_fisher() -> Dict[str, Any]:
    s1, s2 = InformationGeometry.natural_step(0.4, 0.2, 1.0, 0.05)
    return {"step_mu": s1, "step_sigma": s2, "riemannian": True}
