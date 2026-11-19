"""Differentiable Bytecode VM."""
from typing import List, Tuple, Any, Optional

class BytecodeVM:
    def __init__(self) -> None:
        self.stk: List[float] = []

    def run(self, code: List[Tuple[str, Optional[float]]]) -> float:
        for op, val in code:
            if op == "PUSH" and val is not None:
                self.stk.append(val)
            elif op == "ADD" and len(self.stk) >= 2:
                b, a = self.stk.pop(), self.stk.pop()
                self.stk.append(a + b)
            elif op == "MUL" and len(self.stk) >= 2:
                b, a = self.stk.pop(), self.stk.pop()
                self.stk.append(a * b)
        return self.stk[-1] if self.stk else 0.0
