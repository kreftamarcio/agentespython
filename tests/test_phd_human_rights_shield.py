"""
Testes Formais de Conformidade e Integridade: Escudo de Direitos Humanos,
Tutela Legal PcD/Neurodivergente e Defesa Cibernética.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path

import pytest

from src.agentespython.phd_human_rights_shield import (
    CanonicalJobRecord,
    CryptographicCustodySeal,
    CryptographicDomainAudit,
    DuckDBForensicVault,
    HumanRightsAndSecurityVerdict,
    calculate_shannon_entropy_bits_per_byte,
    canonicalize_json_rfc8785,
    compute_merkle_root_sha512,
    detect_unicode_homograph_spoofing,
    format_markdown_dossier,
    generate_custody_seal,
    scan_text_for_explicit_ableist_slurs,
    synthesize_deterministic_dossier,
)


def test_shannon_entropy_detection():
    # Código legítimo de baixa entropia
    clean_code = b"def sum_numbers(a: int, b: int) -> int:\n    return a + b\n"
    ent_clean = calculate_shannon_entropy_bits_per_byte(clean_code)
    assert ent_clean < 5.0, f"Entropia esperada < 5.0, obtida: {ent_clean}"

    # Payload ofuscado de alta entropia
    obfuscated_payload = bytes(range(256))
    ent_obf = calculate_shannon_entropy_bits_per_byte(obfuscated_payload)
    assert ent_obf >= 7.5, f"Entropia esperada >= 7.5, obtida: {ent_obf}"


def test_unicode_homograph_spoofing():
    # Domínio limpo
    is_h, puny, scripts = detect_unicode_homograph_spoofing("github.com")
    assert not is_h
    assert puny == "github.com"
    assert "LATIN" in scripts

    # Domínio com spoofing homográfico (letra 'i' cirílica: U+0456)
    is_h_spoof, puny_spoof, scripts_spoof = detect_unicode_homograph_spoofing("g\u0456thub.com")
    assert is_h_spoof is True
    assert puny_spoof.startswith("xn--")
    assert "CYRILLIC" in scripts_spoof


def test_ableist_slur_interception():
    text_violation = (
        "Requisitos: buscamos pessoas sem frescuras. "
        "Aviso importante: não aceitamos laudo psiquiátrico nem laudo psicossocial ou retardados."
    )
    slurs = scan_text_for_explicit_ableist_slurs(text_violation)
    assert len(slurs) >= 2, f"Deveria interceptar termos discriminatórios, encontrou: {slurs}"
    assert any("retardad" in s.lower() for s in slurs)
    assert any("laudo" in s.lower() for s in slurs)

    text_clean = (
        "Oportunidade inclusiva para pessoas neurodivergentes e PcDs. "
        "Oferecemos trabalho assíncrono, flexibilidade de horários e adaptações razoáveis."
    )
    slurs_clean = scan_text_for_explicit_ableist_slurs(text_clean)
    assert len(slurs_clean) == 0


def test_custody_seal_and_merkle_tree():
    evidence_1 = {
        "incident_id": "INC-01",
        "url": "https://malicious-test-job.com/clone",
        "threat": "TASK_JSON_EXPLOIT",
    }
    evidence_2 = {
        "incident_id": "INC-02",
        "url": "https://fake-ableist-hr.com/apply",
        "threat": "ABLEIST_DISCRIMINATION_ART_88",
    }

    seal_1 = generate_custody_seal("INC-01", evidence_1)
    seal_2 = generate_custody_seal("INC-02", evidence_2)

    assert len(seal_1.sha512_hex) == 128
    assert len(seal_1.blake2b_hex) == 64
    assert len(seal_2.sha512_hex) == 128

    merkle_root = compute_merkle_root_sha512([seal_1.sha512_hex, seal_2.sha512_hex])
    assert len(merkle_root) == 128
    assert merkle_root != seal_1.sha512_hex


def test_duckdb_vault_and_pericial_dossier(tmp_path: Path):
    db_file = str(tmp_path / "test_shield.duckdb")
    vault = DuckDBForensicVault(db_path=db_file)

    job = CanonicalJobRecord(
        ats_provider="GREENHOUSE",
        company_slug="stripe",
        external_job_id="st-101",
        title="Software Engineer - Core Infrastructure",
        canonical_url="https://boards.greenhouse.io/stripe/jobs/st-101",
        published_at_utc=datetime.now(UTC),
        age_in_days=4.2,
        workplace_type="REMOTE",
        compensation_transparent="$200k - $260k",
        raw_description_text="Building resilient systems in Python and Rust.",
        is_stale_ghost_candidate=False,
    )

    crypto = CryptographicDomainAudit(
        domain="stripe.com",
        ascii_punycode="stripe.com",
        is_idn_homograph_attack=False,
        unicode_scripts_detected=["LATIN"],
        domain_age_days=5000.0,
        rdap_registrar="MarkMonitor",
        tls_issuer_org="DigiCert",
        tls_cert_age_days=60.0,
        has_valid_mx_or_soa=True,
        cryptographic_trust_score=1.0,
    )

    verdict = HumanRightsAndSecurityVerdict(
        verdict_status="APPROVED_ETHICAL_REAL_JOB",
        authenticity_probability=0.99,
        neurodivergent_pcd_inclusion_score=0.92,
        uses_ableist_ai_video_screening=False,
        demands_premature_medical_cid_upload=False,
        accommodations_offered=["Horário flexível", "Acomodações sensoriais"],
        forensic_justification="Vaga auditada e verificada na infraestrutura do Greenhouse.",
    )

    vault.upsert_verified_job(job, crypto, verdict)

    # Verifica persistência
    rows = vault.conn.execute("SELECT count(*) FROM verified_ethical_jobs").fetchone()
    assert rows is not None and rows[0] == 1

    # Testa dossiê pericial
    incident = {
        "incident_id": "EXPUNGED:FAKE:corp.com:1",
        "company_or_domain": "corp.com",
        "target_url": "https://corp.com/vaga",
        "expunge_category": "EXPUNGED_ABLEIST_OR_SENSITIVE_DATA_HARVESTING",
    }
    seal = generate_custody_seal(incident["incident_id"], incident)
    mapping, dossier = synthesize_deterministic_dossier(incident, seal, seal.sha512_hex)
    md = format_markdown_dossier(incident, seal, seal.sha512_hex, mapping, dossier)

    assert "LAUDO PERICIAL FORENSE" in md
    assert "Art. 88 § 2º" in md
    assert "LGPD" in md
