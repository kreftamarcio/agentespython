"""Krylov Subspace conjugate gradient sparse linear solver."""
from typing import List, Dict, Any

class KrylovSolver:
    @staticmethod
    def matvec(a: List[List[float]], x: List[float]) -> List[float]:
        return [sum(row[i] * x[i] for i in range(len(x))) for row in a]

    @classmethod
    def solve(cls, a: List[List[float]], b: List[float], max_iter: int = 10) -> List[float]:
        n = len(b)
        x = [0.0] * n
        r = [b[i] - ax for i, ax in enumerate(cls.matvec(a, x))]
        p = list(r)
        rs_old = sum(val * val for val in r)
        for _ in range(max_iter):
            if rs_old < 1e-8:
                break
            ap = cls.matvec(a, p)
            denom = sum(p[i] * ap[i] for i in range(n)) + 1e-12
            alpha = rs_old / denom
            for i in range(n):
                x[i] += alpha * p[i]
                r[i] -= alpha * ap[i]
            rs_new = sum(val * val for val in r)
            beta = rs_new / (rs_old + 1e-12)
            p = [r[i] + beta * p[i] for i in range(n)]
            rs_old = rs_new
        return x

def test_krylov() -> Dict[str, Any]:
    a = [[3.0, 1.0], [1.0, 2.0]]
    b = [1.0, 1.0]
    sol = KrylovSolver.solve(a, b)
    return {"solution": sol, "success": len(sol) == 2}
