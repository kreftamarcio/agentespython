"""
test_hard_titan_skills_suite.py
================================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — HARD TITAN SKILLS HARVESTER (40 SKILLS / 8 CLUSTERS)
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class Hard 2026.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.hard_titan_skills_harvester_engine import (
    HardTitanHarvesterEngine,
    compute_mccabe_complexity,
    SSD_HARD_DIR,
    HD_HARD_DIR,
    HardSkillDefinition,
)


def test_hard_catalog_completeness_and_clusters():
    """Verifica se o catálogo canônico possui exatamente 40 skills distribuídas em 8 clusters tecnológicos."""
    engine = HardTitanHarvesterEngine()
    catalog = engine.get_40_titan_skills()
    assert len(catalog) == 40, f"Esperado 40 skills, obtido {len(catalog)}"

    clusters = {item.cluster for item in catalog}
    assert len(clusters) == 8, f"Esperado 8 clusters, obtido {len(clusters)}"

    expected_clusters = {
        "Cluster A: Quantização Extrema & Aceleração de Hardware",
        "Cluster B: Inferência Distribuída & Paralelismo de Modelos",
        "Cluster C: Fine-Tuning Eficiente & Otimização de Parâmetros",
        "Cluster D: Mecanismos de Raciocínio & Test-Time Compute",
        "Cluster E: Engenharia de Contexto Massivo & Long-Context",
        "Cluster F: RAG & Engenharia de Grafos de Conhecimento",
        "Cluster G: Segurança, Defesa de Agentes & Sanitização L9",
        "Cluster H: Engenharia de Dados & Concorrência de Baixo Nível",
    }
    assert clusters == expected_clusters

    # Cada cluster deve conter exatamente 5 skills
    cluster_counts = {}
    for item in catalog:
        cluster_counts[item.cluster] = cluster_counts.get(item.cluster, 0) + 1
    for cl, count in cluster_counts.items():
        assert count == 5, f"Cluster '{cl}' deve ter 5 skills, mas tem {count}"


def test_hard_ast_parsing_and_mccabe_complexity():
    """Valida a conformidade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = HardTitanHarvesterEngine()
    catalog = engine.get_40_titan_skills()

    for skill in catalog:
        # Parse AST formal
        tree = ast.parse(skill.code_implementation)
        assert isinstance(tree, ast.Module), f"Falha no parse AST da skill: {skill.slug}"

        # Análise Ciclomática de McCabe
        score, verdict = compute_mccabe_complexity(skill.code_implementation)
        assert score > 0
        assert score <= 15, f"Complexidade ciclomática violou teto L9 (M={score}) na skill: {skill.slug}"
        assert verdict == "APPROVED_L9"


def test_isolated_harvest_and_attestation():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_hard"
        tmp_hd = tmp_path / "hd_hard"
        tmp_db = tmp_path / "telemetry_hard.duckdb"

        engine = HardTitanHarvesterEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_sync_all()

        assert len(receipts) == 40
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15

        summary = engine.get_telemetry_summary()
        assert summary["total_hard_skills"] == 40
        assert summary["ast_compliance_rate_pct"] == 100.0
        assert summary["clusters_count"] == 8
        assert summary["l9_approval_rate_pct"] == 100.0

        # Verifica banco DuckDB
        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM hard_titan_skills_catalog").fetchone()[0]
        con.close()
        assert count == 40


def test_disk_persistence_hot_and_cold_tier():
    """Garante a persistência no SSD Hot Tier e no HD Cold Tier dos arquivos gerados."""
    assert SSD_HARD_DIR.exists()
    assert (SSD_HARD_DIR / "triton-softmax-online-streaming" / "SKILL.md").exists()
    assert (SSD_HARD_DIR / "deepseek-v3-mla-compression" / "deepseek_v3_mla_compression_impl.py").exists()
    assert (SSD_HARD_DIR / "mcts-tree-search-llm" / "mcts_tree_search_llm_impl.py").exists()
    assert (SSD_HARD_DIR / "cryptographic-tamper-evident-merkle-log" / "cryptographic_tamper_evident_merkle_log_impl.py").exists()

    if HD_HARD_DIR.exists():
        assert (HD_HARD_DIR / "triton-softmax-online-streaming" / "SKILL.md").exists()
        assert (HD_HARD_DIR / "deepseek-v3-mla-compression" / "deepseek_v3_mla_compression_impl.py").exists()
        assert (HD_HARD_DIR / "mcts-tree-search-llm" / "mcts_tree_search_llm_impl.py").exists()
        assert (HD_HARD_DIR / "cryptographic-tamper-evident-merkle-log" / "cryptographic_tamper_evident_merkle_log_impl.py").exists()
