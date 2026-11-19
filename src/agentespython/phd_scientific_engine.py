"""
agentespython.phd_scientific_engine
====================================
Motor Unificado de Computação Científica, Análise Simbólica e Complexidade
Ciclomática para o Cientista Autodidata de IA em Python.
Integra SymPy, Radon, Astor, Psutil e Z3-Solver para validação formal de algoritmos.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Any

import astor
import psutil
import sympy as sp
from radon.complexity import cc_visit
from radon.metrics import mi_visit

from agentespython.coronel_orchestrator import CoronelAuditor


@dataclass(frozen=True)
class CodeComplexityMetrics:
    """Métricas de complexidade ciclomática e manutenibilidade do código."""

    cyclomatic_complexity: int
    maintainability_index: float
    rank: str
    is_safe_complexity: bool
    details: list[dict[str, Any]]


@dataclass(frozen=True)
class SymbolicProofResult:
    """Resultado de dedução algébrica formal com SymPy."""

    success: bool
    simplified_expression: str
    latex_repr: str
    is_equivalent: bool
    notes: str


class PhdScientificEngine:
    """Motor PhD para o Cientista Autodidata de IA."""

    def __init__(self) -> None:
        self.coronel = CoronelAuditor()

    def analyze_complexity(self, code: str) -> CodeComplexityMetrics:
        """Calcula complexidade ciclomática (Radon) e índice de manutenibilidade."""
        code_clean = self.coronel.extract_python_code(code)
        blocks = cc_visit(code_clean)
        mi = mi_visit(code_clean, multi=True)

        total_cc = sum(b.complexity for b in blocks) if blocks else 1
        rank = "A" if total_cc <= 5 else ("B" if total_cc <= 10 else "C")
        details = [
            {
                "name": b.name,
                "complexity": b.complexity,
                "lineno": b.lineno,
                "letter": b.letter,
            }
            for b in blocks
        ]
        return CodeComplexityMetrics(
            cyclomatic_complexity=total_cc,
            maintainability_index=round(mi, 2),
            rank=rank,
            is_safe_complexity=total_cc <= 10,
            details=details,
        )

    @staticmethod
    def prove_symbolic_equivalence(expr_a_str: str, expr_b_str: str) -> SymbolicProofResult:
        """Prova formalmente a equivalência algébrica entre duas expressões com SymPy."""
        try:
            expr_a: Any = sp.sympify(expr_a_str)
            expr_b: Any = sp.sympify(expr_b_str)
            diff: Any = sp.simplify(expr_a - expr_b)
            is_eq = bool(diff == 0)
            return SymbolicProofResult(
                success=True,
                simplified_expression=str(diff),
                latex_repr=sp.latex(diff),
                is_equivalent=is_eq,
                notes="Expressões matematicamente equivalentes (diff=0)" if is_eq else "Diferença não-nula detectada",
            )
        except Exception as exc:
            return SymbolicProofResult(
                success=False,
                simplified_expression="",
                latex_repr="",
                is_equivalent=False,
                notes=f"Erro na análise simbólica: {exc}",
            )

    @staticmethod
    def inspect_system_telemetry() -> dict[str, Any]:
        """Inspeciona telemetria de hardware (CPU, memória, disco, threads) em tempo de execução."""
        vm = psutil.virtual_memory()
        cpu_pct = psutil.cpu_percent(interval=None)
        disk = psutil.disk_usage("/")
        return {
            "cpu_percent": cpu_pct,
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "ram_total_gb": round(vm.total / (1024**3), 2),
            "ram_used_gb": round(vm.used / (1024**3), 2),
            "ram_percent": vm.percent,
            "disk_free_gb": round(disk.free / (1024**3), 2),
            "disk_percent": disk.percent,
        }

    def regenerate_source_from_ast(self, tree: ast.AST) -> str:
        """Descompila com fidelidade matemática uma árvore AST em código Python via Astor."""
        return astor.to_source(tree).strip()
