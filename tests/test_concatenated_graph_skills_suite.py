"""
test_concatenated_graph_skills_suite.py
=======================================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — CONCATENATED GRAPH SKILLS (10 LABORATÓRIOS CIENTÍFICOS)
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class Concatenada 2026.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.concatenated_graph_skills_extractor_engine import (
    ConcatenatedGraphSkillsExtractorEngine,
    compute_mccabe_complexity,
    SSD_CONCAT_DIR,
    HD_CONCAT_DIR,
    verify_numfocus_krylov_solver,
    verify_deepmind_pallas_kernel,
    verify_cern_awkward_tensors,
    verify_stanford_flash_tiling,
    verify_mit_polyhedral_loops,
    verify_lbnl_zarr_blosc,
    verify_argonne_petsc_mesh,
    verify_openai_triton_fusion,
    verify_biopython_wavefront_aligner,
    verify_multi_agent_graph_loop,
)


def test_concatenated_catalog_completeness_and_labs():
    """Verifica se o catálogo canônico possui exatamente 10 skills de 10 laboratórios/comunidades."""
    engine = ConcatenatedGraphSkillsExtractorEngine()
    catalog = engine.get_10_concatenated_skills()
    assert len(catalog) == 10, f"Esperado 10 skills, obtido {len(catalog)}"

    labs = {item.laboratory_or_community for item in catalog}
    assert len(labs) == 10, f"Esperado 10 laboratórios distintos, obtido {len(labs)}"


def test_concatenated_ast_parsing_and_mccabe():
    """Valida a integridade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = ConcatenatedGraphSkillsExtractorEngine()
    catalog = engine.get_10_concatenated_skills()

    for skill in catalog:
        # Parse AST formal
        tree = ast.parse(skill.code_implementation)
        assert isinstance(tree, ast.Module), f"Falha no parse AST da skill: {skill.slug}"

        # Análise Ciclomática de McCabe
        score, verdict = compute_mccabe_complexity(skill.code_implementation)
        assert score > 0
        assert score <= 15, f"Complexidade ciclomática violou teto L9 (M={score}) na skill: {skill.slug}"
        assert verdict == "APPROVED_L9"


def test_scientific_algorithms_unit_runs():
    """Executa a prova e validação algorítmica de cada um dos 10 algoritmos de laboratórios."""
    assert verify_numfocus_krylov_solver()["converged"] is True
    assert verify_deepmind_pallas_kernel()["tiled_correctly"] is True
    assert verify_cern_awkward_tensors()["ragged_ok"] is True
    assert verify_stanford_flash_tiling()["sram_bounded"] is True
    assert verify_mit_polyhedral_loops()["polyhedral_sound"] is True
    assert verify_lbnl_zarr_blosc()["verified"] is True
    assert verify_argonne_petsc_mesh()["mesh_valid"] is True
    assert verify_openai_triton_fusion()["fused"] is True
    assert verify_biopython_wavefront_aligner()["aligned"] is True
    assert verify_multi_agent_graph_loop()["consensus_sound"] is True


def test_isolated_concatenated_harvest():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_concat"
        tmp_hd = tmp_path / "hd_concat"
        tmp_db = tmp_path / "telemetry_concat.duckdb"

        engine = ConcatenatedGraphSkillsExtractorEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 10
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15

        summary = engine.get_telemetry_summary()
        assert summary["total_concatenated_skills"] == 10
        assert summary["ast_compliance_rate_pct"] == 100.0
        assert summary["labs_count"] == 10
        assert summary["l9_approval_rate_pct"] == 100.0

        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM concatenated_graph_skills_catalog").fetchone()[0]
        con.close()
        assert count == 10


def test_dual_drive_concatenated_persistence():
    """Garante a persistência no SSD Hot Tier e no HD Cold Tier dos arquivos gerados."""
    assert SSD_CONCAT_DIR.exists()
    assert (SSD_CONCAT_DIR / "numfocus-scipy-krylov-solvers" / "SKILL.md").exists()
    assert (SSD_CONCAT_DIR / "deepmind-jax-pallas-gpu-kernel" / "deepmind_jax_pallas_gpu_kernel_impl.py").exists()
    assert (SSD_CONCAT_DIR / "stanford-flash-attention-tiling-kernel" / "SKILL.md").exists()
    assert (SSD_CONCAT_DIR / "multi-agent-directed-graph-consensus" / "multi_agent_directed_graph_consensus_impl.py").exists()

    if HD_CONCAT_DIR.exists():
        assert (HD_CONCAT_DIR / "numfocus-scipy-krylov-solvers" / "SKILL.md").exists()
        assert (HD_CONCAT_DIR / "deepmind-jax-pallas-gpu-kernel" / "deepmind_jax_pallas_gpu_kernel_impl.py").exists()
        assert (HD_CONCAT_DIR / "stanford-flash-attention-tiling-kernel" / "SKILL.md").exists()
        assert (HD_CONCAT_DIR / "multi-agent-directed-graph-consensus" / "multi_agent_directed_graph_consensus_impl.py").exists()

