"""Contrastive decoding logits amplifier."""
from typing import List, Dict, Any

class ContrastiveDecoder:
    def __init__(self, alpha: float = 0.5) -> None:
        self.alpha = alpha

    def amplify_logits(self, expert_logits: List[float], amateur_logits: List[float]) -> List[float]:
        return [round(e - (self.alpha * a), 4) for e, a in zip(expert_logits, amateur_logits)]

def run_contrastive_pass() -> Dict[str, Any]:
    decoder = ContrastiveDecoder(alpha=0.6)
    expert = [4.5, 2.1, 1.0]
    amateur = [3.8, 2.0, 1.2]
    amplified = decoder.amplify_logits(expert, amateur)
    return {"amplified_logits": amplified, "best_token_idx": amplified.index(max(amplified))}
