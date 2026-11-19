"""Symbol resolution verifier auditing declared vs loaded identifiers."""
import ast
from typing import Set, Dict, Any

class LexicalScopeAuditor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.declared: Set[str] = set()
        self.loaded: Set[str] = set()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.declared.add(node.name)
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if isinstance(node.ctx, ast.Store):
            self.declared.add(node.id)
        elif isinstance(node.ctx, ast.Load):
            self.loaded.add(node.id)
        self.generic_visit(node)

def audit_symbols_in_module(code_source: str) -> Dict[str, Any]:
    auditor = LexicalScopeAuditor()
    tree = ast.parse(code_source)
    auditor.visit(tree)
    return {"declared_count": len(auditor.declared), "loaded_count": len(auditor.loaded)}
