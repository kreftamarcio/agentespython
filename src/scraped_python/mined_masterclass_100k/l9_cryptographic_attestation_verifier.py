"""McCabe complexity calculator and SHA-256 cryptographic attestation stamper."""
import ast
import hashlib
from typing import Dict, Any

class L9McCabeComplexityAuditor:
    DECISION_NODES = (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.With, ast.AsyncWith)

    def evaluate_code_string(self, python_code: str) -> Dict[str, Any]:
        tree = ast.parse(python_code)
        decisions = sum(1 for n in ast.walk(tree) if isinstance(n, self.DECISION_NODES))
        funcs = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        complexity = decisions + funcs + 1
        verdict = "APPROVED_L9" if complexity <= 15 else "REJECTED_COMPLEXITY_TOO_HIGH"
        return {"complexity_score": complexity, "verdict": verdict, "functions": funcs}

class CryptographicL9Stamper:
    @staticmethod
    def generate_seal(module_name: str, code_content: str) -> str:
        hasher = hashlib.sha256()
        hasher.update(module_name.encode("utf-8"))
        hasher.update(code_content.strip().encode("utf-8"))
        return hasher.hexdigest()

def audit_and_seal_module(mod_name: str, code: str) -> Dict[str, Any]:
    auditor = L9McCabeComplexityAuditor()
    report = auditor.evaluate_code_string(code)
    seal = CryptographicL9Stamper.generate_seal(mod_name, code)
    return {"audit": report, "sha256_seal": seal, "homologation": "CORONEL_REVISOR_L9"}
