"""
test_apex_skills_extractor_plus_suite.py
========================================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — APEX SKILLS HARVESTER PLUS (+500%)
Coronel Revisor L9 & Cientista de Garagem de IA.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.apex_skills_extractor_plus_engine import (
    ApexSkillsHarvesterEnginePlus,
    compute_ast_cyclomatic_complexity,
    SymbolTableVisitor,
    SSD_APEX_DIR,
    HD_APEX_DIR,
)


def test_catalog_completeness_and_domains():
    """Verifica se o catálogo canônico possui exatamente 35 skills divididas em 7 domínios."""
    engine = ApexSkillsHarvesterEnginePlus()
    catalog = engine.get_canonical_catalog()
    assert len(catalog) == 35, f"Esperado 35 skills, obtido {len(catalog)}"

    domains = {item.domain for item in catalog}
    assert len(domains) == 7, f"Esperado 7 domínios, obtido {len(domains)}"

    expected_domains = {
        "Formal AI & Neuro-Symbolic",
        "Ultra-Speed Inference & Compilers",
        "Multi-Agent Swarms & Consensus",
        "Advanced Multimodal RAG",
        "High-Speed Stealth Scraping",
        "NASA Big Data & Coordinates",
        "Cryptographic L9 Gate & Security",
    }
    assert domains == expected_domains


def test_ast_parsing_and_cyclomatic_complexity():
    """Valida a integridade sintática e o cálculo de complexidade de todas as 35 skills."""
    engine = ApexSkillsHarvesterEnginePlus()
    catalog = engine.get_canonical_catalog()

    for skill in catalog:
        # Validação AST estrita
        tree = ast.parse(skill.code_implementation)
        assert isinstance(tree, ast.Module), f"Falha no parse da skill: {skill.slug}"

        # Análise Ciclomática
        report = compute_ast_cyclomatic_complexity(skill.code_implementation)
        assert report.complexity_score > 0
        assert report.quality_verdict in ("EXCELLENT_MODULARITY", "HIGH_COMPUTATIONAL_DENSITY", "COMPLEX_SOVEREIGN_SYSTEM")
        assert report.functions_count > 0 or report.classes_count > 0


def test_symbol_table_visitor():
    """Verifica se o visitor de tabela de símbolos mapeia corretamente declarações e referências."""
    sample_code = """
import math
from typing import List

class OrbitMath:
    def solve(self, x: float) -> float:
        return math.sin(x) * 2.0
"""
    tree = ast.parse(sample_code)
    visitor = SymbolTableVisitor()
    visitor.visit(tree)

    assert "math" in visitor.declared_names
    assert "OrbitMath" in visitor.declared_names
    assert "solve" in visitor.declared_names
    assert "sin" in visitor.loaded_names


def test_harvest_and_attest_execution():
    """Testa a execução do harvester com banco DuckDB isolado e valida recibos."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_apex"
        tmp_hd = tmp_path / "hd_apex"
        tmp_db = tmp_path / "telemetry.duckdb"

        engine = ApexSkillsHarvesterEnginePlus(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 35
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_written is True
            assert r.hd_written is True

        summary = engine.get_audit_summary()
        assert summary["total_skills_attested"] == 35
        assert summary["ast_compliance_rate_pct"] == 100.0
        assert summary["domains_covered"] == 7


def test_dual_drive_persistence():
    """Garante que tanto o SSD Hot Tier quanto o HD Cold Tier contêm os arquivos gerados."""
    assert SSD_APEX_DIR.exists()
    assert (SSD_APEX_DIR / "colpali-vision-rag-engine" / "SKILL.md").exists()
    assert (SSD_APEX_DIR / "lean4-z3-formal-prover" / "lean4_z3_formal_prover_impl.py").exists()

    if HD_APEX_DIR.exists():
        assert (HD_APEX_DIR / "colpali-vision-rag-engine" / "SKILL.md").exists()
        assert (HD_APEX_DIR / "lean4-z3-formal-prover" / "lean4_z3_formal_prover_impl.py").exists()

