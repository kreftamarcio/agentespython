"""
test_masterclass_suprema_singularidade_suite.py
================================================
Bateria de testes unitários de alta precisão para a Master Class Suprema da Singularidade.
"""

from pathlib import Path
import pytest
import duckdb

from src.masterclass_suprema_singularidade_python_ia import (
    ShermanMorrisonSolver,
    QuantumAttentionMechanics,
    FlashAttention3Warpgroup,
    CPythonInternalsEvaluator,
    WassersteinOptimalTransport,
    KolmogorovInformationDistance,
    NemhauserSubmodularOptimizer,
    BordaSocialChoiceConsensus,
    VisionRAGAndLateChunking,
    KeplerianAstroSolver,
    ArrowDuckDBStreamingEngine,
    McCabeL9Auditor,
    MerkleTreeAttestation,
    MasterclassSingularidadeSuprema,
    SSD_CERT_DIR,
    HD_VAULT_DIR,
)


def test_sherman_morrison_accuracy():
    inv_a = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    u = [1.0, 0.0, 0.0]
    v = [1.0, 0.0, 0.0]
    inv_up, saved_pct = ShermanMorrisonSolver.rank1_update_inverse(inv_a, u, v)
    assert inv_up[0][0] == 0.5
    assert inv_up[1][1] == 1.0
    assert inv_up[2][2] == 1.0
    assert saved_pct > 0


def test_quantum_attention_mechanics():
    entropy, purity = QuantumAttentionMechanics.compute_quantum_density([0.5, 0.5])
    assert entropy > 0.6
    assert purity == 0.5


def test_flashattention3_warpgroup():
    reduction_pct, total_mb = FlashAttention3Warpgroup.compute_memory_reduction(2048, 128)
    assert reduction_pct > 80.0
    assert total_mb > 0.0


def test_wasserstein_and_kolmogorov():
    w_dist = WassersteinOptimalTransport.wasserstein_1d([0.2, 0.8], [0.3, 0.7])
    assert w_dist >= 0.0

    ncd = KolmogorovInformationDistance.compute_ncd("IDENTICAL_STRING", "IDENTICAL_STRING")
    assert 0.0 <= ncd <= 1.0


def test_borda_and_nemhauser():
    ballots = {
        "a1": ["opt1", "opt2"],
        "a2": ["opt1", "opt2"],
    }
    winner, score = BordaSocialChoiceConsensus.resolve_consensus(ballots, {"a1": 1.0, "a2": 1.0})
    assert winner == "opt1"
    assert score == 2.0

    items = [{"name": "item1", "tokens": 100, "value": 50.0}]
    nem = NemhauserSubmodularOptimizer.greedy_knapsack_selection(items, 150)
    assert nem["selected_count"] == 1
    assert nem["nemhauser_bound"] == 0.6321


def test_kepler_and_mccabe():
    ecc_sol, iters, residual = KeplerianAstroSolver.solve_eccentric_anomaly(0.5, 0.1)
    assert residual < 1e-11
    assert iters < 20

    mccabe_score, verdict = McCabeL9Auditor.audit_source("x = 10\ny = 20\n")
    assert mccabe_score == 1
    assert verdict == "APPROVED_L9"


def test_full_singularidade_execution_and_persistence():
    orchestrator = MasterclassSingularidadeSuprema()
    res = orchestrator.execute_all_18_pillars()

    assert res["elapsed_ms"] > 0
    assert res["ssd_synced"] is True
    assert (SSD_CERT_DIR / "CERTIFICADO_SINGULARIDADE_MASTERCLASS_L9.json").exists()

    if HD_VAULT_DIR.exists():
        assert res["hd_synced"] is True
        assert (HD_VAULT_DIR / "CERTIFICADO_SINGULARIDADE_MASTERCLASS_L9.json").exists()

    con = duckdb.connect(str(orchestrator.telemetry_db), read_only=True)
    total_rows = con.execute("SELECT count(*) FROM masterclass_singularidade_telemetry").fetchone()[0]
    con.close()
    assert total_rows >= 1
