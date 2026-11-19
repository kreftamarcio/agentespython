#!/usr/bin/env python3
"""
Módulo de Extração Contínua de Skills Python com Loop While True Resiliente.
Arquitetura SOTA para o Sovereign AI Hub sob governança do Coronel Revisor L9.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

# Configuração de Logger com padrão determinístico
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("LoopWhileBreak")

DEFAULT_SOURCE = Path("/home/doido/.gemini/config/skills")
DEFAULT_TARGET = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/skills")
DEFAULT_INDEX = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/python_skills_index.json")


@dataclass
class IterationResult:
    iteration: int
    item_name: str
    status: str
    is_python: bool
    py_files_count: int
    elapsed_ms: float
    error: Optional[str] = None


@dataclass
class SkillCandidate:
    folder_path: Path
    name: str = field(init=False)
    py_files: List[Path] = field(default_factory=list)
    has_codeblocks: bool = False
    has_keywords: bool = False

    def __post_init__(self):
        self.name = self.folder_path.name

    def inspect(self) -> bool:
        if not self.folder_path.is_dir():
            return False

        # 1. Checagem de arquivos .py existentes
        self.py_files = list(self.folder_path.glob("**/*.py"))

        # 2. Varredura do manifesto SKILL.md
        skill_md = self.folder_path / "SKILL.md"
        if skill_md.exists():
            try:
                content = skill_md.read_text(encoding="utf-8", errors="ignore")
                if "```python" in content:
                    self.has_codeblocks = True

                keywords = ("python", "pip", "uv", "pytest", "import ", "def ")
                content_lower = content.lower()
                if any(kw in content_lower for kw in keywords):
                    self.has_keywords = True
            except OSError as err:
                logger.warning(f"Erro ao acessar {skill_md}: {err}")

        return bool(self.py_files or self.has_codeblocks or self.has_keywords)


class ContinuousSkillsExtractor:
    """
    Processador contínuo utilizando o padrão de arquitetura `while True`
    com condições explícitas de término via `break` e telemetria de progresso.
    """

    def __init__(
        self,
        source_dir: Path,
        target_dir: Path,
        index_file: Path,
        max_safety_iterations: int = 1000,
    ) -> None:
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)
        self.index_file = Path(index_file)
        self.max_safety_iterations = max_safety_iterations

        self.queue: List[Path] = []
        self.history: List[IterationResult] = []
        self.extracted_records: List[Dict[str, Any]] = []

    def load_queue(self) -> int:
        if not self.source_dir.exists():
            logger.error(f"Diretório fonte inexistente: {self.source_dir}")
            return 0
        dirs = [p for p in self.source_dir.iterdir() if p.is_dir()]
        self.queue = sorted(dirs, key=lambda x: x.name)
        logger.info(f"Fila alimentada com {len(self.queue)} skills a processar.")
        return len(self.queue)

    def _sync_candidate(self, candidate: SkillCandidate) -> None:
        dest_folder = self.target_dir / candidate.name
        dest_folder.mkdir(parents=True, exist_ok=True)

        skill_md = candidate.folder_path / "SKILL.md"
        if skill_md.exists():
            shutil.copy2(skill_md, dest_folder / "SKILL.md")

        for py_path in candidate.py_files:
            rel = py_path.relative_to(candidate.folder_path)
            dest_file = dest_folder / rel
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(py_path, dest_file)

        if candidate.has_codeblocks and not candidate.py_files:
            self._extract_embedded_snippets(candidate, dest_folder)

    def _extract_embedded_snippets(self, candidate: SkillCandidate, dest: Path) -> None:
        skill_md = candidate.folder_path / "SKILL.md"
        if not skill_md.exists():
            return

        try:
            content = skill_md.read_text(encoding="utf-8", errors="ignore")
            snippets = []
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

            if snippets:
                scripts_dir = dest / "scripts"
                scripts_dir.mkdir(parents=True, exist_ok=True)
                target_script = scripts_dir / "extracted_snippets.py"
                with open(target_script, "w", encoding="utf-8") as fp:
                    fp.write("#!/usr/bin/env python3\n")
                    fp.write(f'"""Snippets Python extraídos de {candidate.name}"""\n\n')
                    for i, snip in enumerate(snippets, start=1):
                        fp.write(f"# --- Snippet #{i} ---\n{snip}\n\n")
        except OSError as e:
            logger.warning(f"Falha ao extrair snippets de {candidate.name}: {e}")

    def run(self) -> Dict[str, Any]:
        """
        Executa o loop contínuo `while True` com telemetria rigorosa e breaks de parada.
        """
        total_items = self.load_queue()
        if total_items == 0:
            logger.warning("Fila vazia na inicialização. Interrompendo execução.")
            return {"status": "EMPTY_QUEUE", "processed": 0, "extracted": 0}

        iteration = 0
        processed_count = 0
        extracted_count = 0
        termination_reason = "UNKNOWN"

        logger.info(
            f"Iniciando loop contínuo `while True`. Total na fila: {total_items} | "
            f"Teto de Segurança: {self.max_safety_iterations} iterações."
        )

        # =========================================================================
        # CICLO CONTÍNUO SOTA: WHILE TRUE COM BREAK DUPLO E TELEMETRIA POR ITERAÇÃO
        # =========================================================================
        while True:
            iteration += 1
            t_start = time.perf_counter()

            # --- Condição de Parada 1: Esgotamento Normal da Fila (Break Primário) ---
            if not self.queue:
                termination_reason = "QUEUE_EXHAUSTED"
                logger.info(
                    f"[BREAK DETERMINÍSTICO] Fila de trabalho 100% consumida após "
                    f"{iteration - 1} iterações completas."
                )
                break

            # --- Condição de Parada 2: Proteção Anti-Loop Infinito (Break Secundário) ---
            if iteration > self.max_safety_iterations:
                termination_reason = "MAX_ITERATIONS_CEILING_REACHED"
                logger.warning(
                    f"[BREAK DE SEGURANÇA] Teto máximo de {self.max_safety_iterations} "
                    f"iterações atingido. Evitando loop infinito."
                )
                break

            # Retira o próximo elemento da fila (FIFO)
            current_folder = self.queue.pop(0)
            processed_count += 1
            progress_pct = (processed_count / total_items) * 100

            status_str = "SKIPPED_NON_PYTHON"
            is_py = False
            py_count = 0
            err_msg: Optional[str] = None

            try:
                candidate = SkillCandidate(folder_path=current_folder)
                is_py = candidate.inspect()

                if is_py:
                    self._sync_candidate(candidate)
                    extracted_count += 1
                    status_str = "EXTRACTED_PYTHON"
                    py_count = len(candidate.py_files)

                    self.extracted_records.append({
                        "name": candidate.name,
                        "source": str(candidate.folder_path),
                        "py_files_count": py_count,
                        "has_codeblocks": candidate.has_codeblocks,
                        "has_keywords": candidate.has_keywords,
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    })

            except Exception as exc:
                status_str = "ERROR"
                err_msg = str(exc)
                logger.error(f"[Iter #{iteration:03d}] Erro em {current_folder.name}: {exc}")

            finally:
                elapsed_ms = (time.perf_counter() - t_start) * 1000.0

                result = IterationResult(
                    iteration=iteration,
                    item_name=current_folder.name,
                    status=status_str,
                    is_python=is_py,
                    py_files_count=py_count,
                    elapsed_ms=elapsed_ms,
                    error=err_msg,
                )
                self.history.append(result)

                # --- Telemetria e Logs de Progresso a Cada Iteração ---
                logger.info(
                    f"[Iter #{iteration:03d}] "
                    f"[{progress_pct:5.1f}% | {processed_count:03d}/{total_items:03d}] "
                    f"Item: {current_folder.name:<32} "
                    f"Status: {status_str:<18} "
                    f"PythonExtracted: {extracted_count:<3d} "
                    f"Latência: {elapsed_ms:6.2f}ms"
                )

        # Salva catálogo consolidado
        self._write_catalog()

        return {
            "status": "COMPLETED",
            "termination_reason": termination_reason,
            "total_iterations": iteration - 1,
            "total_processed": processed_count,
            "total_python_extracted": extracted_count,
            "catalog_path": str(self.index_file),
        }

    def _write_catalog(self) -> None:
        try:
            self.index_file.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "engine": "agentespython-loop-while-break",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "total_skills": len(self.extracted_records),
                "skills": self.extracted_records,
            }
            with open(self.index_file, "w", encoding="utf-8") as fp:
                json.dump(payload, fp, indent=2, ensure_ascii=False)
            logger.info(f"Catálogo registrado com sucesso em: {self.index_file}")
        except OSError as e:
            logger.error(f"Falha ao registrar catálogo: {e}")


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    target = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_TARGET
    index = Path(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_INDEX

    pipeline = ContinuousSkillsExtractor(
        source_dir=source,
        target_dir=target,
        index_file=index,
        max_safety_iterations=1000,
    )
    result = pipeline.run()
    print("\n" + "=" * 60)
    print("RESUMO DA EXECUÇÃO - LOOP WHILE BREAK:")
    print(json.dumps(result, indent=2))
    print("=" * 60)


if __name__ == "__main__":
    main()
