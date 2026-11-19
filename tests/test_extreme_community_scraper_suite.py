"""
test_extreme_community_scraper_suite.py
================================================================================
Suíte de Testes do Motor de Raspagem Científica Extrema de Comunidades Python.
================================================================================
"""

import sys
from pathlib import Path

import duckdb
import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from extreme_community_scraper_engine import (
    CANONICAL_COMMUNITIES,
    CommunityDomain,
    CommunityScrapingReceipt,
    CommunitySourceSpec,
    ExtremeCommunityScraperEngine,
    ScrapedPythonKnowledge,
    SynthesizedHubSkill,
    TELEMETRY_DB,
)


def test_ast_code_snippet_validation():
    """Testa a validação e expurgo de código Python com erro de sintaxe."""
    raw_snippets = [
        "def valid_add(a: int, b: int) -> int:\n    return a + b",
        "def broken_syntax(\n    return 42",  # Inválido
        "import math\nprint(math.sqrt(16.0))",
        "too short",  # Curto demais
    ]

    valid = ExtremeCommunityScraperEngine.validate_code_snippets(raw_snippets)
    assert len(valid) == 2
    assert "def valid_add" in valid[0]
    assert "import math" in valid[1]


@pytest.mark.asyncio
async def test_fetch_source_knowledge():
    """Testa a extração de conhecimento com fallback resiliente para fonte canônica."""
    scraper = ExtremeCommunityScraperEngine()
    source = CANONICAL_COMMUNITIES[0]  # PEP 703

    knowledge = await scraper.fetch_source_knowledge(source)
    assert isinstance(knowledge, ScrapedPythonKnowledge)
    assert knowledge.source_id == "pep-703-nogil"
    assert knowledge.ast_valid_snippets_count >= 1
    assert len(knowledge.sha256_hash) == 64
    assert knowledge.extraction_latency_ms > 0.0


def test_synthesize_hub_skill(tmp_path: Path):
    """Testa a síntese automática de documento SKILL.md a partir do conhecimento extraído."""
    scraper = ExtremeCommunityScraperEngine()
    knowledge = ScrapedPythonKnowledge(
        source_id="unit-test-skill",
        url="https://python.org/test",
        title="Unit Test Python Skill",
        domain=CommunityDomain.CORE_PYTHON_PEPS.value,
        clean_markdown_body="Documentação detalhada da skill.",
        extracted_python_snippets=["def test_func() -> str:\n    return 'pass'"],
        ast_valid_snippets_count=1,
        estimated_tokens=500,
        sha256_hash="a" * 64,
        extraction_latency_ms=12.5,
    )

    skill = scraper.synthesize_skill(knowledge)
    assert isinstance(skill, SynthesizedHubSkill)
    assert Path(skill.skill_file_path).exists()
    content = Path(skill.skill_file_path).read_text(encoding="utf-8")
    assert "---" in content
    assert "name: scraped-unit-test-skill" in content
    assert "def test_func" in content


@pytest.mark.asyncio
async def test_full_community_marathon():
    """Testa a maratona completa de raspagem e catálogo em DuckDB."""
    scraper = ExtremeCommunityScraperEngine()
    receipt = await scraper.run_full_community_marathon()

    assert isinstance(receipt, CommunityScrapingReceipt)
    assert receipt.total_sources_scraped >= 4
    assert receipt.total_knowledge_articles >= 4
    assert receipt.total_ast_valid_snippets >= 4
    assert receipt.total_skills_synthesized >= 4
    assert receipt.status == "CONCLUIDO_COM_SUCESSO_L9"

    # Verifica DuckDB
    with duckdb.connect(str(TELEMETRY_DB)) as con:
        articles_count = con.execute("SELECT count(*) FROM scraped_community_knowledge;").fetchone()[0]
        skills_count = con.execute("SELECT count(*) FROM synthesized_hub_skills;").fetchone()[0]
        assert articles_count > 0
        assert skills_count > 0

