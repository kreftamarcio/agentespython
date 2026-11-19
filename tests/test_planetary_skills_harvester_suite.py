"""
test_planetary_skills_harvester_suite.py
================================================================================
Suíte de Testes do Harvester Planetário de Skills de Python com IA (7 Clusters).
================================================================================
"""

import ast
import sys
from pathlib import Path

import duckdb
import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from planetary_skills_harvester_engine import (
    PLANETARY_SKILLS_CATALOG,
    PlanetaryHarvesterCycleReceipt,
    PlanetarySkillsHarvesterEngine,
    SkillCluster,
    TELEMETRY_DB,
)


def test_all_catalog_snippets_ast_validity():
    """Valida que 100% dos snippets do catálogo planetário compilam sob ast.parse()."""
    assert len(PLANETARY_SKILLS_CATALOG) >= 20
    for skill in PLANETARY_SKILLS_CATALOG:
        try:
            tree = ast.parse(skill.production_code_snippet)
            assert isinstance(tree, ast.Module)
        except SyntaxError as e:
            pytest.fail(f"Erro sintático na skill '{skill.skill_id}': {e}")


def test_cluster_representation():
    """Valida que todos os 7 clusters de tecnologia de IA e Python estão representados."""
    clusters_found = {skill.cluster for skill in PLANETARY_SKILLS_CATALOG}
    expected_clusters = {
        SkillCluster.CPYTHON_INTERNALS,
        SkillCluster.LLM_INFERENCE_ENGINE,
        SkillCluster.AGENTIC_SWARMS,
        SkillCluster.SCIENTIFIC_BIG_DATA,
        SkillCluster.DEEP_LEARNING_COMPILERS,
        SkillCluster.WEB_SCRAPING_INGESTION,
        SkillCluster.ANTI_HALLUCINATION_GATE,
    }
    assert expected_clusters.issubset(clusters_found)


def test_synthesize_canonical_skill_file(tmp_path: Path):
    """Testa a geração de arquivos canônicos SKILL.md com frontmatter válido."""
    harvester = PlanetarySkillsHarvesterEngine()
    sample_skill = PLANETARY_SKILLS_CATALOG[0]

    ssd_file, hd_file = harvester.synthesize_canonical_skill_file(sample_skill)
    assert ssd_file.exists()
    assert hd_file.exists()

    content = ssd_file.read_text(encoding="utf-8")
    assert "---" in content
    assert f"name: {sample_skill.skill_id}" in content
    assert "HOMOLOGADO_SOBERANO_L9" in content
    assert "```python" in content


def test_execute_harvesting_cycle():
    """Testa a execução de um ciclo completo e emissão de recibo L9."""
    harvester = PlanetarySkillsHarvesterEngine()
    receipt = harvester.execute_harvesting_cycle(cycle_index=99)

    assert isinstance(receipt, PlanetaryHarvesterCycleReceipt)
    assert receipt.cycle_index == 99
    assert receipt.total_skills_harvested >= 20
    assert receipt.total_ast_valid_snippets == receipt.total_skills_harvested
    assert receipt.status == "HOMOLOGADO_SOBERANO_L9"
    assert receipt.dual_drive_mirrored is True

    # Verifica persistência no DuckDB
    with duckdb.connect(str(TELEMETRY_DB)) as con:
        cycles_count = con.execute("SELECT count(*) FROM planetary_harvester_cycles;").fetchone()[0]
        skills_count = con.execute("SELECT count(*) FROM planetary_skills_registry;").fetchone()[0]
        assert cycles_count > 0
        assert skills_count >= 20

