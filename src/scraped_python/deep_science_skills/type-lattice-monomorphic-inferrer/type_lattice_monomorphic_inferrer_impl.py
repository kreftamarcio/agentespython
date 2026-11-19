"""Hindley-Milner Type Lattice and monomorphic dispatch resolution."""
from typing import Dict, Any

class TypeLatticeInferrer:
    @classmethod
    def least_upper_bound(cls, t1: str, t2: str) -> str:
        if t1 == t2:
            return t1
        if t1 in ("int", "float") and t2 in ("int", "float"):
            return "float"
        return "object"

def test_type_resolution() -> Dict[str, Any]:
    lub = TypeLatticeInferrer.least_upper_bound("int", "float")
    return {"lub": lub, "is_monomorphic": lub == "float"}
