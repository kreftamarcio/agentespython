"""
agentespython.l9_ast_auditor
============================
Auditor Determinístico de AST e Integridade Sintática L9 para o Hub Soberano.
Garante Zero Alucinação validando árvores de sintaxe e importações contra as bibliotecas
instaladas e o catálogo de skills do hub.
Persistência e isolamento transacional via DuckDB.
"""

from __future__ import annotations

import ast
import asyncio
import importlib.metadata
import sys
import time
from pathlib import Path
from typing import Any

import duckdb
from pydantic import BaseModel, ConfigDict, Field

DEFAULT_DB_PATH = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/telemetry/masterclass_worker_state.duckdb")


class ASTAuditVerdict(BaseModel):
    """Veredito determinístico de auditoria sintática e validação de imports."""

    model_config = ConfigDict(frozen=True)

    code_hash: str = Field(..., description="Hash SHA-256 do payload inspecionado")
    ast_valid: bool = Field(..., description="Indica conformidade sintática absoluta")
    imported_modules: list[str] = Field(default_factory=list, description="Lista de módulos importados na AST")
    hallucinated_imports: list[str] = Field(default_factory=list, description="Imports rejeitados por ausência no ecossistema")
    syntax_error: str | None = Field(default=None, description="Mensagem de erro de sintaxe caso ocorra")
    execution_time_ms: float = Field(..., description="Tempo de auditoria em milissegundos")
    verdict: str = Field(..., description="Decisão final do auditor (HOMOLOGADO / VETADO)")


class DuckDBCheckpoint(BaseModel):
    """Registro imutável de transação de estado persistido em DuckDB."""

    model_config = ConfigDict(frozen=True)

    session_id: str
    cycle_index: int
    ast_verdict: ASTAuditVerdict
    timestamp: float = Field(default_factory=time.time)
    metadata: dict[str, Any] = Field(default_factory=dict)


class L9DeterministicAuditor:
    """Auditor estático determinístico de AST e gestor transacional DuckDB."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_duckdb_schema()

    def _init_duckdb_schema(self) -> None:
        with duckdb.connect(str(self.db_path)) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS worker_state_checkpoints (
                    session_id VARCHAR,
                    cycle_index INTEGER,
                    code_hash VARCHAR,
                    ast_valid BOOLEAN,
                    imported_modules VARCHAR[],
                    hallucinated_imports VARCHAR[],
                    verdict VARCHAR,
                    execution_time_ms DOUBLE,
                    timestamp DOUBLE,
                    metadata_json VARCHAR
                );
                """
            )

    @staticmethod
    def get_known_modules() -> set[str]:
        """Obtém conjunto canônico de módulos da biblioteca padrão e instalados."""
        std = set(sys.stdlib_module_names)
        installed = {
            dist.metadata["Name"].lower().replace("-", "_")
            for dist in importlib.metadata.distributions()
        }
        # Adiciona namespaces do hub local
        hub_internal = {"agentespython", "gitlens_ai_client", "ollama_free_client", "clickup_mcp_omni_llm"}
        return std | installed | hub_internal

    def audit_ast_and_imports(self, code: str) -> ASTAuditVerdict:
        """Inspeciona a árvore de sintaxe abstrata e valida rigorosamente cada importação."""
        t0 = time.perf_counter()
        import hashlib
        code_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()

        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return ASTAuditVerdict(
                code_hash=code_hash,
                ast_valid=False,
                syntax_error=f"SyntaxError line {e.lineno}: {e.msg}",
                execution_time_ms=round(elapsed_ms, 3),
                verdict="VETADO: Erro de Sintaxe",
            )

        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])

        known = self.get_known_modules()
        hallucinated = sorted([m for m in imported if m.lower() not in known and m not in known])

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        is_homologated = len(hallucinated) == 0

        verdict_str = (
            "HOMOLOGADO PELO AUDITOR DETERMINÍSTICO L9"
            if is_homologated
            else f"VETADO: Imports Não-Identificados: {hallucinated}"
        )

        return ASTAuditVerdict(
            code_hash=code_hash,
            ast_valid=True,
            imported_modules=sorted(imported),
            hallucinated_imports=hallucinated,
            syntax_error=None,
            execution_time_ms=round(elapsed_ms, 3),
            verdict=verdict_str,
        )

    async def persist_checkpoint_async(self, checkpoint: DuckDBCheckpoint) -> None:
        """Grava o checkpoint transacional em DuckDB assincronamente sem bloquear o event loop."""
        import json

        def _insert() -> None:
            with duckdb.connect(str(self.db_path)) as conn:
                conn.execute(
                    """
                    INSERT INTO worker_state_checkpoints VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        checkpoint.session_id,
                        checkpoint.cycle_index,
                        checkpoint.ast_verdict.code_hash,
                        checkpoint.ast_verdict.ast_valid,
                        checkpoint.ast_verdict.imported_modules,
                        checkpoint.ast_verdict.hallucinated_imports,
                        checkpoint.ast_verdict.verdict,
                        checkpoint.ast_verdict.execution_time_ms,
                        checkpoint.timestamp,
                        json.dumps(checkpoint.metadata),
                    ],
                )

        await asyncio.to_thread(_insert)

    async def run_audited_execution(
        self,
        session_id: str,
        cycle_index: int,
        code: str,
    ) -> tuple[ASTAuditVerdict, DuckDBCheckpoint]:
        """Audita AST e transaciona o estado dentro de um TaskGroup estruturado."""
        verdict = self.audit_ast_and_imports(code)
        checkpoint = DuckDBCheckpoint(
            session_id=session_id,
            cycle_index=cycle_index,
            ast_verdict=verdict,
            metadata={"status": "AUDITED"},
        )
        async with asyncio.TaskGroup() as tg:
            tg.create_task(self.persist_checkpoint_async(checkpoint))

        return verdict, checkpoint

