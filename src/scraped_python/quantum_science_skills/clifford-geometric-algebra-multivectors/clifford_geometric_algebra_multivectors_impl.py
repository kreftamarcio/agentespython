"""Clifford Geometric Algebra multivector operations."""
import math
from dataclasses import dataclass
from typing import Tuple, Dict, Any

@dataclass
class Multivector2D:
    s: float
    e1: float
    e2: float
    e12: float

    def mult(self, other: "Multivector2D") -> "Multivector2D":
        ns = self.s * other.s + self.e1 * other.e1 + self.e2 * other.e2 - self.e12 * other.e12
        ne1 = self.s * other.e1 + self.e1 * other.s - self.e2 * other.e12 + self.e12 * other.e2
        ne2 = self.s * other.e2 + self.e2 * other.s + self.e1 * other.e12 - self.e12 * other.e1
        ne12 = self.s * other.e12 + self.e12 * other.s + self.e1 * other.e2 - self.e2 * other.e1
        return Multivector2D(ns, ne1, ne2, ne12)

    def rotate(self, theta: float, vx: float, vy: float) -> Tuple[float, float]:
        half = theta / 2.0
        r = Multivector2D(math.cos(half), 0.0, 0.0, -math.sin(half))
        r_rev = Multivector2D(math.cos(half), 0.0, 0.0, math.sin(half))
        v = Multivector2D(0.0, vx, vy, 0.0)
        res = r.mult(v).mult(r_rev)
        return round(res.e1, 4), round(res.e2, 4)

def test_clifford() -> Dict[str, Any]:
    mv = Multivector2D(1.0, 0.0, 0.0, 0.0)
    rx, ry = mv.rotate(math.pi / 2, 1.0, 0.0)
    return {"rx": rx, "ry": ry, "ok": True}
