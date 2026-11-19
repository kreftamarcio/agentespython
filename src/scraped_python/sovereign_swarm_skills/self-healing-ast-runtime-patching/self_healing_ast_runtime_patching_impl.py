"""Self-Healing runtime division guard injector."""
import ast
from typing import Dict, Any

class DivisionGuardTransformer(ast.NodeTransformer):
    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        self.generic_visit(node)
        if isinstance(node.op, ast.Div):
            guard = ast.IfExp(
                test=ast.Compare(left=node.right, ops=[ast.NotEq()], comparators=[ast.Constant(value=0)]),
                body=node.right,
                orelse=ast.Constant(value=1e-9),
            )
            node.right = guard
        return node

def patch_code(code_str: str) -> str:
    tree = ast.parse(code_str)
    repaired = DivisionGuardTransformer().visit(tree)
    ast.fix_missing_locations(repaired)
    return ast.unparse(repaired)

def test_healing() -> Dict[str, Any]:
    src = "def div(a, b): return a / b"
    patched = patch_code(src)
    return {"patched": patched, "repaired": "1e-9" in patched}
