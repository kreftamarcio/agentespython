#!/usr/bin/env python3
"""
⚡ Master Execution Engine: Forensic Candidate Auditor & Dual-Track ATS Evaluator
Executing 'phd_auditor_recruiter_master.md' through pure Python verification.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# Add project root and src to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))
sys.path.append(str(BASE_DIR / "src"))

from ats_sovereign_saas.engine.ats_scorer import BigTechATSScorer


def get_pdf_page_count(pdf_path: str) -> int:
    try:
        out = subprocess.check_output(["pdfinfo", pdf_path]).decode("utf-8")
        for line in out.splitlines():
            if "Pages:" in line:
                return int(line.split(":")[1].strip())
    except Exception:
        return -1
    return -1


def get_pdf_text(pdf_path: str) -> str:
    return subprocess.check_output(["pdftotext", pdf_path, "-"]).decode("utf-8")


def run_phd_execution():
    print("=" * 80)
    print("🔬 EXECUTANDO AUDITORIA FORENSE & SISTEMA DUAL-TRACK (PROMPT PHD V6.0 SOTA)")
    print("=" * 80)

    # 1. Verification of Track 1: Brasil Ação Afirmativa
    pdf2_br = "/home/doido/Área de trabalho/00_CURRICULO_MESTRE_SOBERANO_ATS99.pdf"
    pdf1_br = "/home/doido/Área de trabalho/00_CURRICULO_MESTRE_SOBERANO_1PAGINA_ATS99.pdf"
    md_br   = "/home/doido/Área de trabalho/00_CURRICULO_MESTRE_SOBERANO_ATS99.md"

    print("\n--- [FASE 1] AUDITORIA DO TRACK BRASIL (AÇÃO AFIRMATIVA) ---")
    p2_br = get_pdf_page_count(pdf2_br)
    p1_br = get_pdf_page_count(pdf1_br)
    print(f"📄 PDF 2 Páginas: {p2_br} páginas (esperado: 2)")
    print(f"📄 PDF 1 Página:  {p1_br} páginas (esperado: 1)")
    assert p2_br == 2 and p1_br == 1, "Falha de calibração de página no Track BR!"

    txt2_br = get_pdf_text(pdf2_br)
    # Check forbidden in BR
    forbidden_cids = re.findall(r"\bF31\b|\bF90\b|\b6C46\b|\bCID\b", txt2_br, re.I)
    assert len(forbidden_cids) == 0, f"Violação de CIDs no Track BR: {forbidden_cids}"
    assert "Neurodivergente" in txt2_br, "Ausente menção afirmativa no Track BR"
    print("✅ Track Brasil: Zero CIDs, Ação Afirmativa ética e laudo sob demanda confirmado.")

    # 2. Verification of Track 2: Global USD (Silicon Valley ADA/EEOC Compliant)
    pdf2_us = "/home/doido/Área de trabalho/00_RESUME_GLOBAL_TIER1_USD.pdf"
    pdf1_us = "/home/doido/Área de trabalho/00_RESUME_GLOBAL_TIER1_1PAGE_USD.pdf"
    md_us   = "/home/doido/Área de trabalho/00_RESUME_GLOBAL_TIER1_USD.md"

    print("\n--- [FASE 2] AUDITORIA DO TRACK GLOBAL (SILICON VALLEY / USD) ---")
    p2_us = get_pdf_page_count(pdf2_us)
    p1_us = get_pdf_page_count(pdf1_us)
    print(f"📄 PDF 2 Páginas: {p2_us} páginas (esperado: 2)")
    print(f"📄 PDF 1 Página:  {p1_us} páginas (esperado: 1)")
    assert p2_us == 2 and p1_us == 1, "Falha de calibração de página no Track Global!"

    txt2_us = get_pdf_text(pdf2_us)
    medical_us = re.findall(r"neurodiverg|laudo|cid|f31|f90|6c46|disability", txt2_us, re.I)
    assert len(medical_us) == 0, f"Violação ADA/EEOC no Track Global: {medical_us}"
    print("✅ Track Global: 100% ADA/EEOC Compliant (Zero menções médicas no PDF).")

    # 3. ATS Scoring Benchmark for Both Tracks
    scorer = BigTechATSScorer()

    print("\n--- [FASE 3] BENCHMARKING DE ATS EM BIG TECHS ---")
    # Score BR
    jd_br = """
    Desenvolvedor Backend Python Especialista em Engenharia de IA e Dados.
    Model Context Protocol (MCP), Arquitetura de Prompt, FastAPI, DuckDB, Neon PostgreSQL, Pytest.
    """
    with open(md_br) as f:
        res_br = scorer.evaluate(jd_br, f.read())
    print(f"🏆 Score ATS Track Brasil: {res_br['total_score']}% (Aprovado: {res_br['passed_95_threshold']})")

    # Score US
    jd_us = """
    Lead Python Developer & AI Systems Architect
    Required Skills:
    - Deep expertise in Model Context Protocol (MCP stdio, SSE, JSON-RPC 2.0)
    - Advanced context engineering, token pruning, KV-cache optimization, and prompt architectures
    - Strong Python 3.12+ backend development (FastAPI, AsyncIO, Pytest, Pydantic v2)
    - Data pipelines with DuckDB, Polars, and PostgreSQL (Neon)
    - Full-stack integration with TypeScript, Next.js, React, and Vercel AI SDK
    - Proven track record with CI/CD GitHub Actions and cryptographic code security
    """
    with open(md_us) as f:
        res_us = scorer.evaluate(jd_us, f.read())
    print(f"🏆 Score ATS Track Global USD: {res_us['total_score']}% (Aprovado: {res_us['passed_95_threshold']})")

    print("\n" + "=" * 80)
    print("🎉 EXECUÇÃO SOBERANA CONCLUÍDA: SISTEMA DUAL-TRACK 100% OPERACIONAL E CONFORME!")
    print("=" * 80)


if __name__ == "__main__":
    run_phd_execution()
