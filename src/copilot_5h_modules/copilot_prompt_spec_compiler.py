"""
copilot_prompt_spec_compiler.py
Compila especificações declarativas de regras em instruções canônicas para o Copilot.
"""
from __future__ import annotations
from typing import Dict, List

class CopilotPromptCompiler:
    __slots__ = ("role", "rules", "anti_slop_clauses")
    def __init__(self, role: str) -> None:
        self.role = role
        self.rules: list[str] = []
        self.anti_slop_clauses: list[str] = []

    def add_rule(self, rule: str) -> None:
        self.rules.append(rule)

    def add_anti_slop(self, clause: str) -> None:
        self.anti_slop_clauses.append(clause)

    def compile_markdown(self) -> str:
        lines = [
            f"# Copilot System Spec: {self.role}",
            "## Rules:",
            *[f"- {r}" for r in self.rules],
            "## Anti-Slop Enforcement:",
            *[f"- [MANDATORY] {c}" for c in self.anti_slop_clauses]
        ]
        return "\n".join(lines)
