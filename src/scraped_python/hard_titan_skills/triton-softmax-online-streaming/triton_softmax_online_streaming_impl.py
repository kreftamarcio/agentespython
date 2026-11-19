"""Online streaming safe softmax maintaining running maximum and normalizer."""
import math
from typing import List, Tuple, Dict, Any

class OnlineStreamingSoftmax:
    def compute_online_softmax(self, logits: List[float]) -> List[float]:
        m_prev = -float("inf")
        d_prev = 0.0
        # Passada online atualizando normalizador recursivamente
        for x in logits:
            m_curr = max(m_prev, x)
            d_curr = d_prev * math.exp(m_prev - m_curr) + math.exp(x - m_curr)
            m_prev, d_prev = m_curr, d_curr
        # Saída normalizada
        return [round(math.exp(x - m_prev) / d_prev, 6) for x in logits]

def test_streaming_softmax() -> Dict[str, Any]:
    engine = OnlineStreamingSoftmax()
    probs = engine.compute_online_softmax([2.0, 1.0, 0.1])
    return {"probs": probs, "sum_probs": round(sum(probs), 4), "passes_count": 1}
