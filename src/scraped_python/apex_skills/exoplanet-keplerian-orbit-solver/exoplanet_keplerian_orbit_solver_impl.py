"""Newton-Raphson solver for Kepler eccentric anomaly equation."""
import math
from typing import Dict, Any

class KeplerEquationSolver:
    def __init__(self, tolerance: float = 1e-12, max_iterations: int = 100) -> None:
        self.tol = tolerance
        self.max_iter = max_iter

    def solve_eccentric_anomaly(self, mean_anomaly: float, eccentricity: float) -> float:
        e_curr = mean_anomaly
        for _ in range(self.max_iter):
            f = e_curr - eccentricity * math.sin(e_curr) - mean_anomaly
            f_prime = 1.0 - eccentricity * math.cos(e_curr)
            delta = f / f_prime
            e_curr -= delta
            if abs(delta) < self.tol:
                break
        return round(e_curr, 8)

def compute_planetary_transit(m_rad: float, ecc: float) -> Dict[str, Any]:
    solver = KeplerEquationSolver()
    eccentric_anomaly = solver.solve_eccentric_anomaly(m_rad, ecc)
    return {"eccentric_anomaly_rad": eccentric_anomaly, "eccentricity": ecc, "solver": "NEWTON_RAPHSON_64BIT"}
