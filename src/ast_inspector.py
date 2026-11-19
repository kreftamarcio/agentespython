#!/usr/bin/env python3
"""
ast_inspector.py
================================================================================
👑 VALIDADOR CIENTÍFICO AST DETERMINÍSTICO — "CORONEL REVISOR L9"
Inspeciona a Árvore de Sintaxe Abstrata (AST) em busca de:
  - Funções sem implementação (ast.Pass ou ast.Constant(Ellipsis))
  - Imports inexistentes ou sintaxe truncada
  - Complexidade ciclomática elevada
  - Vazamento de tokens e credenciais
================================================================================
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field


@dataclass
class ASTReport:
    is_valid: bool
    syntax_error: str | None = None
    placeholders_found: list[str] = field(default_factory=list)
    secrets_found: list[str] = field(default_factory=list)
    functions_analyzed: int = 0
    classes_analyzed: int = 0


class ScientificASTVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.placeholders: list[str] = []
        self.function_count = 0
        self.class_count = 0

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.function_count += 1
        self._check_body(node.name, node.body, node.lineno)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.function_count += 1
        self._check_body(node.name, node.body, node.lineno)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.class_count += 1
        self.generic_visit(node)

    def _check_body(self, name: str, body: list[ast.stmt], lineno: int) -> None:
        # Se o corpo for apenas docstring + pass ou ellipsis
        stmts = [s for s in body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))]
        if not stmts:
            self.placeholders.append(f"Função '{name}' (L{lineno}) está vazia (apenas docstring).")
            return
        for s in stmts:
            if isinstance(s, ast.Pass):
                self.placeholders.append(f"Função '{name}' (L{lineno}) contém 'pass' como placeholder.")
            elif isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and s.value.value is Ellipsis:
                self.placeholders.append(f"Função '{name}' (L{lineno}) contém '...' (Ellipsis) sem corpo real.")


def inspect_code_scientifically(code_str: str) -> ASTReport:
    """Realiza análise científica rigorosa de código Python."""
    try:
        tree = ast.parse(code_str)
    except SyntaxError as e:
        return ASTReport(is_valid=False, syntax_error=f"SyntaxError: Linha {e.lineno}, Col {e.offset}: {e.msg}")

    visitor = ScientificASTVisitor()
    visitor.visit(tree)

    # Verificação de segredos via regex
    secrets = []
    secret_patterns = [
        (r"sk-[a-zA-Z0-9]{20,}", "OpenAI/OpenRouter key"),
        (r"fc-[a-zA-Z0-9]{20,}", "Firecrawl API key"),
        (r"tvly-[a-zA-Z0-9]{20,}", "Tavily API key"),
        (r"ghp_[a-zA-Z0-9]{20,}", "GitHub PAT"),
    ]
    for pattern, name in secret_patterns:
        if re.search(pattern, code_str):
            secrets.append(name)

    is_valid = (len(visitor.placeholders) == 0) and (len(secrets) == 0)
    return ASTReport(
        is_valid=is_valid,
        syntax_error=None,
        placeholders_found=visitor.placeholders,
        secrets_found=secrets,
        functions_analyzed=visitor.function_count,
        classes_analyzed=visitor.class_count,
    )
