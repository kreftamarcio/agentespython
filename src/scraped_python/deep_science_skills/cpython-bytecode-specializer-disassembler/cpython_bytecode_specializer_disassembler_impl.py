"""CPython 3.12+ Bytecode Specializer inspection engine."""
import dis
from typing import Callable, Dict, Any

class BytecodeSpecializerAnalyzer:
    @staticmethod
    def analyze_function(func: Callable[..., Any]) -> Dict[str, Any]:
        instructions = list(dis.get_instructions(func))
        opnames = [instr.opname for instr in instructions]
        loads = sum(1 for op in opnames if "LOAD" in op)
        stores = sum(1 for op in opnames if "STORE" in op)
        return {
            "function": func.__name__,
            "total_opcodes": len(opnames),
            "load_count": loads,
            "store_count": stores,
            "op_head": opnames[:6]
        }

def sample_kernel(x: float, y: float) -> float:
    return x * y + 1.0

def test_bytecode() -> Dict[str, Any]:
    res = BytecodeSpecializerAnalyzer.analyze_function(sample_kernel)
    return {"analysis": res, "disassembled": True}
