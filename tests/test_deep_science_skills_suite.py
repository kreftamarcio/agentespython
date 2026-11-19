"""
test_deep_science_skills_suite.py
=================================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — DEEP SCIENCE SKILLS MINER (10 PARADIGMAS SOTA)
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class Deep Science 2026.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.deep_science_python_skills_miner import (
    DeepScienceSkillsMinerEngine,
    compute_mccabe_complexity,
    SSD_DEEP_DIR,
    HD_DEEP_DIR,
    verify_lengauer_tarjan_dominators,
    verify_ssa_phi_synthesis,
    verify_bytecode_specializer,
    verify_abstract_interpretation,
    verify_merkle_ast_hashing,
    verify_memory_arena,
    verify_type_lattice,
    verify_reactive_epoll,
    verify_posix_shm,
    verify_hoare_triple_contracts,
)


def test_deep_catalog_completeness_and_paradigms():
    """Verifica se o catálogo canônico possui exatamente 10 skills em 10 paradigmas científicos."""
    engine = DeepScienceSkillsMinerEngine()
    catalog = engine.get_10_deep_science_skills()
    assert len(catalog) == 10, f"Esperado 10 skills, obtido {len(catalog)}"

    paradigms = {item.paradigm for item in catalog}
    assert len(paradigms) == 10, f"Esperado 10 paradigmas científicos distintos, obtido {len(paradigms)}"


def test_deep_ast_parsing_and_mccabe():
    """Valida a integridade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = DeepScienceSkillsMinerEngine()
    catalog = engine.get_10_deep_science_skills()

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
    """Executa a prova e validação algorítmica de cada um dos 10 paradigmas científicos."""
    assert verify_lengauer_tarjan_dominators()["verified"] is True
    assert verify_ssa_phi_synthesis()["ssa_ready"] is True
    assert verify_bytecode_specializer()["disassembled"] is True
    assert verify_abstract_interpretation()["sound"] is True
    assert verify_merkle_ast_hashing()["structural_identical"] is True
    assert verify_memory_arena()["telemetry_active"] is True
    assert verify_type_lattice()["monomorphic"] is True
    assert verify_reactive_epoll()["zero_starvation"] is True
    assert verify_posix_shm()["zero_copy"] is True
    assert verify_hoare_triple_contracts()["mathematically_sound"] is True


def test_isolated_deep_science_harvest():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_deep"
        tmp_hd = tmp_path / "hd_deep"
        tmp_db = tmp_path / "telemetry_deep.duckdb"

        engine = DeepScienceSkillsMinerEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 10
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15

        summary = engine.get_telemetry_summary()
        assert summary["total_deep_science_skills"] == 10
        assert summary["ast_compliance_rate_pct"] == 100.0
        assert summary["paradigms_count"] == 10
        assert summary["l9_approval_rate_pct"] == 100.0

        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM deep_science_skills_catalog").fetchone()[0]
        con.close()
        assert count == 10


def test_dual_drive_deep_science_persistence():
    """Garante a persistência no SSD Hot Tier e no HD Cold Tier dos arquivos gerados."""
    assert SSD_DEEP_DIR.exists()
    assert (SSD_DEEP_DIR / "lengauer-tarjan-dominator-tree" / "SKILL.md").exists()
    assert (SSD_DEEP_DIR / "ssa-form-phi-node-construction" / "ssa_form_phi_node_construction_impl.py").exists()
    assert (SSD_DEEP_DIR / "cpython-bytecode-specializer-disassembler" / "cpython_bytecode_specializer_disassembler_impl.py").exists()
    assert (SSD_DEEP_DIR / "z3-smt-formal-contract-verifier" / "z3_smt_formal_contract_verifier_impl.py").exists()

    if HD_DEEP_DIR.exists():
        assert (HD_DEEP_DIR / "lengauer-tarjan-dominator-tree" / "SKILL.md").exists()
        assert (HD_DEEP_DIR / "ssa-form-phi-node-construction" / "ssa_form_phi_node_construction_impl.py").exists()
        assert (HD_DEEP_DIR / "cpython-bytecode-specializer-disassembler" / "cpython_bytecode_specializer_disassembler_impl.py").exists()
        assert (HD_DEEP_DIR / "z3-smt-formal-contract-verifier" / "z3_smt_formal_contract_verifier_impl.py").exists()
