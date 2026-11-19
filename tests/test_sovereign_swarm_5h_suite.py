"""
test_sovereign_swarm_5h_suite.py
================================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — SOVEREIGN AUTONOMOUS SWARMS 5H
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class Swarm 5H 2026.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.sovereign_autonomous_swarm_5h_engine import (
    SovereignAutonomousSwarm5HEngine,
    compute_mccabe_complexity,
    SSD_SWARM_DIR,
    HD_SWARM_DIR,
    verify_causal_dag_interventions,
    verify_genetic_ast_mutations,
    verify_tri_layer_memory,
    verify_mixture_of_depths_router,
    verify_deliberative_debate_nash,
    verify_self_healing_ast_patch,
    verify_bellman_mdp_optimality,
    verify_vector_gossip_protocol,
    verify_wasserstein_epistemic_drift,
    verify_tiered_sandbox_dispatcher,
)


def test_sovereign_swarm_catalog_completeness():
    """Verifica se o catálogo canônico possui exatamente 10 skills em 10 camadas de agentes."""
    engine = SovereignAutonomousSwarm5HEngine()
    catalog = engine.get_10_swarm_skills()
    assert len(catalog) == 10, f"Esperado 10 skills, obtido {len(catalog)}"

    layers = {item.architecture_layer for item in catalog}
    assert len(layers) == 10, f"Esperado 10 camadas de agentes distintas, obtido {len(layers)}"


def test_sovereign_swarm_ast_and_mccabe():
    """Valida a integridade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = SovereignAutonomousSwarm5HEngine()
    catalog = engine.get_10_swarm_skills()

    for skill in catalog:
        # Parse AST formal
        tree = ast.parse(skill.code_implementation)
        assert isinstance(tree, ast.Module), f"Falha no parse AST da skill: {skill.slug}"

        # Análise Ciclomática de McCabe
        score, verdict = compute_mccabe_complexity(skill.code_implementation)
        assert score > 0
        assert score <= 15, f"Complexidade ciclomática violou teto L9 (M={score}) na skill: {skill.slug}"
        assert verdict == "APPROVED_L9"


def test_sovereign_swarm_algorithms_unit_runs():
    """Executa a prova e validação algorítmica de cada um dos 10 pilares de agentes soberanos."""
    assert verify_causal_dag_interventions()["causal_distinct"] is True
    assert verify_genetic_ast_mutations()["operator_flipped"] is True
    assert verify_tri_layer_memory()["tri_layer_sound"] is True
    assert verify_mixture_of_depths_router()["mod_active"] is True
    assert verify_deliberative_debate_nash()["cooperation_optimal"] is True
    assert verify_self_healing_ast_patch()["guard_present"] is True
    assert verify_bellman_mdp_optimality()["optimal_goal"] is True
    assert verify_vector_gossip_protocol()["converged"] is True
    assert verify_wasserstein_epistemic_drift()["drift_detected"] is True
    assert verify_tiered_sandbox_dispatcher()["sandbox_sound"] is True


def test_isolated_sovereign_swarm_harvest():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_swarm"
        tmp_hd = tmp_path / "hd_swarm"
        tmp_db = tmp_path / "telemetry_swarm.duckdb"

        engine = SovereignAutonomousSwarm5HEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 10
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15
            assert r.quality_verdict == "APPROVED_L9"

        # Conectar e testar catálogo DuckDB
        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM sovereign_swarm_5h_catalog").fetchone()[0]
        avg_score = con.execute("SELECT avg(cyclomatic_score) FROM sovereign_swarm_5h_catalog").fetchone()[0]
        con.close()

        assert count == 10
        assert avg_score <= 15.0


def test_sovereign_swarm_duckdb_schema():
    """Verifica se o esquema do catálogo DuckDB contém os campos de auditoria L9."""
    engine = SovereignAutonomousSwarm5HEngine()
    con = duckdb.connect(str(engine.db_path), read_only=True)
    cols = [col[0] for col in con.execute("DESCRIBE sovereign_swarm_5h_catalog").fetchall()]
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
