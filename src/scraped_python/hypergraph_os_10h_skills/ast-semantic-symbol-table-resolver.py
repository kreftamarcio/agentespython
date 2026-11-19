"""AST Scope Resolver."""
import ast
from typing import Set, Tuple

class ScopeResolver:
    @classmethod
    def resolve(cls, src: str) -> Tuple[Set[str], Set[str]]:
        tree = ast.parse(src)
        def_sym, use_sym = set(), set()
        for n in ast.walk(tree):
            if isinstance(n, ast.FunctionDef): def_sym.add(n.name)
            elif isinstance(n, ast.Name):
                if isinstance(n.ctx, ast.Store): def_sym.add(n.id)
                elif isinstance(n.ctx, ast.Load): use_sym.add(n.id)
        return def_sym, use_sym
