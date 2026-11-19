"""
test_nasa_bigdata_suite.py
================================================================================
🧪 SUÍTE DE TESTES DO COFRE BIG DATA PADRÃO NASA E RASPAGEM LEGAL SOTA
Validação Determinística L9 com Pytest:
  1. Ingestão e compressão Parquet ZSTD no cofre NASA
  2. Consultas analíticas SQL Zero-Copy via DuckDB
  3. Integridade criptográfica SHA-256
  4. Extração C-Speed com Selectolax e Trafilatura
  5. Auditoria de integridade sintática AST
================================================================================
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
SRC_DIR = HUB_ROOT / "src"

from legal_scraping_masterclass_engine import (
    HighSpeedLegalScraper,
    LegalScrapePolicy,
)
from nasa_grade_bigdata_vault import (
    NasaBigDataVaultEngine,
    NasaMissionTarget,
)


def test_nasa_vault_ingestion_and_compression(tmp_path: Path) -> None:
    vault = NasaBigDataVaultEngine(base_dir=tmp_path / "test_vault")

    # Amostra de 500 registros científicos
    records = [
        {
            "target": "TRAPPIST-1e",
            "orbital_velocity_km_s": 23.4 + (i * 0.01),
            "atmospheric_co2_ppm": 412.5 + (i * 0.2),
            "habitable_zone_flag": True,
            "observation_id": f"OBS_{i:04d}",
        }
        for i in range(500)
    ]

    meta: NasaMissionTarget = vault.ingest_scientific_batch(
        mission="trappist_survey",
        instrument="NIRCam",
        target_name="TRAPPIST-1e",
        records=records,
        year=2026,
    )

    assert meta.lidvid.startswith("urn:nasa:pds:trappist_survey:nircam:")
    assert meta.records_count == 500
    assert meta.compressed_size_bytes > 0
    assert meta.compressed_size_bytes < meta.raw_size_bytes
    assert len(meta.sha256_checksum) == 64


def test_nasa_vault_query_zero_copy(tmp_path: Path) -> None:
    vault = NasaBigDataVaultEngine(base_dir=tmp_path / "test_query_vault")

    records = [
        {"target": "Proxima_b", "flux": 100.0 + i, "quality": 1}
        for i in range(100)
    ]

    vault.ingest_scientific_batch(
        mission="proxima_mission",
        instrument="Spectrograph",
        target_name="Proxima_b",
        records=records,
        year=2026,
    )

    query = "SELECT target, count(*), avg(flux) FROM nasa_data GROUP BY target"
    rows = vault.query_vault_zero_copy(query)

    assert len(rows) == 1
    target_name, count, avg_flux = rows[0]
    assert target_name == "Proxima_b"
    assert count == 100
    assert 140.0 <= avg_flux <= 160.0


def test_vault_telemetry_and_projection() -> None:
    vault = NasaBigDataVaultEngine()
    stats = vault.get_vault_statistics()

    assert stats["total_batches"] >= 1
    assert stats["total_records_indexed"] >= 1000
    assert stats["average_compression_savings_pct"] > 80.0
    assert stats["effective_compression_factor"] > 5.0
    assert stats["projected_disk_for_200gb_raw_data_gb"] < 40.0


@pytest.mark.asyncio
async def test_legal_scraping_compliance() -> None:
    scraper = HighSpeedLegalScraper()
    assert scraper.policy.bot_name == "ScientificGarageBot/2.0"
    assert "Academic" in scraper.policy.user_agent
    assert scraper.policy.max_concurrent_requests <= 10

    # Teste de extração em alvo oficial da NASA
    article = await scraper.fetch_and_extract("https://science.nasa.gov")
    assert article is not None
    assert len(article.canonical_title) > 0
    assert len(article.clean_text) > 100
    assert len(article.content_hash_sha256) == 64
    assert article.tokens_estimated > 50


def test_ast_validity_bigdata_modules() -> None:
    modules = [
        SRC_DIR / "nasa_grade_bigdata_vault.py",
        SRC_DIR / "legal_scraping_masterclass_engine.py",
    ]

    for mod in modules:
        assert mod.exists()
        code = mod.read_text(encoding="utf-8")
        parsed = ast.parse(code, filename=mod.name)
        assert parsed is not None

