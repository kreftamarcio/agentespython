"""
test_dual_drive_sync_suite.py
================================================================================
Suíte de Testes do Motor Dual-Drive Hub Synchronizer (SSD 500GB + HD 500GB).
================================================================================
"""

import sys
from pathlib import Path

import duckdb
import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from dual_drive_hub_synchronizer import (
    DriveHealthMetrics,
    DualDriveHubSynchronizer,
    DualDriveStorageAnalysis,
    DualDriveSyncReceipt,
    TELEMETRY_DB,
)


def test_inspect_drive_metrics():
    """Testa a inspeção física de blocos de disco via statvfs."""
    metrics = DualDriveHubSynchronizer.inspect_drive(
        mount_path=Path("/media/doido/DADOS"),
        label="HP_SSD Test",
        role="Hot Tier",
    )
    assert isinstance(metrics, DriveHealthMetrics)
    assert metrics.total_gb > 50.0
    assert metrics.available_gb > 10.0
    assert metrics.usage_percent >= 0.0
    assert "Hot Tier" in metrics.recommended_role


def test_storage_topology_analysis():
    """Testa a análise comparativa entre SSD e HD."""
    sync = DualDriveHubSynchronizer()
    analysis = sync.analyze_storage_topology()

    assert isinstance(analysis, DualDriveStorageAnalysis)
    assert analysis.combined_free_gb > 500.0  # Mais de 500 GB livres somando SSD + HD
    assert analysis.projected_raw_nasa_capacity_tb > 10.0  # Mais de 10 TB brutos de capacidade
    assert "DUAL-DRIVE CONCATENADA" in analysis.optimal_architecture_verdict


def test_sync_hub_to_hd_loop(tmp_path: Path):
    """Testa a sincronização incremental em diretório de destino isolado."""
    fake_source = tmp_path / "fake_ssd_hub"
    fake_target = tmp_path / "fake_hd_vault"

    # Cria estrutura de arquivos simulada
    (fake_source / "src").mkdir(parents=True)
    (fake_source / "src" / "sample.py").write_text("print('test')", encoding="utf-8")
    (fake_source / "README.md").write_text("# Test Hub", encoding="utf-8")

    sync = DualDriveHubSynchronizer(source_hub=fake_source, target_mirror=fake_target)
    receipt = sync.sync_hub_to_hd_loop(max_attempts=3, subdirs=["src"])

    assert isinstance(receipt, DualDriveSyncReceipt)
    assert receipt.status == "CRAVADO_EM_AMBOS_OS_DISCOS_L9"
    assert receipt.total_files_scanned >= 2
    assert receipt.total_files_copied_or_updated >= 2
    assert (fake_target / "src" / "sample.py").exists()
    assert (fake_target / "README.md").exists()
    assert (fake_target / "RECIBO_CRAVACAO_DUAL_DRIVE_L9.json").exists()


def test_telemetry_receipt_persistence():
    """Testa a persistência do log de sincronização na tabela DuckDB."""
    with duckdb.connect(str(TELEMETRY_DB)) as con:
        count = con.execute("SELECT count(*) FROM dual_drive_sync_logs;").fetchone()[0]
        assert count > 0

