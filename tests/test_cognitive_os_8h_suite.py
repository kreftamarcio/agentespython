"""
test_cognitive_os_8h_suite.py
=============================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — COGNITIVE META-OS 8H
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class 8H 2026.
"""

import ast
from pathlib import Path
import tempfile
import pytest
import duckdb

from src.cognitive_meta_os_8h_engine import (
    CognitiveMetaOS8HEngine,
    compute_mccabe_complexity,
    SSD_COG_DIR,
    HD_COG_DIR,
    verify_actor_mailbox_dispatch,
    verify_bft_quorum_consensus,
    verify_hebbian_associative_memory,
    verify_differentiable_bytecode_vm,
    verify_abductive_logic_engine,
    verify_kohonen_som,
    verify_adaptive_pid_limiter,
    verify_merkle_dag_state_machine,
    verify_symbolic_graph_rewriter,
    verify_stigmergic_pheromone_field,
    verify_ast_type_inference,
    verify_differential_privacy_guard,
)


def test_cognitive_os_catalog_completeness():
    """Verifica se o catálogo canônico possui exatamente 12 skills em 12 camadas distribuídas."""
    engine = CognitiveMetaOS8HEngine()
    catalog = engine.get_12_cognitive_os_skills()
    assert len(catalog) == 12, f"Esperado 12 skills, obtido {len(catalog)}"

    layers = {item.architecture_layer for item in catalog}
    assert len(layers) == 12, f"Esperado 12 camadas distribuídas distintas, obtido {len(layers)}"


def test_cognitive_os_ast_and_mccabe():
    """Valida a integridade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = CognitiveMetaOS8HEngine()
    catalog = engine.get_12_cognitive_os_skills()

    for skill in catalog:
        # Parse AST formal
        tree = ast.parse(skill.code_implementation)
        assert isinstance(tree, ast.Module), f"Falha no parse AST da skill: {skill.slug}"

        # Análise Ciclomática de McCabe
        score, verdict = compute_mccabe_complexity(skill.code_implementation)
        assert score > 0
        assert score <= 15, f"Complexidade ciclomática violou teto L9 (M={score}) na skill: {skill.slug}"
        assert verdict == "APPROVED_L9"


def test_cognitive_os_algorithms_unit_runs():
    """Executa a prova e validação algorítmica de cada um dos 12 pilares do Meta-OS."""
    assert verify_actor_mailbox_dispatch()["order_correct"] is True
    assert verify_bft_quorum_consensus()["byzantine_tolerated"] is True
    assert verify_hebbian_associative_memory()["pattern_recovered"] is True
    assert verify_differentiable_bytecode_vm()["executed"] is True
    assert verify_abductive_logic_engine()["abduction_sound"] is True
    assert verify_kohonen_som()["clustering_consistent"] is True
    assert verify_adaptive_pid_limiter()["converging"] is True
    assert verify_merkle_dag_state_machine()["dag_sound"] is True
    assert verify_symbolic_graph_rewriter()["canonical_reached"] is True
    assert verify_stigmergic_pheromone_field()["stigmergy_optimal"] is True
    assert verify_ast_type_inference()["inferred_correct"] is True
    assert verify_differential_privacy_guard()["distortion_bounded"] is True


def test_isolated_cognitive_os_harvest():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_cog"
        tmp_hd = tmp_path / "hd_cog"
        tmp_db = tmp_path / "telemetry_cog.duckdb"

        engine = CognitiveMetaOS8HEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 12
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15
            assert r.quality_verdict == "APPROVED_L9"

        # Conectar e testar catálogo DuckDB
        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM cognitive_os_8h_catalog").fetchone()[0]
        avg_score = con.execute("SELECT avg(cyclomatic_score) FROM cognitive_os_8h_catalog").fetchone()[0]
        con.close()

        assert count == 12
        assert avg_score <= 15.0


def test_cognitive_os_duckdb_schema():
    """Verifica se o esquema do catálogo DuckDB contém os campos de auditoria L9."""
    engine = CognitiveMetaOS8HEngine()
    con = duckdb.connect(str(engine.db_path), read_only=True)
    cols = [col[0] for col in con.execute("DESCRIBE cognitive_os_8h_catalog").fetchall()]
    con.close()

    expected_cols = [
        "slug",
        "architecture_layer",
        "ast_valid",
        "cyclomatic_score",
        "quality_verdict",
        "sha256_seal",
        "code_bytes",
        "ssd_synced",
        "hd_synced",
        "timestamp_utc",
    ]
    for exp in expected_cols:
        assert exp in cols, f"Coluna ausente no catálogo DuckDB: {exp}"

