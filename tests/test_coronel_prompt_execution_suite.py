"""
test_coronel_prompt_execution_suite.py
=======================================
Testes unitários e de integração para a execução da missão do Prompt PhD pelo Coronel L9.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.executar_missao_prompt_coronel_100k import (
    CoronelPromptMissionExecutor,
    SSD_MINED_DIR,
    HD_MINED_DIR,
)


def test_coronel_modules_compilation():
    executor = CoronelPromptMissionExecutor()
    modules = executor.compile_mined_modules()
    assert len(modules) == 6

    axis_ids = {m.axis_id for m in modules}
    assert axis_ids == {"EIXO_A", "EIXO_B", "EIXO_C", "EIXO_D", "EIXO_E", "EIXO_F"}


def test_coronel_modules_ast_and_mccabe():
    executor = CoronelPromptMissionExecutor()
    modules = executor.compile_mined_modules()

    for mod in modules:
        # Validação AST estrita
        tree = ast.parse(mod.source_code)
        assert isinstance(tree, ast.Module)

        # Complexidade ciclomática
        decision_nodes = (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.With, ast.AsyncWith)
        decisions = sum(1 for n in ast.walk(tree) if isinstance(n, decision_nodes))
        funcs = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        score = decisions + funcs + 1
        assert score <= mod.cyclomatic_threshold, f"{mod.module_name} excedeu limite ({score} > {mod.cyclomatic_threshold})"


def test_coronel_mission_execution():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd"
        tmp_hd = tmp_path / "hd"
        tmp_db = tmp_path / "telemetry.duckdb"

        executor = CoronelPromptMissionExecutor(ssd_target=tmp_ssd, hd_target=tmp_hd, db_path=tmp_db)
        receipts = executor.execute_mission()

        assert len(receipts) == 6
        for r in receipts:
            assert r.ast_valid is True
            assert r.quality_verdict == "APPROVED_L9"
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True

        summary = executor.get_execution_summary()
        assert summary["total_modules_mined"] == 6
        assert summary["ast_compliance_rate_pct"] == 100.0
        assert summary["l9_approval_rate_pct"] == 100.0


def test_coronel_dual_drive_storage():
    assert SSD_MINED_DIR.exists()
    assert (SSD_MINED_DIR / "pep703_mimalloc_freethreaded_core.py").exists()
    assert (SSD_MINED_DIR / "flashattention3_wgmma_sram_tiling_core.py").exists()

    if HD_MINED_DIR.exists():
        assert (HD_MINED_DIR / "pep703_mimalloc_freethreaded_core.py").exists()
        assert (HD_MINED_DIR / "flashattention3_wgmma_sram_tiling_core.py").exists()

