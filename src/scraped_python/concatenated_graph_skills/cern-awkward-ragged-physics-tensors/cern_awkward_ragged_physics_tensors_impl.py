"""CERN Awkward Array ragged representation and aggregation."""
from typing import List, Tuple, Dict, Any

class RaggedArrayEngine:
    @staticmethod
    def pack(ragged_data: List[List[float]]) -> Tuple[List[float], List[int]]:
        flat: List[float] = []
        offsets: List[int] = [0]
        for row in ragged_data:
            flat.extend(row)
            offsets.append(offsets[-1] + len(row))
        return flat, offsets

    @staticmethod
    def reduce_sum(flat: List[float], offsets: List[int]) -> List[float]:
        res: List[float] = []
        for i in range(len(offsets) - 1):
            res.append(sum(flat[offsets[i]:offsets[i+1]]))
        return res

def test_cern_ragged() -> Dict[str, Any]:
    data = [[1.0, 2.0], [3.0], [4.0, 5.0, 6.0]]
    flat, off = RaggedArrayEngine.pack(data)
    sums = RaggedArrayEngine.reduce_sum(flat, off)
    return {"sums": sums, "ok": sums == [3.0, 3.0, 15.0]}
