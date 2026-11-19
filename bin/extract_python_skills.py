#!/usr/bin/env python3
"""
Python Skills Extractor & Sync Pipeline for Sovereign AI Hub
Utiliza loop `while True` com controle de fluxo, break de seguranca e logs de progresso.
"""

import os
import sys
import time
import shutil
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("SkillsExtractor")

DEFAULT_SOURCE_DIR = Path("/home/doido/.gemini/config/skills")
DEFAULT_TARGET_HUB = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/skills")
INDEX_OUTPUT_PATH = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/python_skills_index.json")


class PythonSkillCandidate:
    def __init__(self, folder_path: Path):
        self.folder_path = folder_path
        self.name = folder_path.name
        self.python_files: List[Path] = []
        self.has_py_scripts = False
        self.has_python_keywords = False
        self.has_py_codeblocks = False
        self.skill_md_path = folder_path / "SKILL.md"

    def analyze(self) -> bool:
        """Determina se a skill possui artefatos ou instrucoes Python."""
        if not self.folder_path.is_dir():
            return False

        # 1. Procura arquivos .py diretos ou subdiretorios
        self.python_files = list(self.folder_path.glob("**/*.py"))
        if self.python_files:
            self.has_py_scripts = True

        # 2. Analisa SKILL.md
        if self.skill_md_path.exists():
            try:
                content = self.skill_md_path.read_text(encoding="utf-8", errors="ignore")
                
                # Checagem de blocos de codigo python
                if "```python" in content:
                    self.has_py_codeblocks = True

                # Checagem de palavras-chave pythonicas
                keywords = ["python", "pip ", "uv ", "pytest", "import ", "def "]
                content_lower = content.lower()
                if any(kw in content_lower for kw in keywords):
                    self.has_python_keywords = True
            except Exception as e:
                logger.warning(f"Erro ao ler {self.skill_md_path}: {e}")

        return self.has_py_scripts or self.has_py_codeblocks or self.has_python_keywords


class SkillExtractionPipeline:
    def __init__(
        self,
        source_dir: Path,
        target_dir: Path,
        index_file: Path,
        max_iterations: int = 1000
    ):
        self.source_dir = source_dir
        self.target_dir = target_dir
        self.index_file = index_file
        self.max_iterations = max_iterations
        self.queue: List[Path] = []
        self.extracted_skills: List[Dict[str, Any]] = []

    def populate_queue(self):
        """Preenche a fila com pastas de skills encontradas na fonte."""
        if not self.source_dir.exists():
            logger.error(f"Diretorio de origem nao existe: {self.source_dir}")
            return

        all_dirs = [p for p in self.source_dir.iterdir() if p.is_dir()]
        self.queue = sorted(all_dirs, key=lambda p: p.name)
        logger.info(f"Fila inicial carregada com {len(self.queue)} candidatos a partir de {self.source_dir}")

    def sync_to_hub(self, candidate: PythonSkillCandidate) -> bool:
        """Sincroniza a skill para o Hub e extrai scripts necessarios."""
        dest_folder = self.target_dir / candidate.name
        dest_folder.mkdir(parents=True, exist_ok=True)

        # Copia SKILL.md
        if candidate.skill_md_path.exists():
            shutil.copy2(candidate.skill_md_path, dest_folder / "SKILL.md")

        # Copia arquivos python existentes
        for py_file in candidate.python_files:
            rel_path = py_file.relative_to(candidate.folder_path)
            target_file = dest_folder / rel_path
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(py_file, target_file)

        # Se houver codeblocks python no SKILL.md mas nenhum .py, gera um script inicial extraido
        if candidate.has_py_codeblocks and not candidate.python_files:
            self._extract_embedded_python(candidate, dest_folder)

        return True

    def _extract_embedded_python(self, candidate: PythonSkillCandidate, dest_folder: Path):
        """Extrai blocos de codigo python de SKILL.md para scripts/extracted_snippets.py."""
        try:
            content = candidate.skill_md_path.read_text(encoding="utf-8", errors="ignore")
            snippets = []
            in_python_block = False
            curr_block = []

            for line in content.splitlines():
                if line.strip().startswith("```python"):
                    in_python_block = True
                    curr_block = []
                elif line.strip() == "```" and in_python_block:
                    in_python_block = False
                    if curr_block:
                        snippets.append("\n".join(curr_block))
                elif in_python_block:
                    curr_block.append(line)

            if snippets:
                scripts_dir = dest_folder / "scripts"
                scripts_dir.mkdir(parents=True, exist_ok=True)
                snippet_file = scripts_dir / "extracted_snippets.py"
                with open(snippet_file, "w", encoding="utf-8") as f:
                    f.write("#!/usr/bin/env python3\n")
                    f.write(f'"""Extracted Python code snippets from {candidate.name}/SKILL.md"""\n\n')
                    for idx, snip in enumerate(snippets, start=1):
                        f.write(f"# --- Snippet {idx} ---\n")
                        f.write(snip)
                        f.write("\n\n")
        except Exception as e:
            logger.warning(f"Falha ao extrair blocos de codigo de {candidate.name}: {e}")

    def run(self):
        """Loop continuo de processamento com while True e parada de seguranca."""
        self.populate_queue()
        total_items = len(self.queue)
        if total_items == 0:
            logger.warning("Fila vazia. Finalizando pipeline.")
            return

        iteration = 0
        processed_count = 0
        python_skills_count = 0

        logger.info(f"Iniciando loop de extracao continua. Limite maximo: {self.max_iterations}")

        # === LOOP WHILE TRUE CONTINUO ===
        while True:
            iteration += 1
            start_time = time.perf_counter()

            # Condicao de parada 1: Fila esgotada
            if not self.queue:
                logger.info(f"[PARADA] Fila de processamento completamente esgotada. Iteracoes totais: {iteration - 1}")
                break

            # Condicao de parada 2: Seguranca contra loops infinitos
            if iteration > self.max_iterations:
                logger.warning(
                    f"[BREAK DE SEGURANCA] Limite maximo de {self.max_iterations} iteracoes atingido. Encerrando."
                )
                break

            # Retira o proximo item da fila (FIFO)
            current_path = self.queue.pop(0)
            processed_count += 1
            progress_pct = (processed_count / total_items) * 100

            try:
                candidate = PythonSkillCandidate(current_path)
                is_python = candidate.analyze()

                status_label = "IGNORADO"
                if is_python:
                    self.sync_to_hub(candidate)
                    python_skills_count += 1
                    status_label = "EXTRAIDO_PYTHON"

                    self.extracted_skills.append({
                        "name": candidate.name,
                        "source_path": str(candidate.folder_path),
                        "has_py_scripts": candidate.has_py_scripts,
                        "has_py_codeblocks": candidate.has_py_codeblocks,
                        "python_files_count": len(candidate.python_files),
                        "extracted_at": time.strftime("%Y-%m-%d %H:%M:%S")
                    })

                elapsed = (time.perf_counter() - start_time) * 1000  # ms

                # Log de progresso a cada iteracao
                logger.info(
                    f"[Iter #{iteration:03d}] "
                    f"[{progress_pct:5.1f}% | {processed_count}/{total_items}] "
                    f"Skill: {candidate.name:<32} "
                    f"Status: {status_label:<16} "
                    f"PyCount: {python_skills_count:<3} "
                    f"({elapsed:.2f}ms)"
                )

            except Exception as err:
                logger.error(f"[Iter #{iteration:03d}] Falha ao processar {current_path.name}: {err}", exc_info=False)

        # Salvamento do indice consolidado no Hub
        self._save_index()
        logger.info(f"Pipeline finalizado com sucesso. Total de skills Python integradas ao Hub: {python_skills_count}")

    def _save_index(self):
        """Salva catalogo JSON no Hub."""
        try:
            self.index_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.index_file, "w", encoding="utf-8") as f:
                json.dump({
                    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "total_python_skills": len(self.extracted_skills),
                    "skills": self.extracted_skills
                }, f, indent=2)
            logger.info(f"Catalogo consolidado salvo em: {self.index_file}")
        except Exception as e:
            logger.error(f"Erro ao salvar index JSON: {e}")


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE_DIR
    target = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_TARGET_HUB
    index_file = INDEX_OUTPUT_PATH

    pipeline = SkillExtractionPipeline(
        source_dir=source,
        target_dir=target,
        index_file=index_file,
        max_iterations=500  # Limite de protecao
    )
    pipeline.run()


if __name__ == "__main__":
    main()
