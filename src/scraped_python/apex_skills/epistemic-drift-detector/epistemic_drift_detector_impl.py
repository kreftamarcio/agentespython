"""Statistical monitoring of semantic divergence in long trajectories."""
import math
from typing import List, Dict, Any

class EpistemicDriftMonitor:
    def __init__(self, alert_threshold: float = 0.45) -> None:
        self.threshold = alert_threshold

    def calculate_jaccard_divergence(self, initial_tokens: List[str], current_tokens: List[str]) -> float:
        set_a = set(initial_tokens)
        set_b = set(current_tokens)
        if not set_a or not set_b:
            return 1.0
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        similarity = intersection / float(union)
        return 1.0 - similarity

    def assess_drift(self, initial_terms: List[str], current_terms: List[str]) -> Dict[str, Any]:
        divergence = self.calculate_jaccard_divergence(initial_terms, current_terms)
        drift_detected = divergence > self.threshold
        return {"divergence_score": round(divergence, 4), "drift_detected": drift_detected, "safe": not drift_detected}

def check_trajectory_health(init_words: List[str], turn_words: List[str]) -> Dict[str, Any]:
    monitor = EpistemicDriftMonitor()
    return monitor.assess_drift(init_words, turn_words)
