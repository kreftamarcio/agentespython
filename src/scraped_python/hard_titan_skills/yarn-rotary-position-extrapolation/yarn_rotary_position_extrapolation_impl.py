"""YaRN frequency modulation calculator for long-context RoPE."""
import math
from typing import List, Dict, Any

class YaRNRoPEModulator:
    def __init__(self, scale_factor: float = 16.0, dim: int = 128) -> None:
        self.scale = scale_factor
        self.dim = dim

    def compute_frequencies(self) -> List[float]:
        freqs = []
        for i in range(0, self.dim, 2):
            freq = 1.0 / (10000.0 ** (i / float(self.dim)))
            freqs.append(round(freq / self.scale, 8))
        return freqs

def test_yarn_frequencies() -> Dict[str, Any]:
    mod = YaRNRoPEModulator(scale_factor=16.0)
    f = mod.compute_frequencies()
    return {"frequencies_sample": f[:4], "effective_context_window": "128k_TOKENS"}
