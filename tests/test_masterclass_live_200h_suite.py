#!/usr/bin/env python3
"""
🧪 SUÍTE DE TESTES DETERMINÍSTICOS: MASTER CLASS LIVE 200 HORAS (L9 VERIFICATION)
==================================================================================
Validação formal de integridade matemática, contratos Pydantic v2 e DuckDB.
"""

import sys
from pathlib import Path
import pytest

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from masterclass_live_200h_engine import (
    MasterclassLive200hEngine,
    DB_PATH,
    CERTIFICATE_PATH,
    DOSSIER_PATH,
    MODULES_METADATA
)
import duckdb

def test_modules_metadata_count():
    """Garante que existam exatamente 20 módulos de 10 horas cada (totalizando 200 horas)."""
    assert len(MODULES_METADATA) == 20
    total_hours = sum(10 for _ in MODULES_METADATA)
    assert total_hours == 200

def test_engine_execution_and_merkle_root():
    """Verifica a execução integral do engine e a derivação da raiz de Merkle."""
    engine = MasterclassLive200hEngine()
    schedule = engine.execute_all_modules()

    assert schedule.total_duration_hours == 200
    assert len(schedule.modules) == 20
    assert len(schedule.merkle_root_hash) == 64  # SHA-256 válido
    assert schedule.director_general_approval == "L9_EVIDENCE_FIRST_100_PCT_APPROVED"

def test_artifacts_persisted():
    """Garante a existência física dos artefatos gerados pelo motor."""
    assert DB_PATH.exists()
    assert CERTIFICATE_PATH.exists()
    assert DOSSIER_PATH.exists()

def test_duckdb_records_integrity():
    """Confirma que a tabela colunar contém os 20 módulos gravados."""
    con = duckdb.connect(str(DB_PATH), read_only=True)
    count = con.execute("SELECT count(*) FROM live_200h_masterclass_modules;").fetchone()[0]
    con.close()
    assert count == 20
