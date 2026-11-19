"""
test_coronel_prompt_masterclass_suite.py
================================================================================
Suíte de Testes da Master Class do Coronel Cientista:
Arquitetura de Prompts Spec-Driven, Radix KV-Cache e Portão Anti-Alucinação L9.
================================================================================
"""

import sys
from pathlib import Path

import duckdb
import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from coronel_prompt_science_masterclass import (
    CoronelPromptScienceMasterclass,
    EvidenceFirstAntiHallucinationGate,
    PromptCacheMetrics,
    RadixKVCacheOptimizer,
    ScientificSolutionContract,
    TELEMETRY_DB,
)


def test_radix_kv_cache_compilation():
    """Testa a compilação determinística do prompt e cálculo de KV-cache."""
    optimizer = RadixKVCacheOptimizer(target_schema=ScientificSolutionContract)
    optimizer.register_few_shot_exemplar(
        task="Teste de Órbita",
        reasoning="Dedução direta",
        solution_json='{"status": "ok"}',
    )

    prompt, metrics = optimizer.compile_sovereign_prompt(
        task="Calcular anomalia de exoplaneta",
        scientific_evidence=["Evidência NASA 1"],
        operational_constraints=["Usar Python 3.12"],
    )

    assert isinstance(metrics, PromptCacheMetrics)
    assert metrics.static_prefix_tokens > 100
    assert metrics.dynamic_tail_tokens > 0
    assert metrics.total_prompt_tokens > metrics.static_prefix_tokens
    assert metrics.kv_cache_reuse_pct > 20.0
    assert metrics.projected_ttft_speedup_x >= 1.0
    assert "[TIER 0" not in prompt  # Nome canônico da constituição
    assert "[CONSTITUIÇÃO DO CIENTISTA SOBERANO" in prompt
    assert "[TIER 5: EXECUTION TARGET]" in prompt


def test_anti_hallucination_gate_valid_code():
    """Testa a aprovação formal de código com evidências de asserção."""
    valid_code = """
def compute_orbital_velocity(gravitational_param: float, radius_m: float) -> float:
    if radius_m <= 0:
        raise ValueError("Raio orbital deve ser positivo")
    return (gravitational_param / radius_m) ** 0.5
""".strip()

    assertions = [
        "v = compute_orbital_velocity(3.986e14, 6.371e6)",
        "assert round(v, 2) == 7909.79",
    ]

    verdict = EvidenceFirstAntiHallucinationGate.audit_python_code(
        code=valid_code,
        task_name="Velocidade Orbital Circular",
        test_assertions=assertions,
    )

    assert verdict.verdict_status == "HOMOLOGADO_SOBERANO_L9"
    assert verdict.ast_valid is True
    assert verdict.placeholders_expunged is True
    assert verdict.dangerous_builtins_absent is True
    assert verdict.assertions_passed is True
    assert len(verdict.sha256_fingerprint) == 64


def test_anti_hallucination_gate_veto_placeholders():
    """Testa o veto sumário do Coronel ao detectar placeholders (# TODO)."""
    flawed_code = """
def compute_flux() -> float:
    # TODO: implementar cálculo
    pass
""".strip()

    verdict = EvidenceFirstAntiHallucinationGate.audit_python_code(
        code=flawed_code,
        task_name="Cálculo com Placeholder",
    )

    assert verdict.verdict_status == "VETADO_PELO_CORONEL"
    assert verdict.placeholders_expunged is False
    assert "Placeholder detectado" in verdict.coronel_ratification


def test_anti_hallucination_gate_veto_syntax_error():
    """Testa o veto do Coronel diante de sintaxe Python inválida."""
    syntax_error_code = """
def invalid_syntax(
    return 42
""".strip()

    verdict = EvidenceFirstAntiHallucinationGate.audit_python_code(
        code=syntax_error_code,
        task_name="Código com Erro de Sintaxe",
    )

    assert verdict.verdict_status == "VETADO_PELO_CORONEL"
    assert verdict.ast_valid is False
    assert "AST SyntaxError" in verdict.coronel_ratification


def test_masterclass_runner_end_to_end():
    """Testa a execução ponta a ponta da Master Class e persistência em DuckDB."""
    masterclass = CoronelPromptScienceMasterclass()
    result = masterclass.execute_live_masterclass()

    assert "metrics" in result
    assert "verdict" in result
    assert result["verdict"]["verdict_status"] == "HOMOLOGADO_SOBERANO_L9"

    # Verifica telemetria DuckDB
    with duckdb.connect(str(TELEMETRY_DB)) as con:
        count = con.execute("SELECT count(*) FROM coronel_prompt_verdicts;").fetchone()[0]
        assert count > 0

