"""AST Type Inference."""
import ast

class TypeInfer:
    @classmethod
    def infer_ret(cls, src: str) -> str:
        try:
            tree = ast.parse(src)
        except SyntaxError:
            return "syntax_error"
        for node in ast.walk(tree):
            if isinstance(node, ast.Return) and node.value:
                if isinstance(node.value, ast.Constant):
                    return type(node.value.value).__name__
                if isinstance(node.value, ast.BinOp):
                    return "float" if isinstance(node.value.op, ast.Div) else "numeric"
        return "any"
