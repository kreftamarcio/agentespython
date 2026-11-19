"""Argonne PETSc 1D domain mesh partitioner."""
from typing import List, Tuple, Dict, Any

class PETScMeshPartitioner:
    @staticmethod
    def partition(n_elements: int, n_ranks: int) -> List[Tuple[int, int]]:
        res: List[Tuple[int, int]] = []
        base = n_elements // n_ranks
        rem = n_elements % n_ranks
        curr = 0
        for r in range(n_ranks):
            sz = base + (1 if r < rem else 0)
            res.append((curr, curr + sz))
            curr += sz
        return res

def test_argonne_mesh() -> Dict[str, Any]:
    p = PETScMeshPartitioner.partition(50, 5)
    return {"partitions": p, "total_elements": sum(end - start for start, end in p), "valid": len(p) == 5}
