"""
test_hypergraph_os_10h_suite.py
===============================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — PLANETARY HYPERGRAPH REASONING 10H
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class 10H 2026.
"""

import ast
from pathlib import Path
import tempfile
import pytest
import duckdb

from src.planetary_hypergraph_reasoning_10h_engine import (
    PlanetaryHypergraphReasoning10HEngine,
    compute_mccabe_complexity,
    SSD_HYPER_DIR,
    HD_HYPER_DIR,
    verify_hypergraph_clique_expansion,
    verify_category_theory_monad,
    verify_probabilistic_soft_logic,
    verify_persistent_homology,
    verify_sparse_distributed_representations,
    verify_kolmogorov_arnold_splines,
    verify_neural_ode_rk4,
    verify_causal_do_calculus,
    verify_quantum_mps_entropy,
    verify_merkle_patricia_trie,
    verify_actor_critic_td_lambda,
    verify_ast_symbol_table,
    verify_asynchronous_raft_log,
    verify_zk_polynomial_commitment,
)


def test_hypergraph_catalog_completeness():
    """Verifica se o catálogo canônico possui exatamente 14 skills em 14 camadas arquiteturais."""
    engine = PlanetaryHypergraphReasoning10HEngine()
    catalog = engine.get_14_hypergraph_skills()
    assert len(catalog) == 14, f"Esperado 14 skills, obtido {len(catalog)}"

    layers = {item.architecture_layer for item in catalog}
    assert len(layers) == 14, f"Esperado 14 camadas arquiteturais distintas, obtido {len(layers)}"


def test_hypergraph_ast_and_mccabe():
    """Valida a integridade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = PlanetaryHypergraphReasoning10HEngine()
    catalog = engine.get_14_hypergraph_skills()

    for skill in catalog:
        # Parse AST formal
        tree = ast.parse(skill.code_implementation)
        assert isinstance(tree, ast.Module), f"Falha no parse AST da skill: {skill.slug}"

        # Análise Ciclomática de McCabe
        score, verdict = compute_mccabe_complexity(skill.code_implementation)
        assert score > 0
        assert score <= 15, f"Complexidade ciclomática violou teto L9 (M={score}) na skill: {skill.slug}"
        assert verdict == "APPROVED_L9"


def test_hypergraph_algorithms_unit_runs():
    """Executa a prova e validação algorítmica de cada um dos 14 pilares neuro-simbólicos."""
    assert verify_hypergraph_clique_expansion()["clique_sound"] is True
    assert verify_category_theory_monad()["monad_sound"] is True
    assert verify_probabilistic_soft_logic()["psl_sound"] is True
    assert verify_persistent_homology()["tda_sound"] is True
    assert verify_sparse_distributed_representations()["sdr_sound"] is True
    assert verify_kolmogorov_arnold_splines()["kan_sound"] is True
    assert verify_neural_ode_rk4()["rk4_sound"] is True
    assert verify_causal_do_calculus()["causal_sound"] is True
    assert verify_quantum_mps_entropy()["entropy_sound"] is True
    assert verify_merkle_patricia_trie()["mpt_sound"] is True
    assert verify_actor_critic_td_lambda()["td_sound"] is True
    assert verify_ast_symbol_table()["symbol_sound"] is True
    assert verify_asynchronous_raft_log()["raft_sound"] is True
    assert verify_zk_polynomial_commitment()["zk_sound"] is True


def test_isolated_hypergraph_harvest():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_hyper"
        tmp_hd = tmp_path / "hd_hyper"
        tmp_db = tmp_path / "telemetry_hyper.duckdb"

        engine = PlanetaryHypergraphReasoning10HEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 14
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15
            assert r.quality_verdict == "APPROVED_L9"

        # Conectar e testar catálogo DuckDB
        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM hypergraph_os_10h_catalog").fetchone()[0]
        avg_score = con.execute("SELECT avg(cyclomatic_score) FROM hypergraph_os_10h_catalog").fetchone()[0]
        con.close()

        assert count == 14
        assert avg_score <= 15.0


def test_hypergraph_duckdb_schema():
    """Verifica se o esquema do catálogo DuckDB contém os campos de auditoria L9."""
    engine = PlanetaryHypergraphReasoning10HEngine()
    con = duckdb.connect(str(engine.db_path), read_only=True)
    cols = [col[0] for col in con.execute("DESCRIBE hypergraph_os_10h_catalog").fetchall()]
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
