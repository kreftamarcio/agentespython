"""Biopython Wavefront Sequence Aligner."""
from typing import Dict, Any

class WavefrontAligner:
    @staticmethod
    def match_length(seq_a: str, seq_b: str) -> int:
        matches = 0
        min_l = min(len(seq_a), len(seq_b))
        for i in range(min_l):
            if seq_a[i] == seq_b[i]:
                matches += 1
            else:
                break
        return matches

def test_wavefront() -> Dict[str, Any]:
    s1 = "ACGTTAGC"
    s2 = "ACGTCCGC"
    l = WavefrontAligner.match_length(s1, s2)
    return {"initial_match": l, "valid": l == 4}
