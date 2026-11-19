"""AST Sandbox security validator."""
import ast
from typing import Dict, Any

class SandboxValidator:
    FORBIDDEN = {"eval", "exec", "__import__"}

    @classmethod
    def is_safe(cls, code: str) -> bool:
        tree = ast.parse(code)
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                if n.func.id in cls.FORBIDDEN:
                    return False
        return True

def test_sandbox() -> Dict[str, Any]:
    ok = SandboxValidator.is_safe("def compute(): return 10 * 2")
    bad = SandboxValidator.is_safe("eval('1+1')")
    return {"ok_passed": ok, "bad_blocked": not bad, "secure": ok and not bad}
