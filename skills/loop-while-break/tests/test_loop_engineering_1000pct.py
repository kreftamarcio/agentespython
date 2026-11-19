#!/usr/bin/env python3
"""
test_loop_engineering_1000pct.py
================================================================================
Suíte de Testes Unitários de Alta Precisão para o Motor de Looping 1000%
Verificação de Cláusulas Quíntuplas de Break, AST Parsing e Telemetria DuckDB.
================================================================================
"""

import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

# Adiciona o diretório scripts ao path
SCRIPTS_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts")
sys.path.insert(0, str(SCRIPTS_DIR))

from masterclass_loop_engineering_1000pct_skills_extractor import (
    ASTCodeAuditor,
    ContinuousSkillLoopEngine,
    ResilientBackoff,
)


class TestLoopEngineering1000(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="test_loop_1000_"))
        self.src_dir = self.tmp_dir / "skills_src"
        self.target_dir = self.tmp_dir / "skills_hub"
        self.index_file = self.tmp_dir / "index.json"
        self.db_file = self.tmp_dir / "telemetry.duckdb"

        self.src_dir.mkdir(parents=True)
        self.target_dir.mkdir(parents=True)

        # 1. Skill com Python válido e classes/funções
        s1 = self.src_dir / "skill_alpha"
        s1.mkdir()
        (s1 / "SKILL.md").write_text("# Alpha\nPython expert\n```python\nclass AlphaAgent:\n    pass\ndef compute():\n    return 42\n```", encoding="utf-8")
        (s1 / "core.py").write_text("class AlphaBrain:\n    pass\n\ndef execute_task():\n    return True\n", encoding="utf-8")

        # 2. Skill pura de markdown com código Python
        s2 = self.src_dir / "skill_beta"
        s2.mkdir()
        (s2 / "SKILL.md").write_text("# Beta\n```python\nasync def fetch_data():\n    return {}\n```", encoding="utf-8")

        # 3. Skill sem Python
        s3 = self.src_dir / "skill_gamma"
        s3.mkdir()
        (s3 / "SKILL.md").write_text("# Gamma\nDocumentation only, no code", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_ast_symbol_auditor(self):
        """Verifica se o auditor AST extrai classes e funções corretamente."""
        code = """
class DataPipeline:
    pass

class MLModel:
    pass

def train_model():
    pass

async def infer_stream():
    pass
"""
        audit = ASTCodeAuditor.audit_source(code)
        self.assertTrue(audit.valid_ast)
        self.assertEqual(audit.classes_count, 2)
        self.assertEqual(audit.functions_count, 1)
        self.assertEqual(audit.async_functions_count, 1)
        self.assertIn("DataPipeline", audit.exported_names)
        self.assertIn("train_model", audit.exported_names)

    def test_ast_syntax_error_rejection(self):
        """Verifica se o auditor AST rejeita código sintaticamente inválido sem explodir."""
        bad_code = "def syntax_broken(: return 999"
        audit = ASTCodeAuditor.audit_source(bad_code)
        self.assertFalse(audit.valid_ast)
        self.assertIsNotNone(audit.syntax_error)

    def test_break_on_queue_exhaustion(self):
        """Testa o Break 1: encerramento quando a fila é consumida."""
        engine = ContinuousSkillLoopEngine(
            source_dirs=[self.src_dir],
            target_dir=self.target_dir,
            index_file=self.index_file,
            telemetry_db=self.db_file,
            max_safety_iterations=100,
            timeout_seconds=30.0,
        )
        res = engine.run()
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["termination_reason"], "QUEUE_EXHAUSTED")
        self.assertEqual(res["processed_count"], 3)
        self.assertEqual(res["extracted_python_count"], 2)
        self.assertTrue(self.index_file.exists())
        self.assertTrue(self.db_file.exists())

    def test_break_on_max_iterations_ceiling(self):
        """Testa o Break 2: circuit breaker acionado quando o teto de iterações é atingido."""
        engine = ContinuousSkillLoopEngine(
            source_dirs=[self.src_dir],
            target_dir=self.target_dir,
            index_file=self.index_file,
            telemetry_db=self.db_file,
            max_safety_iterations=2,  # Forçar break após 2
            timeout_seconds=30.0,
        )
        res = engine.run()
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["termination_reason"], "MAX_ITERATIONS_CEILING_REACHED")
        self.assertEqual(res["processed_count"], 2)
        self.assertEqual(res["remaining_in_queue"], 1)

    def test_break_on_watchdog_timeout(self):
        """Testa o Break 3: watchdog timer encerrando o loop antes de travar."""
        engine = ContinuousSkillLoopEngine(
            source_dirs=[self.src_dir],
            target_dir=self.target_dir,
            index_file=self.index_file,
            telemetry_db=self.db_file,
            max_safety_iterations=1000,
            timeout_seconds=0.000001,  # Timeout quase instantâneo
        )
        res = engine.run()
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["termination_reason"], "WATCHDOG_TIMEOUT_EXCEEDED")

    def test_resilient_backoff_success(self):
        """Testa se o backoff resiliente executa operações com sucesso."""
        calls = []

        def sample_op():
            calls.append(1)
            return "SUCCESS"

        result = ResilientBackoff.execute_with_jitter(sample_op, max_retries=3)
        self.assertEqual(result, "SUCCESS")
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
