"""Wasserstein-1 distance epistemic drift monitor."""
from typing import List, Dict, Any

class DriftMonitor:
    @staticmethod
    def distance_1d(dist_a: List[float], dist_b: List[float]) -> float:
        sa = sorted(dist_a)
        sb = sorted(dist_b)
        n = min(len(sa), len(sb))
        return sum(abs(sa[i] - sb[i]) for i in range(n)) / n

def test_drift() -> Dict[str, Any]:
    baseline = [1.0, 2.0, 3.0]
    drifted = [10.0, 11.0, 12.0]
    d = DriftMonitor.distance_1d(baseline, drifted)
    return {"w1_distance": d, "alert": d > 5.0}
