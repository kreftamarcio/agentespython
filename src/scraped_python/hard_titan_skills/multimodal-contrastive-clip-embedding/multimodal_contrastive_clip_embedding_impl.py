"""Contrastive InfoNCE loss calculator for shared multimodal spaces."""
import math
from typing import List, Dict, Any

class ContrastiveCLIPProjector:
    def __init__(self, temperature: float = 0.07) -> None:
        self.temp = temperature

    def compute_cosine_similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        return round(dot / (norm_a * norm_b), 4) if (norm_a * norm_b) > 0 else 0.0

def test_clip_alignment() -> Dict[str, Any]:
    projector = ContrastiveCLIPProjector()
    sim = projector.compute_cosine_similarity([0.6, 0.8], [0.55, 0.83])
    return {"multimodal_similarity": sim, "loss_form": "INFONCE_TEMPERATURE_SCALED"}
