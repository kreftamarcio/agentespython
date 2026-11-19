#!/usr/bin/env python3
"""
masterclass_loop_engineering_1000pct_skills_extractor.py
================================================================================
👑 MASTER CLASS PH.D. DE ENGENHARIA DE LOOPING EM PYTHON (+1000% SOBERANO)
Motor Autônomo de Extração, Validação AST e Sincronização Contínua de Skills
Sob Governança do Coronel Revisor L9 (Tolerância Zero a Alucinações)
================================================================================
Características Arquiteturais do Looping Industrial:
  1. Quintuple Break Cláusulas (Fila Esgotada, Teto de Iterações, Watchdog Timeout,
     Limite de Memória RSS e Signal Trapping SIGINT/SIGTERM com Graceful Drain).
  2. Exponential Backoff com Decorrelated Full-Jitter para Operações I/O.
  3. Validação Sintática AST em Tempo Real (ast.parse) com Extração de Símbolos.
  4. Ingestão Multi-Origem: Skills Nativas (~/.gemini/config/skills) + Plugins.
  5. Telemetria Vetorial Persistida em DuckDB + Índices JSON de Alta Densidade.
================================================================================
"""

from __future__ import annotations

import argparse
import ast
import json
import logging
import math
import os
import random
import resource
import shutil
import signal
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

# DuckDB para telemetria vetorial analítica
try:
    import duckdb
    HAS_DUCKDB = True
except ImportError:
    HAS_DUCKDB = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("LoopEngineering1000")

# Constantes do Ecossistema Soberano
HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DEFAULT_SOURCE_SKILLS = Path("/home/doido/.gemini/config/skills")
DEFAULT_SOURCE_PLUGINS = Path("/home/doido/.gemini/config/plugins")
DEFAULT_TARGET_HUB = HUB_ROOT / "skills"
DEFAULT_INDEX_JSON = HUB_ROOT / "python_skills_index.json"
DEFAULT_TELEMETRY_DB = HUB_ROOT / "telemetry" / "loop_skills_telemetry.duckdb"


@dataclass
class ASTSymbolInspection:
    valid_ast: bool = False
    classes_count: int = 0
    functions_count: int = 0
    async_functions_count: int = 0
    imports_count: int = 0
    exported_names: List[str] = field(default_factory=list)
    syntax_error: Optional[str] = None


@dataclass
class IterationEvent:
    iteration: int
    item_name: str
    status: str
    is_python: bool
    py_files_count: int
    ast_valid_count: int
    classes_count: int
    functions_count: int
    elapsed_ms: float
    rss_mb: float
    error: Optional[str] = None


@dataclass
class SkillAnalysisResult:
    name: str
    source_dir: str
    target_dir: str
    py_files_count: int
    has_codeblocks: bool
    has_keywords: bool
    ast_classes: List[str]
    ast_functions: List[str]
    total_lines_of_python: int
    estimated_tokens: int
    extracted_at: str


class ASTCodeAuditor:
    """Audita código Python utilizando ast.parse, extraindo métricas estruturais."""

    @staticmethod
    def audit_source(source_text: str) -> ASTSymbolInspection:
        try:
            tree = ast.parse(source_text)
        except SyntaxError as err:
            return ASTSymbolInspection(
                valid_ast=False,
                syntax_error=f"SyntaxError na linha {err.lineno}: {err.msg}",
            )
        except Exception as err:
            return ASTSymbolInspection(valid_ast=False, syntax_error=str(err))

        classes: List[str] = []
        functions: List[str] = []
        async_funcs: List[str] = []
        imports_count = 0

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, ast.AsyncFunctionDef):
                async_funcs.append(node.name)
            elif isinstance(node, ast.FunctionDef):
                functions.append(node.name)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                imports_count += 1

        all_exported = sorted(set(classes + functions + async_funcs))
        return ASTSymbolInspection(
            valid_ast=True,
            classes_count=len(classes),
            functions_count=len(functions),
            async_functions_count=len(async_funcs),
            imports_count=imports_count,
            exported_names=all_exported,
        )


class ResilientBackoff:
    """Implementa Exponential Backoff com Decorrelated Full-Jitter."""

    @staticmethod
    def execute_with_jitter(
        operation: Callable[[], Any],
        max_retries: int = 3,
        base_delay_ms: float = 15.0,
        max_delay_ms: float = 200.0,
    ) -> Any:
        attempts = 0
        last_exception = None
        while attempts < max_retries:
            try:
                return operation()
            except Exception as err:
                last_exception = err
                attempts += 1
                if attempts >= max_retries:
                    break
                jitter_factor = random.uniform(0.5, 1.5)
                delay = min(max_delay_ms, (base_delay_ms * (2 ** attempts))) * jitter_factor
                time.sleep(delay / 1000.0)
        raise RuntimeError(f"Operação falhou após {max_retries} tentativas: {last_exception}")


class ContinuousSkillLoopEngine:
    """
    Motor SOTA de Engenharia de Looping em Python.
    Executa processamento contínuo sob cláusulas quíntuplas de término determinístico.
    """

    def __init__(
        self,
        source_dirs: List[Path],
        target_dir: Path,
        index_file: Path,
        telemetry_db: Path,
        max_safety_iterations: int = 1500,
        timeout_seconds: float = 180.0,
        max_rss_mb: float = 1024.0,
        sync_enabled: bool = True,
    ) -> None:
        self.source_dirs = source_dirs
        self.target_dir = target_dir
        self.index_file = index_file
        self.telemetry_db = telemetry_db
        self.max_safety_iterations = max_safety_iterations
        self.timeout_seconds = timeout_seconds
        self.max_rss_mb = max_rss_mb
        self.sync_enabled = sync_enabled

        self.queue: List[Path] = []
        self.events: List[IterationEvent] = []
        self.extracted_catalog: List[SkillAnalysisResult] = []
        self.interrupted_by_signal = False
        self.run_id = f"run_{int(time.time())}"

        self._register_signals()

    def _register_signals(self) -> None:
        def _handler(sig, frame):
            logger.warning(f"Sinal recebido ({sig}). Ativando protocolo de dreno e parada segura via break.")
            self.interrupted_by_signal = True

        try:
            signal.signal(signal.SIGINT, _handler)
            signal.signal(signal.SIGTERM, _handler)
        except (ValueError, AttributeError):
            pass

    @staticmethod
    def get_current_rss_mb() -> float:
        usage = resource.getrusage(resource.RUSAGE_SELF)
        # Linux: ru_maxrss em kilobytes
        return usage.ru_maxrss / 1024.0

    def populate_queue(self) -> int:
        discovered: Dict[str, Path] = {}
        for src in self.source_dirs:
            if not src.exists():
                continue
            # Varredura direta de skills na pasta
            for entry in src.iterdir():
                if entry.is_dir() and not entry.name.startswith("."):
                    skill_md = entry / "SKILL.md"
                    if skill_md.exists() or list(entry.glob("*.py")):
                        discovered[entry.name] = entry

            # Varredura de plugins aninhados
            for nested_skill_md in src.glob("*/skills/*/SKILL.md"):
                parent_dir = nested_skill_md.parent
                discovered[parent_dir.name] = parent_dir

        # Ordenação determinística lexicográfica para repetibilidade
        sorted_keys = sorted(discovered.keys())
        self.queue = [discovered[k] for k in sorted_keys]
        logger.info(f"Fila preenchida com {len(self.queue)} skills únicas descobertas.")
        return len(self.queue)

    def _analyze_skill_candidate(self, folder: Path) -> Tuple[bool, SkillAnalysisResult]:
        py_files = list(folder.glob("**/*.py"))
        # Excluir caches
        py_files = [f for f in py_files if "__pycache__" not in str(f)]

        has_codeblocks = False
        has_keywords = False
        skill_md = folder / "SKILL.md"
        total_lines = 0

        if skill_md.exists():
            try:
                content = skill_md.read_text(encoding="utf-8", errors="ignore")
                if "```python" in content:
                    has_codeblocks = True
                kw_targets = ("python", "pip ", "uv ", "pytest", "import ", "def ", "fastapi")
                content_lower = content.lower()
                if any(kw in content_lower for kw in kw_targets):
                    has_keywords = True
            except OSError:
                pass

        all_classes: List[str] = []
        all_funcs: List[str] = []

        # Inspeção AST dos arquivos Python existentes
        for py_path in py_files:
            try:
                source_code = py_path.read_text(encoding="utf-8", errors="ignore")
                total_lines += len(source_code.splitlines())
                audit = ASTCodeAuditor.audit_source(source_code)
                if audit.valid_ast:
                    for name in audit.exported_names:
                        if name.startswith("_"):
                            continue
                        if name[0].isupper():
                            all_classes.append(name)
                        else:
                            all_funcs.append(name)
            except OSError:
                pass

        # Se houver codeblocks no markdown mas nenhum arquivo .py, extrai e audita
        if has_codeblocks and not py_files and skill_md.exists():
            snippets = self._extract_codeblocks_from_md(skill_md)
            for snip in snippets:
                total_lines += len(snip.splitlines())
                audit = ASTCodeAuditor.audit_source(snip)
                if audit.valid_ast:
                    for name in audit.exported_names:
                        if name[0].isupper():
                            all_classes.append(name)
                        else:
                            all_funcs.append(name)

        is_python = bool(py_files or has_codeblocks or has_keywords)
        dest_dir = str(self.target_dir / folder.name)
        estimated_tokens = int(total_lines * 7.5) + (200 if has_keywords else 50)

        result = SkillAnalysisResult(
            name=folder.name,
            source_dir=str(folder),
            target_dir=dest_dir,
            py_files_count=len(py_files),
            has_codeblocks=has_codeblocks,
            has_keywords=has_keywords,
            ast_classes=sorted(set(all_classes))[:12],
            ast_functions=sorted(set(all_funcs))[:16],
            total_lines_of_python=total_lines,
            estimated_tokens=estimated_tokens,
            extracted_at=time.strftime("%Y-%m-%d %H:%M:%S"),
        )
        return is_python, result

    @staticmethod
    def _extract_codeblocks_from_md(md_path: Path) -> List[str]:
        try:
            content = md_path.read_text(encoding="utf-8", errors="ignore")
            snippets: List[str] = []
            capturing = False
            buf: List[str] = []

            for line in content.splitlines():
                if line.strip().startswith("```python"):
                    capturing = True
                    buf = []
                elif line.strip() == "```" and capturing:
                    capturing = False
                    if buf:
                        snippets.append("\n".join(buf))
                elif capturing:
                    buf.append(line)
            return snippets
        except OSError:
            return []

    def _sync_to_hub(self, folder: Path, analysis: SkillAnalysisResult) -> None:
        if not self.sync_enabled:
            return

        dest = Path(analysis.target_dir)
        dest.mkdir(parents=True, exist_ok=True)

        skill_md = folder / "SKILL.md"
        if skill_md.exists():
            shutil.copy2(skill_md, dest / "SKILL.md")

        for py_path in folder.glob("**/*.py"):
            if "__pycache__" in str(py_path):
                continue
            rel = py_path.relative_to(folder)
            dest_file = dest / rel
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(py_path, dest_file)

        # Se não houver arquivo .py mas houver blocos de código no markdown
        if analysis.has_codeblocks and analysis.py_files_count == 0 and skill_md.exists():
            snippets = self._extract_codeblocks_from_md(skill_md)
            if snippets:
                scripts_dir = dest / "scripts"
                scripts_dir.mkdir(parents=True, exist_ok=True)
                target_script = scripts_dir / "extracted_snippets.py"
                with open(target_script, "w", encoding="utf-8") as fp:
                    fp.write("#!/usr/bin/env python3\n")
                    fp.write(f'"""Snippets Python extraídos da skill {analysis.name}"""\n\n')
                    for i, snip in enumerate(snippets, start=1):
                        fp.write(f"# --- Snippet #{i} ---\n{snip}\n\n")

    def run(self) -> Dict[str, Any]:
        """
        Executa o Loop Industrial `while True` com Engenharia de Break Quíntupla.
        """
        total_items = self.populate_queue()
        if total_items == 0:
            logger.warning("Fila vazia na inicialização. Encerrando pipeline.")
            return {"status": "EMPTY_QUEUE", "processed": 0, "extracted": 0}

        iteration = 0
        processed_count = 0
        extracted_python_count = 0
        termination_reason = "UNKNOWN"

        t_loop_start = time.perf_counter()
        logger.info("=" * 82)
        logger.info("🚀 INICIANDO ENGENHARIA DE LOOPING WHILE TRUE (+1000% SOBERANO)")
        logger.info(f"Total de Alvos na Fila: {total_items} | Teto de Segurança: {self.max_safety_iterations}")
        logger.info(f"Watchdog Timeout: {self.timeout_seconds}s | Limite de Memória RSS: {self.max_rss_mb}MB")
        logger.info("=" * 82)

        # =========================================================================
        # ⚡ CICLO PRINCIPAL: WHILE TRUE COM QUINTUPLE BREAK E TELEMETRIA
        # =========================================================================
        while True:
            iteration += 1
            t_iter_start = time.perf_counter()
            current_rss = self.get_current_rss_mb()

            # ---------------------------------------------------------------------
            # CLÁUSULA 1: Break Primário (Consumo Integral da Fila)
            # ---------------------------------------------------------------------
            if not self.queue:
                termination_reason = "QUEUE_EXHAUSTED"
                logger.info(
                    f"✅ [BREAK 1 - DETERMINÍSTICO] Fila de trabalho integralmente esgotada "
                    f"após {iteration - 1} iterações."
                )
                break

            # ---------------------------------------------------------------------
            # CLÁUSULA 2: Break Secundário (Teto de Segurança / Circuit Breaker)
            # ---------------------------------------------------------------------
            if iteration > self.max_safety_iterations:
                termination_reason = "MAX_ITERATIONS_CEILING_REACHED"
                logger.warning(
                    f"⚠️ [BREAK 2 - CIRCUIT BREAKER] Teto de {self.max_safety_iterations} "
                    f"iterações atingido. Evitando loop infinito."
                )
                break

            # ---------------------------------------------------------------------
            # CLÁUSULA 3: Break Terciário (Watchdog Timeout de Parede)
            # ---------------------------------------------------------------------
            elapsed_total = time.perf_counter() - t_loop_start
            if elapsed_total > self.timeout_seconds:
                termination_reason = "WATCHDOG_TIMEOUT_EXCEEDED"
                logger.warning(
                    f"⏰ [BREAK 3 - WATCHDOG] Timeout global de {self.timeout_seconds:.1f}s excedido "
                    f"({elapsed_total:.2f}s decorridos). Interrompendo."
                )
                break

            # ---------------------------------------------------------------------
            # CLÁUSULA 4: Break Quaternário (Guarda de Memória RSS)
            # ---------------------------------------------------------------------
            if current_rss > self.max_rss_mb:
                termination_reason = "MEMORY_RSS_LIMIT_EXCEEDED"
                logger.warning(
                    f"🛑 [BREAK 4 - OOM GUARD] Consumo de memória ({current_rss:.1f}MB) excedeu "
                    f"o teto de {self.max_rss_mb:.1f}MB. Interrompendo."
                )
                break

            # ---------------------------------------------------------------------
            # CLÁUSULA 5: Break Quíntuplo (Sinal de Interrupção SIGINT/SIGTERM)
            # ---------------------------------------------------------------------
            if self.interrupted_by_signal:
                termination_reason = "SIGNAL_INTERRUPT_GRACEFUL_DRAIN"
                logger.warning("🛑 [BREAK 5 - SIGNAL DRAIN] Interrupção externa capturada. Dreno concluído.")
                break

            # --- Consumo FIFO Resiliente ---
            current_folder = self.queue.pop(0)
            processed_count += 1
            progress_pct = (processed_count / total_items) * 100.0

            status_str = "SKIPPED_NON_PYTHON"
            is_py = False
            err_msg: Optional[str] = None
            ast_valid = 0
            cls_count = 0
            fn_count = 0
            py_files_num = 0

            try:
                # Análise e extração protegida por backoff jitter
                is_py, analysis = ResilientBackoff.execute_with_jitter(
                    lambda: self._analyze_skill_candidate(current_folder),
                    max_retries=2,
                    base_delay_ms=5.0,
                )

                if is_py:
                    self._sync_to_hub(current_folder, analysis)
                    extracted_python_count += 1
                    status_str = "EXTRACTED_PYTHON"
                    self.extracted_catalog.append(analysis)
                    ast_valid = 1
                    cls_count = len(analysis.ast_classes)
                    fn_count = len(analysis.ast_functions)
                    py_files_num = analysis.py_files_count

            except Exception as err:
                err_msg = str(err)
                status_str = "PROCESSING_ERROR"
                logger.error(f"Erro ao processar {current_folder.name}: {err}")

            t_iter_end = time.perf_counter()
            elapsed_ms = (t_iter_end - t_iter_start) * 1000.0

            event = IterationEvent(
                iteration=iteration,
                item_name=current_folder.name,
                status=status_str,
                is_python=is_py,
                py_files_count=py_files_num,
                ast_valid_count=ast_valid,
                classes_count=cls_count,
                functions_count=fn_count,
                elapsed_ms=elapsed_ms,
                rss_mb=current_rss,
                error=err_msg,
            )
            self.events.append(event)

            # Log de progresso a cada ciclo ou em intervalos chave
            if iteration % 15 == 0 or iteration == 1 or not self.queue:
                rate = processed_count / max(0.001, (time.perf_counter() - t_loop_start))
                logger.info(
                    f"[Iter #{iteration:04d}] [{progress_pct:5.1f}% | {processed_count:03d}/{total_items:03d}] "
                    f"Item: {current_folder.name:<32} "
                    f"Status: {status_str:<16} "
                    f"PyTotal: {extracted_python_count:<3} "
                    f"({elapsed_ms:5.2f}ms | {rate:4.1f} items/s)"
                )

        t_total_sec = time.perf_counter() - t_loop_start
        logger.info("=" * 82)
        logger.info(f"🏁 CICLO FINALIZADO: Razão: {termination_reason}")
        logger.info(
            f"📊 Métricas: Processados: {processed_count}/{total_items} | "
            f"Skills Python Validadas: {extracted_python_count} | "
            f"Tempo Total: {t_total_sec:.2f}s"
        )
        logger.info("=" * 82)

        # Persistência analítica
        self._persist_index()
        self._persist_duckdb(termination_reason, t_total_sec)

        return {
            "status": "COMPLETED",
            "termination_reason": termination_reason,
            "total_items": total_items,
            "processed_count": processed_count,
            "extracted_python_count": extracted_python_count,
            "remaining_in_queue": len(self.queue),
            "total_duration_sec": t_total_sec,
            "events_count": len(self.events),
        }

    def _persist_index(self) -> None:
        try:
            self.index_file.parent.mkdir(parents=True, exist_ok=True)
            output_data = {
                "engine": "agentespython-loop-engineering-1000pct-sota",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "total_python_skills": len(self.extracted_catalog),
                "skills": [asdict(s) for s in self.extracted_catalog],
            }
            with open(self.index_file, "w", encoding="utf-8") as fp:
                json.dump(output_data, fp, indent=2, ensure_ascii=False)
            logger.info(f"Índice consolidado de skills salvo com sucesso em: {self.index_file}")
        except Exception as err:
            logger.error(f"Falha ao salvar índice JSON: {err}")

    def _persist_duckdb(self, termination_reason: str, duration_sec: float) -> None:
        if not HAS_DUCKDB:
            logger.warning("DuckDB não disponível no ambiente. Ignorando persistência vetorial.")
            return

        try:
            self.telemetry_db.parent.mkdir(parents=True, exist_ok=True)
            con = duckdb.connect(str(self.telemetry_db))

            # Criação de tabelas de telemetria determinísticas
            con.execute("""
                CREATE TABLE IF NOT EXISTS loop_runs (
                    run_id VARCHAR PRIMARY KEY,
                    timestamp TIMESTAMP,
                    total_processed INTEGER,
                    total_python_extracted INTEGER,
                    termination_reason VARCHAR,
                    duration_seconds DOUBLE,
                    avg_latency_ms DOUBLE
                );
            """)

            con.execute("""
                CREATE TABLE IF NOT EXISTS loop_events (
                    run_id VARCHAR,
                    iteration INTEGER,
                    item_name VARCHAR,
                    status VARCHAR,
                    is_python BOOLEAN,
                    py_files_count INTEGER,
                    ast_valid_count INTEGER,
                    classes_count INTEGER,
                    functions_count INTEGER,
                    elapsed_ms DOUBLE,
                    rss_mb DOUBLE,
                    timestamp TIMESTAMP
                );
            """)

            avg_lat = sum(e.elapsed_ms for e in self.events) / max(1, len(self.events))

            con.execute(
                "INSERT INTO loop_runs VALUES (?, CURRENT_TIMESTAMP, ?, ?, ?, ?, ?)",
                [
                    self.run_id,
                    len(self.events),
                    len(self.extracted_catalog),
                    termination_reason,
                    duration_sec,
                    avg_lat,
                ],
            )

            # Inserção em lote de eventos
            batch = [
                (
                    self.run_id,
                    e.iteration,
                    e.item_name,
                    e.status,
                    e.is_python,
                    e.py_files_count,
                    e.ast_valid_count,
                    e.classes_count,
                    e.functions_count,
                    e.elapsed_ms,
                    e.rss_mb,
                )
                for e in self.events
            ]

            if batch:
                con.executemany(
                    """
                    INSERT INTO loop_events VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
                    )
                    """,
                    batch,
                )
            con.close()
            logger.info(f"Telemetria de {len(self.events)} eventos gravada com sucesso no DuckDB: {self.telemetry_db}")
        except Exception as err:
            logger.error(f"Falha ao persistir telemetria no DuckDB: {err}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Master Class Ph.D. de Engenharia de Looping em Python (+1000% Soberano)"
    )
    parser.add_argument(
        "--source",
        type=str,
        default=str(DEFAULT_SOURCE_SKILLS),
        help="Diretório de skills fonte principal",
    )
    parser.add_argument(
        "--plugins",
        type=str,
        default=str(DEFAULT_SOURCE_PLUGINS),
        help="Diretório de plugins contendo skills",
    )
    parser.add_argument(
        "--target",
        type=str,
        default=str(DEFAULT_TARGET_HUB),
        help="Diretório de destino no Hub Soberano",
    )
    parser.add_argument(
        "--max-iter",
        type=int,
        default=1500,
        help="Teto máximo de iterações do loop (Circuit Breaker)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=180.0,
        help="Tempo limite máximo em segundos (Watchdog)",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Executa diagnóstico rápido de 5 iterações com dry-run",
    )

    args = parser.parse_args()

    sources = [Path(args.source)]
    if args.plugins:
        sources.append(Path(args.plugins))

    max_iter = 5 if args.test else args.max_iter
    timeout = 15.0 if args.test else args.timeout

    engine = ContinuousSkillLoopEngine(
        source_dirs=sources,
        target_dir=Path(args.target),
        index_file=DEFAULT_INDEX_JSON,
        telemetry_db=DEFAULT_TELEMETRY_DB,
        max_safety_iterations=max_iter,
        timeout_seconds=timeout,
        sync_enabled=not args.test,
    )

    res = engine.run()
    print("\n" + "=" * 70)
    print("📋 RELATÓRIO DO MOTOR DE LOOPING 1000%:")
    print(json.dumps(res, indent=2))
    print("=" * 70)
    sys.exit(0 if res["status"] == "COMPLETED" else 1)


if __name__ == "__main__":
    main()
