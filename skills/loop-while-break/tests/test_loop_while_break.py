#!/usr/bin/env python3
"""
Suíte de Testes Determinísticos para a Skill loop-while-break.
Verificação estrita das cláusulas break, prevenção de loop infinito e telemetria.
"""

import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# Adiciona o diretório de scripts ao path de importação
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from extract_python_skills_loop import ContinuousSkillsExtractor, SkillCandidate, IterationResult


class TestLoopWhileBreak(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_loop_while_break_")
        self.source_dir = Path(self.test_dir) / "source"
        self.target_dir = Path(self.test_dir) / "target"
        self.index_file = Path(self.test_dir) / "catalog.json"

        self.source_dir.mkdir()
        self.target_dir.mkdir()

        # Cria 3 skills de teste:
        # Skill 1: Com arquivo python
        s1 = self.source_dir / "py-sample-skill"
        s1.mkdir()
        (s1 / "SKILL.md").write_text("# Py Sample\nPython rules", encoding="utf-8")
        (s1 / "worker.py").write_text("print('hello')", encoding="utf-8")

        # Skill 2: Com bloco de codigo python
        s2 = self.source_dir / "markdown-python-skill"
        s2.mkdir()
        (s2 / "SKILL.md").write_text("# Markdown Py\n```python\ndef test():\n    pass\n```", encoding="utf-8")

        # Skill 3: Sem python
        s3 = self.source_dir / "pure-text-skill"
        s3.mkdir()
        (s3 / "SKILL.md").write_text("# Pure Text\nNo code here", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_break_on_queue_exhaustion(self):
        """Testa se o loop while True encerra com break quando a fila esgota."""
        extractor = ContinuousSkillsExtractor(
            source_dir=self.source_dir,
            target_dir=self.target_dir,
            index_file=self.index_file,
            max_safety_iterations=100,
        )
        res = extractor.run()

        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["termination_reason"], "QUEUE_EXHAUSTED")
        self.assertEqual(res["total_processed"], 3)
        self.assertEqual(res["total_python_extracted"], 2)
        self.assertTrue(self.index_file.exists())

    def test_break_on_max_iterations_ceiling(self):
        """Testa se o teto de segurança (break) impede loops infinitos."""
        # Configura teto máximo menor que a quantidade de itens na fila
        extractor = ContinuousSkillsExtractor(
            source_dir=self.source_dir,
            target_dir=self.target_dir,
            index_file=self.index_file,
            max_safety_iterations=2,  # Teto forçado em 2 iterações
        )
        res = extractor.run()

        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["termination_reason"], "MAX_ITERATIONS_CEILING_REACHED")
        self.assertEqual(res["total_processed"], 2)
        # Garante que a fila não continuou infinitamente
        self.assertEqual(len(extractor.queue), 1)

    def test_telemetry_history_per_iteration(self):
        """Testa se métricas de latência e progresso foram registradas a cada iteração."""
        extractor = ContinuousSkillsExtractor(
            source_dir=self.source_dir,
            target_dir=self.target_dir,
            index_file=self.index_file,
            max_safety_iterations=10,
        )
        extractor.run()

        self.assertEqual(len(extractor.history), 3)
        for entry in extractor.history:
            self.assertIsInstance(entry, IterationResult)
            self.assertGreaterEqual(entry.elapsed_ms, 0.0)
            self.assertIn(entry.status, ["EXTRACTED_PYTHON", "SKIPPED_NON_PYTHON"])


if __name__ == "__main__":
    unittest.main()
