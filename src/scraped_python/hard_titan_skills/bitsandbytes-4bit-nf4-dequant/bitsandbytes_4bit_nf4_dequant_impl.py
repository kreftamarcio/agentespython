"""NF4 quantizer and lookup table mapper for memory-bounded tensors."""
from typing import List, Dict, Any

class NF4Dequantizer:
    NF4_BINS: List[float] = [
        -1.0, -0.6961928, -0.5250730, -0.3949174,
        -0.2844413, -0.1845188, -0.0910500, 0.0,
        0.0795802, 0.1609302, 0.2461147, 0.3379152,
        0.4407078, 0.5626170, 0.7229568, 1.0
    ]

    def dequantize_nibble(self, nibble: int, absmax: float) -> float:
        val = self.NF4_BINS[nibble & 0x0F]
        return round(val * absmax, 6)

def test_nf4_dequantization() -> Dict[str, Any]:
    dequant = NF4Dequantizer()
    weights = [dequant.dequantize_nibble(i, 2.5) for i in range(16)]
    return {"total_weights": len(weights), "format": "NF4_DOUBLE_QUANT", "min": weights[0], "max": weights[-1]}
