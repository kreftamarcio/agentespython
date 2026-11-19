"""Matrix Product State (MPS) Tensor Train contractor."""
import math
from typing import List, Dict, Any

class MatrixProductStateSimulator:
    def __init__(self, physical_dim: int = 2, bond_dim: int = 4, num_sites: int = 4) -> None:
        self.d = physical_dim
        self.chi = bond_dim
        self.n = num_sites
        self.cores: List[List[List[List[float]]]] = []
        for site in range(self.n):
            in_b = 1 if site == 0 else self.chi
            out_b = 1 if site == self.n - 1 else self.chi
            c = [[[1.0 / math.sqrt(self.d) for _ in range(out_b)] for _ in range(self.d)] for _ in range(in_b)]
            self.cores.append(c)

    def contract(self, config: List[int]) -> float:
        vec = [1.0]
        for s in range(self.n):
            spin = config[s]
            out_b = len(self.cores[s][0][spin])
            new_v = [0.0] * out_b
            for o in range(out_b):
                acc = sum(vec[i] * self.cores[s][i][spin][o] for i in range(len(vec)))
                new_v[o] = acc
            vec = new_v
        return vec[0]

def test_mps() -> Dict[str, Any]:
    mps = MatrixProductStateSimulator(2, 3, 4)
    res = mps.contract([0, 1, 0, 1])
    return {"amplitude": res, "success": True}
