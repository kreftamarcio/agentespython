"""
test_7tb_vault_suite.py
================================================================================
Suíte de Testes Unitários e de Integração para o Cofre Soberano de 7 Terabytes da NASA
e Auditoria Pericial L9 do Coronel Cientista.
================================================================================
"""

import os
import sys
from pathlib import Path

import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from coronel_scientific_auditor import CoronelScientificAuditor, L9HomologationReport
from nasa_7tb_sovereign_vault import Sovereign7TBVaultEngine, VaultCapacityMatrix


@pytest.fixture
def vault_engine(tmp_path: Path) -> Sovereign7TBVaultEngine:
    """Fixture que fornece uma instância isolada do Sovereign7TBVaultEngine em tmp_path."""
    return Sovereign7TBVaultEngine(base_dir=tmp_path / "nasa_7tb_test_vault")


def test_7tb_capacity_matrix_calculation(vault_engine: Sovereign7TBVaultEngine):
    """Testa o cálculo da prova matemática de capacidade para 7.000 GB brutos."""
    matrix = vault_engine.calculate_7tb_capacity_matrix(available_disk_gb=391.71)
    assert isinstance(matrix, VaultCapacityMatrix)
    assert matrix.target_raw_terabytes == 7.0
    assert matrix.target_raw_gigabytes == 7000.0
    assert matrix.empirical_compression_factor == 20.3
    assert matrix.space_savings_percentage == 95.07
    assert matrix.physical_disk_required_gb == 344.83
    assert matrix.capacity_margin_headroom_gb == round(391.71 - 344.83, 2)
    assert matrix.projected_total_scientific_records > 15_000_000_000
    assert matrix.estimated_json_inodes_saved > 15_000_000


def test_shard_ingestion_and_compression(vault_engine: Sovereign7TBVaultEngine):
    """Testa a gravação de shards colunares com compressão Parquet Zstandard e estatísticas de min/max."""
    records = [
        {
            "target_name": "Kepler-22b",
            "mission_name": "kepler",
            "instrument_id": "Photometer",
            "observation_epoch_bjd": 2455000.0 + i * 0.01,
            "wavelength_microns": 0.4 + (i % 100) * 0.005,
            "flux_density_mJy": 120.5 + (i % 10) * 0.1,
            "flux_uncertainty": 0.002,
            "quality_flag": 0,
        }
        for i in range(2000)
    ]

    receipt = vault_engine.write_optimized_shard(
        mission="kepler",
        instrument="Photometer",
        target_name="Kepler-22b",
        records=records,
        year=2026,
        month=11,
    )

    assert receipt.records_count == 2000
    assert receipt.raw_json_bytes > receipt.compressed_parquet_bytes
    assert receipt.compression_ratio_pct > 80.0
    assert receipt.effective_factor > 5.0
    assert len(receipt.sha256_checksum) == 64
    assert Path(receipt.shard_path).exists()


def test_predicate_pushdown_query(vault_engine: Sovereign7TBVaultEngine):
    """Testa a execução de consulta SQL analítica com predicate pushdown via DuckDB."""
    records = [
        {
            "target_name": "TRAPPIST-1e",
            "mission_name": "james_webb",
            "instrument_id": "MIRI",
            "observation_epoch_bjd": 2460100.0 + i * 0.005,
            "wavelength_microns": 5.0 + (i % 50) * 0.2,
            "flux_density_mJy": 85.0 + (i % 20) * 0.5,
            "flux_uncertainty": 0.01,
            "quality_flag": 0,
        }
        for i in range(1500)
    ]

    vault_engine.write_optimized_shard(
        mission="james_webb",
        instrument="MIRI",
        target_name="TRAPPIST-1e",
        records=records,
        year=2026,
        month=11,
    )

    res = vault_engine.execute_predicate_pushdown_query("wavelength_microns BETWEEN 6.0 AND 8.0")
    assert len(res) == 1
    count_val, avg_flux, min_wl, max_wl = res[0]
    assert count_val > 0
    assert 6.0 <= min_wl <= 8.0
    assert 6.0 <= max_wl <= 8.0


def test_coronel_scientific_auditor_homologation():
    """Testa a auditoria pericial L9 completa e a emissão do certificado pelo Coronel Cientista."""
    auditor = CoronelScientificAuditor(mount_point="/media/doido/DADOS")
    report = auditor.run_full_l9_audit()

    assert isinstance(report, L9HomologationReport)
    assert report.homologation_verdict == "HOMOLOGADO_SOBERANO_L9_DEFINITIVO"
    assert report.target_capacity_terabytes == 7.0
    assert report.empirical_compression_factor >= 18.0
    assert report.disk_required_for_7tb_gb == 344.83
    assert report.predicate_pushdown_latency_ms < 100.0
    assert "CONFORME" in report.legal_compliance_status
    assert Path(HUB_ROOT / "telemetry" / "CERTIFICADO_7TB_NASA_HOMOLOGADO.json").exists()

