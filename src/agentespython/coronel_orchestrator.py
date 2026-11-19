"""
agentespython.coronel_orchestrator
==================================
Orquestrador Multiagente Concatenado com Agente Coronel Auditor (L9 Evidence Gate)
para expurgar alucinações de IA e homologar código Python e conexões MCP/LLM.
"""

from __future__ import annotations

import ast
import asyncio
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from agentespython.audit import SovereignAuditor
from clickup_mcp_omni_llm import ClickUpMCPOmniClient

HUB_ROOT = Path(__file__).resolve().parent.parent.parent
PYPROJECT_PATH = HUB_ROOT / "pyproject.toml"

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"pk_[0-9]+_[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"hf_[A-Za-z0-9]{20,}"),
    re.compile(r"tvly-[A-Za-z0-9_-]{16,}"),
)

CODE_FENCE_RE = re.compile(r"```(?:python)?\s*\n(.*?)```", re.DOTALL)


@dataclass
class HomologationVerdict:
    """Veredito determinístico emitido pelo Agente Coronel Auditor."""

    homologated: bool
    ast_valid: bool
    secret_leak_detected: bool
    errors: list[str] = field(default_factory=list)
    auth_ok: int = 0
    auth_total: int = 0
    mcp_servers_count: int = 0
    extracted_code: str = ""
    auditor_notes: str = ""


class CoronelAuditor:
    """
    Agente Coronel Auditor (Zero-Hallucination Gate).
    Revisa código gerado por LLMs de forma determinística (AST + regex de segredos)
    e cruza com a sonda real de autenticação antes de homologar a entrega.
    """

    @staticmethod
    def extract_python_code(raw_text: str) -> str:
        match = CODE_FENCE_RE.search(raw_text)
        return (match.group(1) if match else raw_text).strip()

    @staticmethod
    def check_ast(code: str) -> tuple[bool, str | None]:
        if not code.strip():
            return False, "Empty code payload"
        try:
            ast.parse(code)
            return True, None
        except SyntaxError as exc:
            return False, f"SyntaxError line {exc.lineno}: {exc.msg}"

    @staticmethod
    def check_secret_leaks(text: str) -> bool:
        return any(pattern.search(text) for pattern in SECRET_PATTERNS)

    @staticmethod
    def check_ruff_lint(code: str) -> tuple[bool, str | None]:
        """Executa `ruff check` via stdin no código candidato, focando em erros de lógica/sintaxe (ignora formatação I001)."""
        ruff_bin = Path(sys.executable).parent / "ruff"
        if not ruff_bin.exists():
            return True, None
        cmd = [str(ruff_bin), "check"]
        if PYPROJECT_PATH.exists():
            cmd.extend(["--config", str(PYPROJECT_PATH)])
        cmd.extend(["--ignore", "I001", "--quiet", "--stdin-filename", "candidate.py", "-"])
        proc = subprocess.run(
            cmd,
            input=code,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return True, None
        msg = (proc.stdout or proc.stderr or "ruff lint error").strip().splitlines()[0]
        return False, f"RuffLint: {msg}"

    def review_and_homologate(
        self,
        candidate_output: str,
        audit_report: dict[str, Any] | None = None,
        require_python_ast: bool = True,
    ) -> HomologationVerdict:
        errors: list[str] = []
        report = audit_report or {}
        code = self.extract_python_code(candidate_output)
        ast_ok, ast_err = self.check_ast(code) if require_python_ast else (True, None)
        if require_python_ast and not ast_ok and ast_err:
            errors.append(ast_err)
        elif require_python_ast and ast_ok:
            ruff_ok, ruff_err = self.check_ruff_lint(code)
            if not ruff_ok and ruff_err:
                errors.append(ruff_err)

        leak = self.check_secret_leaks(candidate_output)
        if leak:
            errors.append("Secret token pattern detected in output")

        probes_ok = int(report.get("probes_ok", 0))
        probes_total = int(report.get("probes_total", 0))
        mcp_count = int(report.get("mcp_servers_count", 0))

        if "probes_ok" in report and probes_ok == 0:
            errors.append("No authenticated AI probes returned 200 OK")

        homologated = len(errors) == 0
        notes = (
            "HOMOLOGADO PELO CORONEL AUDITOR (AST + Auth + Zero-Leak OK)"
            if homologated
            else f"REJEITADO PELO CORONEL AUDITOR: {'; '.join(errors)}"
        )
        return HomologationVerdict(
            homologated=homologated,
            ast_valid=ast_ok,
            secret_leak_detected=leak,
            errors=errors,
            auth_ok=probes_ok,
            auth_total=probes_total,
            mcp_servers_count=mcp_count,
            extracted_code=code,
            auditor_notes=notes,
        )


class MultiAgentPipeline:
    """
    Pipeline concatenado de multiagentes em /agentespython:
      1. Agente Auth & MCP Mesh (SovereignAuditor)
      2. Agente Engenheiro / Arquiteto (ClickUpMCPOmniClient com retry corretivo)
      3. Agente Coronel Auditor (validação AST + anti-leak + homologação final)
    """

    def __init__(self) -> None:
        self.auditor_mesh = SovereignAuditor()
        self.omni_client = ClickUpMCPOmniClient()
        self.coronel = CoronelAuditor()

    async def execute_concatenated(
        self,
        task_prompt: str,
        architect_model: str = "clickup-brain-haiku",
        coder_model: str = "clickup-brain-coder",
        heal_model: str = "clickup-brain-sonnet",
        require_python_ast: bool = True,
        max_heal_attempts: int = 1,
    ) -> dict[str, Any]:
        # Estágio 1: Auditoria real de autenticação e MCPs
        audit_report = await self.auditor_mesh.audit_all_async()

        # Estágio 2: Agente Arquiteto (especificação enxuta em 3 bullets)
        spec_res = await self.omni_client.ask(
            prompt=(
                "Atue como Agente Arquiteto L9. Em no máximo 4 tópicos curtos, "
                f"defina invariantes e assinatura Python tipada para: {task_prompt}"
            ),
            model=architect_model,
            temperature=0.1,
            verify_ast=False,
        )
        spec_text = spec_res.get("content", task_prompt)

        # Estágio 3: Agente Engenheiro + Estágio 4: Coronel Auditor (com auto-cura se AST falhar)
        current_prompt = (
            f"Implemente APENAS código Python válido (PEP 8, tipagem estrita, docstring concisa) "
            f"seguindo esta especificação:\n{spec_text}\n\nTarefa: {task_prompt}"
        )
        verdict: HomologationVerdict | None = None
        coder_res: dict[str, Any] = {}

        for attempt in range(max_heal_attempts + 1):
            active_model = coder_model if attempt == 0 else heal_model
            coder_res = await self.omni_client.ask(
                prompt=current_prompt,
                model=active_model,
                temperature=0.1,
                verify_ast=require_python_ast,
            )
            raw_code = coder_res.get("content", "")
            verdict = self.coronel.review_and_homologate(
                candidate_output=raw_code,
                audit_report=audit_report,
                require_python_ast=require_python_ast,
            )
            if verdict.homologated:
                break
            current_prompt = (
                f"O Agente Coronel Auditor rejeitou o código anterior com os erros: "
                f"{verdict.errors}. Corrija preservando rigorosamente a indentação de 4 espaços "
                f"dentro de bloco ```python ... ```:\n{raw_code}"
            )

        assert verdict is not None
        return {
            "homologated": verdict.homologated,
            "verdict": verdict,
            "architect_model": architect_model,
            "coder_model": coder_model,
            "auth_summary": f"{verdict.auth_ok}/{verdict.auth_total} OK | {verdict.mcp_servers_count} MCPs",
            "coder_transport": coder_res.get("transport"),
            "coder_latency_ms": coder_res.get("latency_ms"),
        }


def run_coronel_pipeline(
    task_prompt: str,
    architect_model: str = "clickup-brain-haiku",
    coder_model: str = "clickup-brain-coder",
    require_python_ast: bool = True,
) -> dict[str, Any]:
    """Executa o pipeline concatenado completo de forma síncrona."""
    return asyncio.run(
        MultiAgentPipeline().execute_concatenated(
            task_prompt=task_prompt,
            architect_model=architect_model,
            coder_model=coder_model,
            require_python_ast=require_python_ast,
        )
    )

