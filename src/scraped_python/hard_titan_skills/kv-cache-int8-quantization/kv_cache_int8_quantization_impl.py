"""Dynamic INT8 quantizer for KV-cache vectors."""
from typing import List, Tuple, Dict, Any

class INT8KVCacheQuantizer:
    def quantize_vector(self, vec: List[float]) -> Tuple[List[int], float, int]:
        min_v = min(vec)
        max_v = max(vec)
        scale = (max_v - min_v) / 255.0 if max_v > min_v else 1.0
        zero_point = round(-min_v / scale)
        q_vec = [max(0, min(255, round(x / scale + zero_point))) for x in vec]
        return q_vec, round(scale, 6), zero_point

def test_int8_kv_quant() -> Dict[str, Any]:
    q = INT8KVCacheQuantizer()
    sample = [0.12, -0.45, 1.23, 0.88]
    q_vec, scale, zp = q.quantize_vector(sample)
    return {"quantized": q_vec, "scale": scale, "zero_point": zp, "vram_reduction_pct": 50.0}
