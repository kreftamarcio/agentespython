"""
test_quantum_neuromorphic_science_suite.py
==========================================
⚡ BATERIA DE TESTES DE ALTA PRECISÃO — QUANTUM & NEUROMORPHIC DEEP SCIENCE (10 PILARES SOTA)
Coronel Revisor L9 & Cientista de Garagem de IA — Master Class Quantum 2026.
"""

import ast
import tempfile
from pathlib import Path
import pytest
import duckdb

from src.quantum_neuromorphic_deep_science_engine import (
    QuantumNeuromorphicScienceEngine,
    compute_mccabe_complexity,
    SSD_QUANTUM_DIR,
    HD_QUANTUM_DIR,
    verify_mps_tensor_train,
    verify_clifford_multivectors,
    verify_hyperdimensional_computing,
    verify_snn_lif_dynamics,
    verify_quantum_trotterization,
    verify_neural_ode_rk4,
    verify_symplectic_hamiltonian,
    verify_fisher_information_metric,
    verify_persistent_homology_tda,
    verify_zk_snark_r1cs_inference,
)


def test_quantum_catalog_completeness_and_domains():
    """Verifica se o catálogo canônico possui exatamente 10 skills em 10 domínios científicos."""
    engine = QuantumNeuromorphicScienceEngine()
    catalog = engine.get_10_quantum_science_skills()
    assert len(catalog) == 10, f"Esperado 10 skills, obtido {len(catalog)}"

    domains = {item.scientific_domain for item in catalog}
    assert len(domains) == 10, f"Esperado 10 domínios científicos distintos, obtido {len(domains)}"


def test_quantum_ast_parsing_and_mccabe():
    """Valida a integridade sintática AST (100% zero alucinações) e McCabe M <= 15."""
    engine = QuantumNeuromorphicScienceEngine()
    catalog = engine.get_10_quantum_science_skills()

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
    """Executa a prova e validação algorítmica de cada um dos 10 pilares da fronteira teórica."""
    assert verify_mps_tensor_train()["compressed_efficiently"] is True
    assert verify_clifford_multivectors()["rotation_exact"] is True
    assert verify_hyperdimensional_computing()["exact_match"] is True
    assert verify_snn_lif_dynamics()["spike_valid"] is True
    assert verify_quantum_trotterization()["coherent"] is True
    assert verify_neural_ode_rk4()["converged"] is True
    assert verify_symplectic_hamiltonian()["conserved"] is True
    assert verify_fisher_information_metric()["metric_symmetric"] is True
    assert verify_persistent_homology_tda()["tda_valid"] is True
    assert verify_zk_snark_r1cs_inference()["proven_zk"] is True


def test_isolated_quantum_harvest():
    """Testa a execução do motor com banco DuckDB e diretórios isolados."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        tmp_ssd = tmp_path / "ssd_quantum"
        tmp_hd = tmp_path / "hd_quantum"
        tmp_db = tmp_path / "telemetry_quantum.duckdb"

        engine = QuantumNeuromorphicScienceEngine(ssd_root=tmp_ssd, hd_root=tmp_hd, db_path=tmp_db)
        receipts = engine.harvest_and_attest_all()

        assert len(receipts) == 10
        for r in receipts:
            assert r.ast_valid is True
            assert len(r.sha256_seal) == 64
            assert r.ssd_synced is True
            assert r.hd_synced is True
            assert r.cyclomatic_score <= 15

        summary = engine.get_telemetry_summary()
        assert summary["total_quantum_skills"] == 10
        assert summary["ast_compliance_rate_pct"] == 100.0
        assert summary["domains_count"] == 10
        assert summary["l9_approval_rate_pct"] == 100.0

        con = duckdb.connect(str(tmp_db), read_only=True)
        count = con.execute("SELECT count(*) FROM quantum_neuromorphic_skills_catalog").fetchone()[0]
        con.close()
        assert count == 10


def test_dual_drive_quantum_persistence():
    """Garante a persistência no SSD Hot Tier e no HD Cold Tier dos arquivos gerados."""
    assert SSD_QUANTUM_DIR.exists()
    assert (SSD_QUANTUM_DIR / "matrix-product-states-tensor-train" / "SKILL.md").exists()
    assert (SSD_QUANTUM_DIR / "clifford-geometric-algebra-multivectors" / "clifford_geometric_algebra_multivectors_impl.py").exists()
    assert (SSD_QUANTUM_DIR / "hyperdimensional-vector-symbolic-architecture" / "hyperdimensional_vector_symbolic_architecture_impl.py").exists()
    assert (SSD_QUANTUM_DIR / "zk-snark-r1cs-arithmetic-circuit-inference" / "zk_snark_r1cs_arithmetic_circuit_inference_impl.py").exists()

    if HD_QUANTUM_DIR.exists():
        assert (HD_QUANTUM_DIR / "matrix-product-states-tensor-train" / "SKILL.md").exists()
        assert (HD_QUANTUM_DIR / "clifford-geometric-algebra-multivectors" / "clifford_geometric_algebra_multivectors_impl.py").exists()
        assert (HD_QUANTUM_DIR / "hyperdimensional-vector-symbolic-architecture" / "hyperdimensional_vector_symbolic_architecture_impl.py").exists()
        assert (HD_QUANTUM_DIR / "zk-snark-r1cs-arithmetic-circuit-inference" / "zk_snark_r1cs_arithmetic_circuit_inference_impl.py").exists()

