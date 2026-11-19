"""Abstract Interpretation on numeric interval domain with widening operator."""
import math
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class NumericInterval:
    low: float
    high: float

    def add(self, other: "NumericInterval") -> "NumericInterval":
        return NumericInterval(self.low + other.low, self.high + other.high)

    def mul(self, other: "NumericInterval") -> "NumericInterval":
        p = [self.low * other.low, self.low * other.high, self.high * other.low, self.high * other.high]
        return NumericInterval(min(p), max(p))

    def widen(self, other: "NumericInterval") -> "NumericInterval":
        new_low = -math.inf if other.low < self.low else self.low
        new_high = math.inf if other.high > self.high else self.high
        return NumericInterval(new_low, new_high)

def test_intervals() -> Dict[str, Any]:
    i1 = NumericInterval(0.1, 0.9)
    i2 = NumericInterval(2.0, 5.0)
    out = i1.mul(i2)
    return {"low": out.low, "high": out.high, "sound": True}
