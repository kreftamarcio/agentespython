"""
test_scientific_hub_suite.py
================================================================================
🧪 SUÍTE DE TESTES RIGOROSA DO HUB CIENTÍFICO DE PYTHON COM IA
Validação Determinística L9 com Pytest:
  1. Suíte NASA Open Science e cálculos Astropy
  2. Cofre Global de Masterclasses e Hackathons com DuckDB
  3. Motor de Grafos e Loops Agênticos com Feedback Cíclico
  4. Compilador Spec-Driven de Prompts e Poda CoT
  5. Auditoria AST Estrita em todos os novos módulos
================================================================================
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
SRC_DIR = HUB_ROOT / "src"

from global_masterclasses_vault import (
    GlobalMasterclassesVault,
    TrackCategory,
)
from nasa_open_science_suite import (
    AstropyComputationalCore,
    NasaOpenScienceClient,
)
from prompt_engineering_masterclass_engine import (
    ChainOfThoughtPruner,
    PromptExemplar,
    SpecPromptCompiler,
)
from scientific_graph_loop_engine import (
    CyclicStateGraph,
    GraphNode,
    GraphState,
    create_scientific_refinement_graph,
)


# ==============================================================================
# 1. TESTES DA SUÍTE NASA OPEN SCIENCE
# ==============================================================================
@pytest.mark.asyncio
async def test_nasa_apod_fetch() -> None:
    client = NasaOpenScienceClient()
    apod = await client.fetch_apod(date="2024-05-15")
    assert apod.date == "2024-05-15"
    assert len(apod.title) > 0
    assert len(apod.explanation) > 0
    assert apod.url.startswith("http")


@pytest.mark.asyncio
async def test_nasa_neows_asteroids() -> None:
    client = NasaOpenScienceClient()
    neos = await client.fetch_near_earth_objects(start_date="2024-01-01", end_date="2024-01-02")
    assert len(neos) > 0
    first = neos[0]
    assert first.miss_distance_km > 0
    assert first.relative_velocity_km_h > 0


@pytest.mark.asyncio
async def test_astropy_coordinate_transform() -> None:
    # Vega: RA=279.2347°, Dec=38.7837°
    coord = AstropyComputationalCore.equatorial_to_galactic(ra_deg=279.2347, dec_deg=38.7837)
    assert 60.0 <= coord.galactic_longitude_l <= 75.0
    assert 15.0 <= coord.galactic_latitude_b <= 25.0


def test_transit_depth_calculation() -> None:
    # Planeta do tamanho da Terra em torno de estrela tipo solar
    depth = AstropyComputationalCore.calculate_transit_depth(planet_radius_earth=1.0, star_radius_solar=1.0)
    assert 80.0 <= depth <= 90.0  # ~84 ppm


# ==============================================================================
# 2. TESTES DO COFRE DE MASTERCLASSES E HACKATHONS
# ==============================================================================
def test_masterclasses_vault_persistence() -> None:
    vault = GlobalMasterclassesVault()
    all_courses = vault.list_all_masterclasses()
    assert len(all_courses) >= 10

    karpathy_courses = [c for c in all_courses if "Karpathy" in c.instructor]
    assert len(karpathy_courses) >= 3

    ivy_courses = vault.list_all_masterclasses(category=TrackCategory.HARVARD_STANFORD_MIT)
    assert len(ivy_courses) >= 3

    hacks = vault.list_all_hackathons()
    assert len(hacks) >= 4
    hack_names = [h.name for h in hacks]
    assert any("NASA Space Apps" in name for name in hack_names)
    assert any("Hack-Nation" in name for name in hack_names)


def test_neurodivergent_roadmap_mermaid() -> None:
    vault = GlobalMasterclassesVault()
    mermaid = vault.generate_neurodivergent_roadmap_mermaid()
    assert "graph TD" in mermaid
    assert "TRILHA_1" in mermaid
    assert "Karpathy" in mermaid
    assert "NASA" in mermaid


# ==============================================================================
# 3. TESTES DO MOTOR DE GRAFOS E LOOPS CÍCLICOS
# ==============================================================================
@pytest.mark.asyncio
async def test_cyclic_state_graph_execution() -> None:
    graph = create_scientific_refinement_graph()
    initial_state = GraphState(mission="Test Transit Curve")
    final_state = await graph.execute(initial_state)

    assert final_state.current_iteration >= 2
    assert final_state.ast_valid is True
    assert "def calculate_exoplanet_transit" in final_state.draft_code
    assert final_state.final_output.get("status") == "HOMOLOGATED"


def test_graph_mermaid_export() -> None:
    graph = create_scientific_refinement_graph()
    mermaid = graph.to_mermaid()
    assert "graph TD" in mermaid
    assert "extract_evidence" in mermaid
    assert "publish_hub" in mermaid


# ==============================================================================
# 4. TESTES DO MOTOR DE ENGENHARIA DE PROMPT
# ==============================================================================
def test_spec_prompt_compiler() -> None:
    compiler = SpecPromptCompiler()
    compiler.add_exemplar(
        PromptExemplar(
            input_query="Query Teste",
            thought_process="Raciocínio Dedutivo",
            output_solution='{"status": "ok"}',
        )
    )

    res = compiler.compile(
        task_objective="Analisar espectro estelar",
        factual_evidence=["Dados James Webb confirmam CO2"],
        constraints=["Retornar apenas JSON"],
    )

    assert res.prefix_length_chars > 0
    assert res.estimated_prefix_tokens > 100
    assert res.kv_cache_affinity_score > 20.0
    assert "[SYSTEM SPECIFICATION" in res.full_prompt
    assert "[FACTUAL SCIENTIFIC EVIDENCE GROUNDING]" in res.full_prompt


def test_cot_pruner() -> None:
    raw_reasoning = (
        "Certamente, como um modelo de ia, vamos pensar passo a passo.\n"
        "Premissa 1: Raio do planeta é 1.55 R_Terra.\n"
        "Vamos analisar a questão cuidadosamente.\n"
        "Premissa 2: Estrela anã vermelha.\n"
        "Resumindo o que foi dito, a órbita é estável.\n"
    )
    pruned = ChainOfThoughtPruner.prune_reasoning_trace(raw_reasoning)
    assert "como um modelo de ia" not in pruned
    assert "Premissa 1: Raio do planeta é 1.55 R_Terra." in pruned
    assert "Premissa 2: Estrela anã vermelha." in pruned


# ==============================================================================
# 5. AUDITORIA SINTÁTICA AST L9 (EVIDENCE-FIRST)
# ==============================================================================
def test_all_modules_ast_validity() -> None:
    modules_to_audit = [
        SRC_DIR / "nasa_open_science_suite.py",
        SRC_DIR / "global_masterclasses_vault.py",
        SRC_DIR / "scientific_graph_loop_engine.py",
        SRC_DIR / "prompt_engineering_masterclass_engine.py",
        SRC_DIR / "scientific_hub_orchestrator.py",
    ]

    for mod in modules_to_audit:
        assert mod.exists(), f"Módulo {mod.name} não encontrado!"
        source = mod.read_text(encoding="utf-8")
        parsed = ast.parse(source, filename=mod.name)
        assert parsed is not None, f"Falha no ast.parse de {mod.name}"

