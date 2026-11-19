"""Genetic AST operator mutation engine."""
import ast
from typing import Dict, Any

class CodeMutator(ast.NodeTransformer):
    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        self.generic_visit(node)
        if isinstance(node.op, ast.Add):
            node.op = ast.Sub()
        return node

def mutate_code(src: str) -> str:
    tree = ast.parse(src)
    mutated = CodeMutator().visit(tree)
    ast.fix_missing_locations(mutated)
    return ast.unparse(mutated)

def test_mutator() -> Dict[str, Any]:
    c = "def f(x, y): return x + y"
    res = mutate_code(c)
    return {"mutated": res, "success": "-" in res}
