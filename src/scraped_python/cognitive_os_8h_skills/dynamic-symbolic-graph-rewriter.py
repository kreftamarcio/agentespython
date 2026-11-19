"""Symbolic Graph Rewriter."""
from typing import Any

class GraphRewriter:
    @classmethod
    def rewrite(cls, t: Any) -> Any:
        if not isinstance(t, tuple) or len(t) != 3:
            return t
        op, a, b = t
        a, b = cls.rewrite(a), cls.rewrite(b)
        if op == "mul" and (b == 1 or a == 1):
            return a if b == 1 else b
        if op == "add" and (b == 0 or a == 0):
            return a if b == 0 else b
        return (op, a, b)
