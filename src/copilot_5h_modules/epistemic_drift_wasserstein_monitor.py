"""
epistemic_drift_wasserstein_monitor.py
Mede a distância de Wasserstein-1 sobre distribuições de confiança para evitar degradação em 5h.
"""
from __future__ import annotations
import math
from typing import List, Tuple

class EpistemicDriftMonitor:
    __slots__ = ("drift_threshold", "history")
    def __init__(self, drift_threshold: float = 0.15) -> None:
        self.drift_threshold = drift_threshold
        self.history: list[float] = []

    def compute_wasserstein_1d(self, p: list[float], q: list[float]) -> float:
        p_sorted = sorted(p)
        q_sorted = sorted(q)
        n = min(len(p_sorted), len(q_sorted))
        if n == 0:
            return 0.0
        return sum(abs(p_sorted[i] - q_sorted[i]) for i in range(n)) / n

    def evaluate_drift(self, baseline_confs: list[float], current_confs: list[float]) -> tuple[bool, float]:
        dist = self.compute_wasserstein_1d(baseline_confs, current_confs)
        self.history.append(dist)
        is_drifting = dist > self.drift_threshold
        return is_drifting, round(dist, 4)
