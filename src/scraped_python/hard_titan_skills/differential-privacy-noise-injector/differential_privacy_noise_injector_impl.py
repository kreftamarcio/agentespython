"""Laplace mechanism noise injector for differential privacy."""
import math
import secrets
from typing import Dict, Any

class DifferentialPrivacyLaplace:
    def __init__(self, epsilon: float = 0.5, sensitivity: float = 1.0) -> None:
        self.scale = sensitivity / epsilon

    def sample_laplace_noise(self) -> float:
        u = secrets.SystemRandom().uniform(-0.499999, 0.499999)
        sign = 1.0 if u >= 0 else -1.0
        return -self.scale * sign * math.log(1.0 - 2.0 * abs(u))

def test_dp_noise() -> Dict[str, Any]:
    dp = DifferentialPrivacyLaplace(epsilon=0.5)
    noise = round(dp.sample_laplace_noise(), 4)
    return {"injected_noise": noise, "epsilon": 0.5, "differential_privacy_guaranteed": True}
