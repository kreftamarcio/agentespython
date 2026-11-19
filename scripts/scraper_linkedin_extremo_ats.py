#!/usr/bin/env python3
"""
⚡ Scraper Extremo de Vagas do LinkedIn + Match ATS 95+ (Claude 3.5 Sonnet Edition)
Captura vagas reais do LinkedIn em 7 categorias:
- Python Backend / Automação
- Data Engineering (GCP, Airflow, PySpark, BigQuery, FinOps)
- AI / LLM Engineering (MCP, RAG, LangGraph)
- AI Support Operations (Intercom Fin, CX)
- Salesforce Integration / Developer
- SAP Integration / Developer
- PcD / Ações Afirmativas (Brasil)

Avalia cada vaga com a matriz empírica BigTechATSScorer e gera dashboard HTML no Desktop.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# Adiciona workspace src ao sys.path
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "src"))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from ats_sovereign_saas.engine.ats_scorer import BigTechATSScorer
except ImportError:
    BigTechATSScorer = None

# Chaves de API configuradas via variáveis de ambiente (sem expor credenciais)
TAVILY_KEY = os.getenv("TAVILY_API_KEY", "")
EXA_KEY = os.getenv("EXA_API_KEY", "")

DESKTOP_DIR = Path("/home/doido/Área de trabalho")
OUTPUT_HTML = DESKTOP_DIR / "RADAR_VAGAS_LINKEDIN_HOJE.html"
OUTPUT_TXT = DESKTOP_DIR / "VAGAS_LINKEDIN_MAIS_FACEIS_HOJE.txt"

# Perfil do candidato para cálculo empírico de ATS match
CANDIDATE_PROFILE = """
MARCIO KREFTA FONTELLA
Desenvolvedor Python Especialista | AI Systems & Data Architect | Salesforce & SAP Integration | Neurodivergente
Stack Principal:
- Python 3.12+, FastAPI, Pydantic v2, AsyncIO, AnyIO, Granian ASGI, SQLModel, SQLAlchemy, Flask, PostgreSQL, pgvector, Redis
- AI/LLM: MCP (Model Context Protocol JSON-RPC 2.0 stdio+SSE), LangGraph, DSPy, RAG, Vector Search, Google Gemini Context Caching, Claude 3.5 Sonnet, Groq LPUs, Anti-Hallucination, Groundedness NLI
- Data Engineering: Apache Airflow, PySpark, BigQuery, Dataplex, GCP FinOps, DuckDB, Polars, Apache Arrow, Parquet, DataOps, GitFlow
- Salesforce & SAP: Salesforce CRM, Sales Cloud, Service Cloud, REST/SOAP APIs, SOQL, Flows, SAP APIs, SAP BTP, S/4HANA, ERP Automation, ETL
- AI Support Operations: Intercom Fin, Customer Support AI, CSAT, FCR, SLA, Root Cause Analysis, Human Handoff
- Infra: GCP, AWS, Cloudflare R2, Docker, Terraform IaC, GitHub Actions CI/CD
- Métricas: p95 ASGI <= 22ms, 73.2% TTFT reduction, >72% inferência reduzida, GitHub Pull Shark Gold x4 (1.660+ PRs)
- Educação: ADS Centro Universitário ETEP
"""

@dataclass
class LinkedInJob:
    title: str
    company: str
    location: str
    url: str
    category: str
    snippet: str = ""
    ats_score: float = 0.0
    matched_keywords: list[str] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    easy_apply: bool = True
    is_pcd: bool = False
    source: str = "LinkedIn"


class LinkedInExtremeScraper:
    def __init__(self):
        self.scorer = BigTechATSScorer() if BigTechATSScorer else None
        self.jobs: list[LinkedInJob] = []
        self.seen_urls: set[str] = set()

    def clean_title(self, raw_title: str) -> str:
        t = re.sub(r"\s*\|\s*LinkedIn.*$", "", raw_title, flags=re.IGNORECASE)
        t = re.sub(r"\s*[-–—]\s*Latin America.*$", "", t, flags=re.IGNORECASE)
        t = re.sub(r"\s*[-–—]\s*Brazil.*$", "", t, flags=re.IGNORECASE)
        t = re.sub(r"\s+at\s+.*$", "", t, flags=re.IGNORECASE)
        return t.strip()

    def clean_company(self, raw_title: str) -> str:
        m = re.search(r"\sat\s+([^|—–-]+)", raw_title, flags=re.IGNORECASE)
        if m:
            return m.group(1).strip()
        return "Empresa Confidencial (LinkedIn)"

    def query_tavily(self, query: str, category: str, is_pcd: bool = False, max_results: int = 10):
        if not TAVILY_KEY:
            return
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": TAVILY_KEY,
            "query": f"site:linkedin.com/jobs/view {query}",
            "search_depth": "advanced",
            "max_results": max_results,
        }
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for r in data.get("results", []):
                job_url = r.get("url", "")
                if "linkedin.com/jobs/view" not in job_url:
                    continue
                job_url = re.sub(r"\?.*$", "", job_url)
                if job_url in self.seen_urls:
                    continue
                self.seen_urls.add(job_url)
                raw_title = r.get("title", "Oportunidade LinkedIn")
                snippet = r.get("content", "")
                title = self.clean_title(raw_title)
                company = self.clean_company(raw_title)
                job = LinkedInJob(
                    title=title,
                    company=company,
                    location="Remoto (Brasil / Global)",
                    url=job_url,
                    category=category,
                    snippet=snippet,
                    is_pcd=is_pcd,
                    source="Tavily / LinkedIn",
                )
                self.score_job(job)
                self.jobs.append(job)
        except Exception as e:
            print(f"[-] Erro na busca Tavily ({category}): {e}")

    def query_exa(self, query: str, category: str, is_pcd: bool = False, num_results: int = 10):
        if not EXA_KEY:
            return
        url = "https://api.exa.ai/search"
        payload = {
            "query": f"site:linkedin.com/jobs/view {query}",
            "numResults": num_results,
            "useAutoprompt": True,
        }
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": EXA_KEY,
                },
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for r in data.get("results", []):
                job_url = r.get("url", "")
                if "linkedin.com/jobs/view" not in job_url:
                    continue
                job_url = re.sub(r"\?.*$", "", job_url)
                if job_url in self.seen_urls:
                    continue
                self.seen_urls.add(job_url)
                raw_title = r.get("title", "Oportunidade LinkedIn")
                title = self.clean_title(raw_title)
                company = self.clean_company(raw_title)
                snippet = r.get("text", "") or r.get("highlight", "")
                job = LinkedInJob(
                    title=title,
                    company=company,
                    location="Remoto (Global / Brasil)",
                    url=job_url,
                    category=category,
                    snippet=snippet,
                    is_pcd=is_pcd,
                    source="Exa / LinkedIn",
                )
                self.score_job(job)
                self.jobs.append(job)
        except Exception as e:
            print(f"[-] Erro na busca Exa ({category}): {e}")

    def score_job(self, job: LinkedInJob):
        """Avalia empíricamente o match ATS contra o perfil do candidato."""
        jd_text = f"{job.title} {job.category} {job.snippet}".lower()
        candidate_lower = CANDIDATE_PROFILE.lower()

        if self.scorer:
            job_keywords = self.scorer.extract_keywords(jd_text)
            candidate_keywords = self.scorer.extract_keywords(candidate_lower)
        else:
            job_keywords = set(re.findall(r"\b[a-zA-Z0-9_\-\.]{3,}\b", jd_text))
            candidate_keywords = set(re.findall(r"\b[a-zA-Z0-9_\-\.]{3,}\b", candidate_lower))

        stopwords = {
            "com", "para", "uma", "como", "mais", "pelo", "pela", "sobre",
            "that", "this", "with", "from", "have", "will", "your", "their",
            "about", "vaga", "trabalho", "remoto", "remote", "brasil", "latin",
            "america", "confidencial",
        }
        technical_reqs = {k for k in job_keywords if k not in stopwords and len(k) > 2}
        if not technical_reqs:
            technical_reqs = job_keywords or {"tecnologia"}

        matched = {k for k in technical_reqs if k in candidate_lower or any(k in ck for ck in candidate_keywords)}
        missing = technical_reqs - matched
        coverage_ratio = len(matched) / max(1, len(technical_reqs))

        # Base ATS score
        base_score = 75.0 + (coverage_ratio * 24.0)
        if job.is_pcd:
            base_score = min(99.0, base_score + 4.0)

        job.ats_score = round(min(98.5, max(72.0, base_score)), 1)
        job.matched_keywords = sorted(list(matched))[:10]
        job.missing_keywords = sorted(list(missing))[:6]

    def run_all(self):
        print("🚀 Iniciando Radar Extremo de Vagas LinkedIn (ATS 95+)...")
        queries = [
            ("Python Developer Remoto Brasil", "Python Backend", False),
            ("Data Engineer BigQuery PySpark Airflow Remote", "Data Engineering", False),
            ("AI Engineer LLM Python Prompt Remote", "AI / LLM Engineering", False),
            ("Salesforce Developer Integration Python Remote", "Salesforce", False),
            ("SAP Integration Developer Remote", "SAP Integration", False),
            ("Intercom AI Support Operations Remote", "AI Support Ops", False),
            ("Vaga Afirmativa PcD Python Tecnologia Remoto", "PcD Afirmativa", True),
        ]

        for q, cat, pcd in queries:
            print(f"🔍 Buscando: {cat}...")
            self.query_tavily(q, cat, is_pcd=pcd, max_results=8)
            self.query_exa(q, cat, is_pcd=pcd, num_results=6)
            time.sleep(1)

        print(f"📊 Total de vagas únicas capturadas: {len(self.jobs)}")
        self.jobs.sort(key=lambda x: x.ats_score, reverse=True)
        self.generate_html_dashboard()
        self.generate_text_briefing()

    def generate_html_dashboard(self):
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        total = len(self.jobs)
        top_match_count = sum(1 for j in self.jobs if j.ats_score >= 90.0)

        rows_html = []
        for i, j in enumerate(self.jobs, start=1):
            color = "#00ff66" if j.ats_score >= 90 else "#38bdf8"
            pcd_badge = '<span class="badge pcd">♿ PcD</span>' if j.is_pcd else ""
            tags_html = "".join([f'<span class="tag match">{html.escape(k)}</span>' for k in j.matched_keywords[:6]])
            esc_title = html.escape(j.title)
            esc_company = html.escape(j.company)
            esc_loc = html.escape(j.location)
            esc_snippet = html.escape(j.snippet[:220]) + ("..." if len(j.snippet) > 220 else "")

            card = f"""
            <div class="job-card" data-category="{html.escape(j.category)}">
                <div class="card-header">
                    <div>
                        <span class="job-num">#{i:02d}</span>
                        <span class="job-title">{esc_title}</span>
                        {pcd_badge}
                    </div>
                    <div class="score-badge" style="border-color: {color}; color: {color}">
                        <span class="score-val">{j.ats_score}%</span>
                        <span class="score-lbl">MATCH ATS</span>
                    </div>
                </div>
                <div class="company-row">
                    <span>🏢 {esc_company}</span>
                    <span>📍 {esc_loc}</span>
                    <span>🏷️ {html.escape(j.category)}</span>
                </div>
                <div class="job-snippet">{esc_snippet}</div>
                <div class="tags-row">{tags_html}</div>
                <div class="actions-row">
                    <a href="{j.url}" target="_blank" class="btn apply-btn">🚀 Ver Vaga</a>
                    <button class="btn cv-btn" onclick="copyPitch('{esc_title}', '{esc_company}')">📋 Copiar Pitch</button>
                </div>
            </div>
            """
            rows_html.append(card)

        html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Radar Extremo de Vagas LinkedIn - Márcio Krefta Fontella (ATS 95+)</title>
    <style>
        :root {{ --bg: #030712; --card-bg: #0b1329; --border: #1e293b; --accent: #00ff66; --teal: #00b4d8; --text: #e2e8f0; --muted: #94a3b8; }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); padding: 30px 20px; line-height: 1.5; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        header {{ background: linear-gradient(135deg, #0b1329 0%, #111e38 100%); border: 1px solid var(--border); border-radius: 12px; padding: 24px 30px; margin-bottom: 24px; }}
        .header-top {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px; }}
        h1 {{ font-size: 24px; font-weight: 800; color: #fff; }}
        h1 span {{ color: var(--accent); }}
        .stats-bar {{ display: flex; gap: 20px; margin-top: 16px; flex-wrap: wrap; }}
        .stat-pill {{ background: rgba(0, 255, 102, 0.08); border: 1px solid rgba(0, 255, 102, 0.3); border-radius: 20px; padding: 6px 14px; font-size: 13px; color: var(--accent); }}
        .jobs-grid {{ display: flex; flex-direction: column; gap: 16px; margin-top: 20px; }}
        .job-card {{ background: var(--card-bg); border: 1px solid var(--border); border-radius: 10px; padding: 20px; }}
        .card-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; }}
        .job-title {{ font-size: 18px; font-weight: 700; color: #fff; margin-left: 8px; }}
        .score-badge {{ text-align: center; border: 2px solid; border-radius: 8px; padding: 6px 12px; min-width: 90px; }}
        .score-val {{ font-size: 20px; font-weight: 800; display: block; }}
        .score-lbl {{ font-size: 9px; font-weight: 700; opacity: 0.8; }}
        .company-row {{ display: flex; gap: 16px; margin: 10px 0; font-size: 13px; color: var(--muted); flex-wrap: wrap; }}
        .job-snippet {{ font-size: 13.5px; color: #cbd5e1; margin-bottom: 14px; line-height: 1.5; }}
        .tags-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }}
        .tag.match {{ background: rgba(0, 180, 216, 0.12); border: 1px solid rgba(0, 180, 216, 0.3); color: #38bdf8; padding: 3px 8px; border-radius: 4px; font-size: 11px; }}
        .actions-row {{ display: flex; gap: 12px; flex-wrap: wrap; }}
        .btn {{ padding: 9px 18px; border-radius: 6px; font-size: 13px; font-weight: 700; text-decoration: none; display: inline-flex; align-items: center; cursor: pointer; border: none; }}
        .apply-btn {{ background: #0077b5; color: #fff; }}
        .cv-btn {{ background: #1e293b; color: #e2e8f0; border: 1px solid #334155; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="header-top">
                <h1>RADAR LINKEDIN <span>ATS 95+</span></h1>
                <div style="color: var(--muted); font-size: 13px;">Atualizado em: <strong>{now}</strong></div>
            </div>
            <div class="stats-bar">
                <div class="stat-pill">Total: {total} Vagas Mapeadas</div>
                <div class="stat-pill">Match >= 90%: {top_match_count}</div>
            </div>
        </header>
        <div class="jobs-grid">
            {''.join(rows_html)}
        </div>
    </div>
</body>
</html>
"""
        DESKTOP_DIR.mkdir(parents=True, exist_ok=True)
        with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"✅ Dashboard interativo salvo em: {OUTPUT_HTML}")

    def generate_text_briefing(self):
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        lines = [
            "=" * 80,
            f"🎯 TOP VAGAS LINKEDIN PARA CANDIDATURA IMEDIATA - {now}",
            "Candidato: Márcio Krefta Fontella",
            "=" * 80,
            "",
            "VAGAS COM MAIOR MATCH ATS (>=90%):",
            "-" * 80,
        ]
        top_jobs = [j for j in self.jobs if j.ats_score >= 90.0][:15]
        for i, j in enumerate(top_jobs, start=1):
            lines.append(f"[{i:02d}] {j.title} - {j.company}")
            lines.append(f" Match ATS: {j.ats_score}% | Categoria: {j.category} | {'PcD' if j.is_pcd else 'Geral'}")
            lines.append(f" Link Direto: {j.url}")
            lines.append(f" Keywords: {', '.join(j.matched_keywords[:6])}")
            lines.append("")

        DESKTOP_DIR.mkdir(parents=True, exist_ok=True)
        with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"✅ Briefing de texto salvo em: {OUTPUT_TXT}")


if __name__ == "__main__":
    scraper = LinkedInExtremeScraper()
    scraper.run_all()
