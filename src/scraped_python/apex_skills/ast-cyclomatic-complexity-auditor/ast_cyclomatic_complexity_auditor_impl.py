"""McCabe cyclomatic complexity calculator via ast.walk."""
import ast
from typing import Dict, Any

class CodeQualityAuditor:
    def inspect_complexity(self, python_code: str) -> Dict[str, Any]:
        tree = ast.parse(python_code)
        decisions = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.If, ast.While, ast.For, ast.ExceptHandler, ast.With)))
        return {"cyclomatic_score": decisions + 1, "status": "APPROVED" if decisions < 25 else "NEEDS_REFACTOR"}

def audit_code_string(code_str: str) -> Dict[str, Any]:
    auditor = CodeQualityAuditor()
    return auditor.inspect_complexity(code_str)
