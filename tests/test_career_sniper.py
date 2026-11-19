#!/usr/bin/env python3
"""
🧪 Test Suite for ATS Sovereign Career Sniper & Auto-Matchmaker v3.5
Verifies ATS scoring accuracy, ReportLab PDF synthesis, SQLite CRM transactions,
Brain AI Copilot endpoints, and Financial Calculator.
"""

import io
import os
import sys
import time
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ats_sovereign_saas.app import DEFAULT_SOVEREIGN_RESUME_TEXT, app
from ats_sovereign_saas.engine.ats_scorer import BigTechATSScorer
from ats_sovereign_saas.engine.brain_ai_copilot import BrainAICopilot
from ats_sovereign_saas.engine.job_sniper import GlobalJobSniper
from ats_sovereign_saas.engine.pdf_synthesizer import SovereignResumeSynthesizer
from ats_sovereign_saas.engine.tracker_db import TrackerDatabase
from ats_sovereign_saas.models import ApplicationRecord, ApplicationStage

SAMPLE_JD = """
Senior Python Backend Developer (Remote)
Requirements:
- 3+ years experience with Python, FastAPI, and SQL.
- Strong knowledge of Docker, CI/CD, AWS or GCP, and Linux.
- Experience with Pytest, Pydantic, Git, and automated testing.
- Autonomous asynchronous communication skills for remote work.
"""


def test_ats_scorer_evaluates_high_match():
    scorer = BigTechATSScorer()
    report = scorer.evaluate(SAMPLE_JD, DEFAULT_SOVEREIGN_RESUME_TEXT)
    assert report["total_score"] >= 88.0, f"Expected score >= 88, got {report['total_score']}"
    assert "python" in report["matched_keywords"]
    assert "fastapi" in report["matched_keywords"]
    assert report["breakdown"]["hard_skills"]["score"] >= 25.0


def test_pdf_synthesizer_generates_valid_files(tmp_path):
    synthesizer = SovereignResumeSynthesizer()
    p1 = tmp_path / "resume_1p.pdf"
    res1 = synthesizer.synthesize_1page(SAMPLE_JD, p1, "Python Backend Specialist")
    assert res1.exists()
    assert res1.stat().st_size > 3000

    p2 = tmp_path / "resume_2p.pdf"
    res2 = synthesizer.synthesize_2page_master(SAMPLE_JD, p2, "Python Backend Specialist")
    assert res2.exists()
    assert res2.stat().st_size > 5000

    letter = synthesizer.generate_cover_letter(SAMPLE_JD, "Scale AI", "Python Specialist")
    assert "Prezada Equipe de Engenharia da Scale AI" in letter
    assert "Márcio Krefta Fontella" in letter


def test_tracker_db_crud(tmp_path):
    test_db_file = tmp_path / "test_tracker.sqlite3"
    db = TrackerDatabase(test_db_file)
    app_record = ApplicationRecord(
        job_id="test-job-001",
        title="Python Developer",
        company="Global AI Inc",
        url="https://example.com/apply",
        salary="$4,000 USD / mo",
        currency="USD",
        stage=ApplicationStage.DISCOVERED,
        ats_score=96.5,
        notes="High affinity position",
    )
    app_id = db.save_application(app_record)
    assert app_id > 0

    apps = db.list_applications()
    assert len(apps) == 1
    assert apps[0]["company"] == "Global AI Inc"

    updated = db.update_application_stage(app_id, ApplicationStage.APPLIED, "Applied via website")
    assert updated is True

    summary = db.get_summary()
    assert summary["total_applications"] == 1
    assert summary["by_stage"].get("APPLIED") == 1


def test_job_sniper_instant_platforms():
    sniper = GlobalJobSniper()
    instant_jobs = sniper.get_instant_platforms()
    assert len(instant_jobs) >= 4
    outlier = next((j for j in instant_jobs if "outlier" in j.id.lower()), None)
    assert outlier is not None
    assert outlier.currency.value == "USD"
    assert outlier.ease_score >= 95


def test_copilot_financial_calculator():
    calc = BrainAICopilot.calculate_financial_yield(3500, "USD")
    assert calc["currency"] == "USD"
    assert calc["gross_monthly_foreign"] == 3500
    assert calc["gross_monthly_brl"] > 18000
    assert calc["net_monthly_liquid_brl"] > 16000
    assert "Simples Nacional" in calc["tax_regime_recommendation"]


def test_copilot_boolean_searches():
    b_data = BrainAICopilot.generate_linkedin_boolean_searches("Python Developer")
    assert "queries" in b_data
    assert len(b_data["queries"]) >= 3
    assert any("Remote" in q["boolean"] for q in b_data["queries"])


def test_fastapi_endpoints():
    client = TestClient(app)
    r_health = client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "healthy"

    r_score = client.post("/api/score", json={"jd_text": SAMPLE_JD})
    assert r_score.status_code == 200
    data = r_score.json()
    assert "total_score" in data
    assert data["total_score"] >= 80

    r_cover = client.post(
        "/api/cover-letter",
        json={"jd_text": SAMPLE_JD, "company_name": "Turing", "job_title": "Python Developer"},
    )
    assert r_cover.status_code == 200
    assert "cover_letter" in r_cover.json()

    r_fin = client.post(
        "/api/copilot/financial-calculator", json={"salary_amount": 4000, "currency": "USD"}
    )
    assert r_fin.status_code == 200
    assert r_fin.json()["gross_monthly_foreign"] == 4000

    r_bool = client.get("/api/copilot/boolean-search?title=Python%20Backend")
    assert r_bool.status_code == 200
    assert len(r_bool.json()["queries"]) >= 3

    r_view1 = client.get("/api/view-pdf/1page")
    assert r_view1.status_code == 200
    assert r_view1.headers["content-type"] == "application/pdf"


def test_auto_snipe_and_download_kit():
    client = TestClient(app)
    payload = {
        "jd_text": SAMPLE_JD,
        "job_title": "Python Backend Specialist",
        "company_name": "Antigravity Lab",
        "salary_amount": 3800.0,
        "currency": "USD",
        "save_to_crm": True,
    }
    r = client.post("/api/sniper/auto-snipe", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert data["ats_score"] >= 85.0
    assert "cover_letter" in data
    assert len(data["application_answers"]) >= 3
    assert "kit_download_url" in data

    # Test downloading the ZIP application kit
    r_zip = client.get("/api/sniper/download-kit?company=Antigravity_Lab")
    assert r_zip.status_code == 200
    assert r_zip.headers["content-type"] == "application/zip"
    assert len(r_zip.content) > 1000

    # Verify ZIP contents
    zf = zipfile.ZipFile(io.BytesIO(r_zip.content))
    names = zf.namelist()
    assert any("Curriculo" in n for n in names)
    assert any("CoverLetter" in n for n in names)
    assert any("STAR" in n for n in names)
    assert any("README" in n for n in names)


def test_ats_scorer_caching_speed():
    scorer = BigTechATSScorer()
    # First run (populate cache)
    t0 = time.perf_counter()
    r1 = scorer.evaluate(SAMPLE_JD, DEFAULT_SOVEREIGN_RESUME_TEXT)
    t1 = time.perf_counter() - t0

    # Second run (cached)
    t0 = time.perf_counter()
    r2 = scorer.evaluate(SAMPLE_JD, DEFAULT_SOVEREIGN_RESUME_TEXT)
    t2 = time.perf_counter() - t0

    assert r1["total_score"] == r2["total_score"]
    assert t2 < 0.005, f"Expected cache retrieval in < 5ms, got {t2 * 1000:.2f}ms"
