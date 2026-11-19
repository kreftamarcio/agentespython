"""
tests/test_masterclass_instagram_and_usb_suite.py
================================================================================
Suíte de Testes Unitários e Periciais:
1. Auditoria de Desconexão Segura do Cabo USB no Motorola Edge 60 Neo.
2. Modelagem do Algoritmo do Instagram para Direitos Humanos e Neurodivergência.
3. Blindagem Jurídico-Penal Brasileira contra o Capacitismo nas Redes Sociais.
4. Preservação Criptográfica de Evidências Forenses Digitais (SHA-256).
5. Geração de PDF Vetorial A4 de Alta Fidelidade (ReportLab).
================================================================================
"""

from __future__ import annotations

import sys
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))
if str(HUB_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(HUB_ROOT / "scripts"))

import pytest
from scripts.masterclass_motorola_usb_safe_disconnect_auditor import (
    MotorolaUSBSafeDisconnectAuditor,
    SafeDisconnectDossier,
)
from scripts.masterclass_instagram_neurodivergente_human_rights import (
    BrazilianPenalShieldAgainstAbleism,
    DigitalForensicPreservationEngine,
    InstagramHumanRightsRecommendationEngine,
    MasterclassPDFGenerator,
    NeurodivergentPostMetrics,
)


def test_motorola_usb_safe_disconnect_auditor():
    """Valida a camada pericial de desconexão USB."""
    auditor = MotorolaUSBSafeDisconnectAuditor(target_ip="192.168.0.71", default_port=5555)
    dossier = auditor.run_forensic_audit()

    assert isinstance(dossier, SafeDisconnectDossier)
    assert dossier.device == "Motorola Edge 60 Neo (Dimensity 7300, Android 16)"
    assert "5555" in dossier.adb_endpoint or "192.168.0.71" in dossier.adb_endpoint
    assert dossier.battery_level_pct >= 20
    assert dossier.battery_health_pct > 80
    assert dossier.can_disconnect_usb is True
    assert dossier.forensic_verdict == "AUTORIZADA_A_DESCONEXAO_DO_CABO_USB_COM_100_PCT_DE_SEGURANCA"
    assert len(dossier.checks) >= 5
    assert len(dossier.recommendations) >= 4


def test_instagram_algorithm_human_rights_scoring():
    """Valida a função de utilidade do algoritmo Meta DLRM para inclusão e direitos humanos."""
    engine = InstagramHumanRightsRecommendationEngine()

    high_impact_post = NeurodivergentPostMetrics(
        topic_category="DIREITOS_HUMANOS",
        duration_seconds=10.0,
        average_watch_time=13.0,
        reach=100000,
        impressions=130000,
        direct_message_shares=7000,  # 7%
        saves=5000,                  # 5%
        comments_meaningful=800,
        likes=12000,
        follows_gained=1200,
        has_accessible_closed_captions=True,
        has_alt_text_description=True,
        has_sensory_friendly_pacing=True,
    )

    eval_result = engine.evaluate_content_reach_potential(high_impact_post)
    assert eval_result["score_algoritmico"] >= 80.0
    assert "ONDA 3" in eval_result["onda_distribuicao"]
    assert eval_result["send_to_reach_shares"] == "7.00%"
    assert eval_result["save_to_reach_bookmarks"] == "5.00%"
    assert eval_result["bonus_acessibilidade"] == "+19.0 pts"


def test_brazilian_penal_shield_statutes():
    """Valida o corpo dogmático penal contra capacitismo e ofensa a neurodivergentes."""
    statutes = BrazilianPenalShieldAgainstAbleism.get_statutes()
    assert len(statutes) >= 4

    pcd_statute = next((s for s in statutes if "13.146/2015" in s.diploma), None)
    assert pcd_statute is not None
    assert "Art. 88" in pcd_statute.artigo
    assert "2 (dois) a 5 (cinco) anos" in pcd_statute.majorante_redes_sociais.lower() or "2 a 5 anos" in pcd_statute.majorante_redes_sociais.lower()
    assert "Art. 88, § 3º" in pcd_statute.efeito_cautelar_imediato

    autism_statute = next((s for s in statutes if "12.764/2012" in s.diploma), None)
    assert autism_statute is not None
    assert "Art. 1º, § 2º" in autism_statute.artigo

    cp_statute = next((s for s in statutes if "Código Penal" in s.diploma), None)
    assert cp_statute is not None
    assert "140, § 3º" in cp_statute.artigo


def test_digital_forensic_evidence_preservation():
    """Valida a geração de hash SHA-256 e cadeia de custódia da prova."""
    suspect = "@infrator_capacitista"
    url = "https://instagram.com/reel/XYZ123"
    comment = "Esse usuário é um retardado"

    evidence = DigitalForensicPreservationEngine.preserve_evidence(
        suspect_profile=suspect,
        post_url=url,
        offensive_comment=comment,
    )

    assert evidence.evidence_id.startswith("FORENSIC-CRIME-L9-")
    assert len(evidence.evidence_sha256_hash) == 64
    assert "Art. 88, § 2º da Lei 13.146/2015" in evidence.penal_framing
    assert "2 A 5 ANOS DE RECLUSÃO" in evidence.penal_framing
    assert len(evidence.action_protocol) >= 5


def test_masterclass_pdf_generation(tmp_path):
    """Valida a compilação do PDF vetorial A4 via ReportLab."""
    pdf_path = tmp_path / "test_masterclass.pdf"
    engine = InstagramHumanRightsRecommendationEngine()
    dummy_post = NeurodivergentPostMetrics(
        topic_category="AUTISMO",
        duration_seconds=8.0,
        average_watch_time=10.0,
        reach=5000,
        impressions=6000,
        direct_message_shares=300,
        saves=250,
        comments_meaningful=40,
        likes=500,
        follows_gained=60,
    )
    sim_result = engine.evaluate_content_reach_potential(dummy_post)
    statutes = BrazilianPenalShieldAgainstAbleism.get_statutes()
    evidence = DigitalForensicPreservationEngine.preserve_evidence("@test", "http://test", "ofensa")

    success = MasterclassPDFGenerator.generate_pdf(
        output_pdf_path=pdf_path,
        sim_results=[sim_result],
        statutes=statutes,
        evidence_demo=evidence,
    )

    assert success is True
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 5000
