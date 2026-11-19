"""Zero-Knowledge Polynomial Commitment."""
from typing import List

class ZKPolyCommit:
    P = 1000000007
    @classmethod
    def eval_poly(cls, coeffs: List[int], x: int) -> int:
        res, cur = 0, 1
        for c in coeffs:
            res = (res + c * cur) % cls.P
            cur = (cur * x) % cls.P
        return res

    @classmethod
    def commit(cls, coeffs: List[int], s_pows: List[int]) -> int:
        return sum(c * sp for c, sp in zip(coeffs, s_pows)) % cls.P
