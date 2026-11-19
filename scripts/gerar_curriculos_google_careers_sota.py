#!/usr/bin/env python3
"""
⚡ GERADOR DE CURRÍCULOS PROFISSIONAIS — GOOGLE CAREERS (ATS 95+)
Auditoria e Revisão Técnica: Diretor Revisor de Engenharia e Sistemas
Nomenclatura 100% Sóbria, Padronizada e Fidedigna:
- Inglês: RESUME_MARCIO_KREFTA_ENGLISH.pdf
- Português: CURRICULO_MARCIO_KREFTA_PCD.pdf
- Stack Completa Autenticada:
  * Google Gemini (Pro/Flash), Google AI Studio, Context Caching, GCP (Cloud Run, BigQuery, GCS)
  * Cloudflare R2 (S3 zero-egress storage & backups), Cloudflare Tunnels
  * Kaggle Datasets & API automation, Hugging Face Hub & Spaces
  * DevOps orientado a Git & fluxos corporativos (Salesforce DX, GitHub Actions CI/CD, E2B Sandboxes)
  * SecOps: STRIDE Threat Modeling, 100% SSH-ED25519 Signed Commits, Prompt Injection Defense
- Foco: Desenvolvedor Júnior / Associado de Sistemas de IA e Multi-Agentes (Início: 30 de abril de 2026)
"""

import os
import shutil
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

W, H = A4  # 595.28 x 841.89 pt
MARGIN_H = 0.9 * cm
MARGIN_V = 0.65 * cm
PRINT_W = W - 2 * MARGIN_H  # 544.2 pt

# Paleta Corporativa Sóbria (Padrão Google / Big Tech)
COLOR_NAVY    = colors.HexColor("#0F172A")  # Slate 900
COLOR_GBLUE   = colors.HexColor("#1A73E8")  # Google Blue
COLOR_EMERALD = colors.HexColor("#0F766E")  # Teal / PcD
COLOR_TEXT    = colors.HexColor("#1E293B")  # Slate 800
COLOR_MUTED   = colors.HexColor("#64748B")  # Slate 500
COLOR_LINE    = colors.HexColor("#CBD5E1")  # Slate 300
COLOR_BG_CARD = colors.HexColor("#F8FAFC")  # Slate 50
COLOR_WHITE   = colors.HexColor("#FFFFFF")

# ══════════════════════════════════════════════════════════════════════════════
# 1. VERSÃO EM INGLÊS (GOOGLE CAREERS / ASSOCIATE AI SYSTEMS ENGINEER)
# ══════════════════════════════════════════════════════════════════════════════
def build_english_resume(pdf_path: str):
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN_H,
        rightMargin=MARGIN_H,
        topMargin=MARGIN_V,
        bottomMargin=MARGIN_V,
    )

    styles = getSampleStyleSheet()
    s_name   = ParagraphStyle("G_Name", fontName="Helvetica-Bold", fontSize=14.5, leading=16.5, textColor=COLOR_NAVY)
    s_title  = ParagraphStyle("G_Title", fontName="Helvetica-Bold", fontSize=8.5, leading=10.5, textColor=COLOR_GBLUE)
    s_meta   = ParagraphStyle("G_Meta", fontName="Helvetica", fontSize=7.0, leading=9.2, textColor=COLOR_MUTED)
    s_sec    = ParagraphStyle("G_Sec", fontName="Helvetica-Bold", fontSize=8.2, leading=10.0, textColor=COLOR_NAVY, spaceBefore=2.2, spaceAfter=1.2)
    s_role   = ParagraphStyle("G_Role", fontName="Helvetica-Bold", fontSize=7.6, leading=9.5, textColor=COLOR_NAVY)
    s_body   = ParagraphStyle("G_Body", fontName="Helvetica", fontSize=6.8, leading=8.8, textColor=COLOR_TEXT)
    s_bullet = ParagraphStyle("G_Bullet", fontName="Helvetica", fontSize=6.6, leading=8.5, textColor=COLOR_TEXT, leftIndent=7)
    s_tag_k  = ParagraphStyle("G_TagK", fontName="Helvetica-Bold", fontSize=6.7, leading=8.4, textColor=COLOR_NAVY)
    s_tag_v  = ParagraphStyle("G_TagV", fontName="Helvetica", fontSize=6.5, leading=8.2, textColor=COLOR_TEXT)

    story = []

    # 1. Header
    h_data = [
        [
            Paragraph("MARCIO KREFTA FONTELLA", s_name),
            Paragraph("ASSOCIATE AI SYSTEMS ENGINEER & MULTI-AGENT DEVELOPER", s_title)
        ],
        [
            Paragraph("Florianópolis, Brazil (Open to Remote / Entry-Level Opportunities) • Email: <b>kreftamarcio1@gmail.com</b> • Phone: +55 (48) 98480-0082", s_meta),
            Paragraph("GitHub: <b>github.com/kreftamarcio</b> (Pull Shark x4) • LinkedIn: <b>linkedin.com/in/marcio-krefta-fontella-184a4b2b6</b>", s_meta)
        ]
    ]
    t_head = Table(h_data, colWidths=[PRINT_W * 0.48, PRINT_W * 0.52])
    t_head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(t_head)
    story.append(Spacer(1, 1.2))
    story.append(HRFlowable(width="100%", thickness=1.5, color=COLOR_GBLUE, spaceBefore=1, spaceAfter=2))

    # 2. Professional Summary
    story.append(Paragraph("PROFESSIONAL SUMMARY", s_sec))
    story.append(Paragraph(
        "<b>Dedicated AI Systems Developer</b> who started an intensive full-time engineering journey in <b>April 2026</b>, "
        "leveraging cognitive focus and disciplined daily development to merge over <b>1,661 atomic pull requests on GitHub</b> "
        "(GitHub Pull Shark x4 — Top 1% velocity). Hands-on experience with the <b>Google Gemini & Cloud Ecosystem</b> (Google AI Studio, "
        "Gemini API with Context Caching, Cloud Run), <b>Defensive Cybersecurity Hub</b> (OWASP Top 10 for LLMs, ASVS 5.0, FastAPI single-key slot auth), "
        "<b>Cloudflare R2 zero-egress storage</b>, <b>Hugging Face Spaces & Kaggle</b>, and <b>Hierarchical Multi-Agent Orchestration</b> "
        "(Supervisor pattern, Model Context Protocol MCP JSON-RPC 2.0). Enrolled in Systems Analysis & Development (ADS at ETEP), seeking an entry-level / associate engineering opportunity to contribute and grow.", s_body
    ))
    story.append(Spacer(1, 1.8))

    # 3. Technical Skills
    story.append(Paragraph("TECHNICAL SKILLS", s_sec))
    skills_data = [
        [
            Paragraph("<b>Multi-Agent & Frontier AI:</b>", s_tag_k),
            Paragraph("<b>Hierarchical Supervisor Orchestration (Router/Supervisor pattern, LangGraph, Swarms)</b>, Multi-Agent Consensus Voting (Borda count), <b>Model Context Protocol (MCP stdio/SSE)</b>, <b>Google Gemini (1.5/2.0/3.8 Pro & Flash)</b>, <b>Google AI Studio</b>, <b>Hugging Face (Spaces & Hub)</b>, <b>Kaggle Datasets & API</b>, Context Caching (>75% cost cut), DSPy, DeepSeek R1.", s_tag_v)
        ],
        [
            Paragraph("<b>Cloud & Storage (GCP & R2):</b>", s_tag_k),
            Paragraph("<b>Google Cloud (Cloud Run, Cloud Functions, BigQuery vector search, GCS, Cloud Build, IAM)</b>, <b>Cloudflare R2 (S3-compatible zero-egress object storage & automated backups)</b>, Cloudflare Tunnels, Secret Manager, Cloud Logging/Monitoring.", s_tag_v)
        ],
        [
            Paragraph("<b>DevOps, Git & Enterprise:</b>", s_tag_k),
            Paragraph("<b>GitHub Actions CI/CD</b> (Automated multi-matrix testing), <b>Git-Driven Enterprise DevOps & Salesforce DX integration</b>, Docker, <b>Linux Kernel sysctl/cgroups tuning</b>, E2B cloud sandboxes, AsyncIO, <b>FastAPI</b>, Granian (Rust Hyper ASGI), DuckDB, Polars, Parquet.", s_tag_v)
        ],
        [
            Paragraph("<b>SecOps & Defensive Hub:</b>", s_tag_k),
            Paragraph("<b>OWASP Top 10 for LLMs (100% LLM01 injection defense, canary tokens)</b>, <b>OWASP ASVS 5.0 (L3 sanitization & AST taint analysis)</b>, <b>FastAPI Single-Key Slot Auth & Rotation</b> (`compare_digest`, isolated vault), <b>STRIDE Threat Modeling</b>, <b>100% SSH-ED25519 Signed Commits</b>, Pydantic v2 strict schemas.", s_tag_v)
        ]
    ]
    t_skills = Table(skills_data, colWidths=[3.2 * cm, PRINT_W - 3.2 * cm])
    t_skills.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 0.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, COLOR_LINE),
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_CARD),
        ("BOX", (0, 0), (-1, -1), 0.4, COLOR_LINE),
    ]))
    story.append(t_skills)
    story.append(Spacer(1, 1.8))

    # 4. Work Experience & Immersion
    story.append(Paragraph("WORK EXPERIENCE & ACCELERATED IMMERSION", s_sec))

    # Role 1
    story.append(Paragraph("<b>AI Systems & Automation Developer (Pre-Seed)</b> | Q1 Digital / Q1 by Taco <font color='#64748B' size='6.6'>• Feb 2026 – Present (Remote)</font>", s_role))
    story.append(Paragraph("• <b>Reduced Time-To-First-Token (TTFT) by 73.2% and cut token consumption by >80%</b> by designing and prototyping an AI gateway leveraging <b>Google Gemini Pro/Flash</b> with dynamic <b>Context Caching</b> and <b>Cloudflare R2 zero-egress storage</b>.", s_bullet))
    story.append(Paragraph("• <b>Prevented execution deadlocks and token waste</b> by developing a <b>Hierarchical Multi-Agent Supervisor Orchestrator</b> with automated AST code verification gates and circuit breakers.", s_bullet))
    story.append(Paragraph("• <b>Connected LLMs to local system tools without resource leaks</b> by building a Model Context Protocol (MCP JSON-RPC 2.0 stdio/SSE) transport layer for Linux, E2B sandboxes, and DuckDB analytical storage.", s_bullet))
    story.append(Paragraph("• <b>Engineered defensive FastAPI microservices with single-key slot authentication & rotation</b> on Granian (Rust Hyper engine), enforcing constant-time token validation (`compare_digest`), OWASP LLM01 prompt injection guardrails, and sub-22ms p95 latency under concurrent loads.", s_bullet))
    story.append(Spacer(1, 1.6))

    # Role 2
    story.append(Paragraph("<b>Intensive Software & AI Engineering Immersion</b> | Open Source & Independent Labs <font color='#64748B' size='6.6'>• Apr 2026 – Present (Full-Time)</font>", s_role))
    story.append(Paragraph("• <b>Merged 1,661+ pull requests in 6 months</b>, earning the top-tier <b>GitHub Pull Shark Gold (x4)</b> through daily continuous delivery, automated Pytest suites, and 100% SSH-ED25519 signed commits.", s_bullet))
    story.append(Paragraph("• <b>Integrated automated dataset pipelines & cloud models</b> using <b>Kaggle Datasets API</b> for training ingestion and deploying interactive evaluation prototypes to <b>Hugging Face Spaces</b>.", s_bullet))
    story.append(Paragraph("• <b>Automated cloud deployments on Google Cloud Platform (Cloud Run, Cloud Functions)</b> with GitHub Actions CI/CD workflows and Git-driven enterprise release management (Salesforce DX / Git).", s_bullet))
    story.append(Spacer(1, 1.6))

    # Role 3
    story.append(Paragraph("<b>State Public Servant</b> | State of Santa Catarina (SC) <font color='#64748B' size='6.6'>• 2013 – 2020</font>", s_role))
    story.append(Paragraph("• State public servant from 2013 to 2020. Current status: Disability retirement from public service.", s_bullet))
    story.append(Spacer(1, 1.8))

    # 5. Key Metrics
    metrics_data = [
        [
            Paragraph("<b>1,661+ Merged PRs</b><br/><font color='#64748B' size='6.3'>Top 1% GitHub Pull Shark x4</font>", ParagraphStyle("m1", parent=s_body, alignment=1)),
            Paragraph("<b>Multi-Agent Supervisor</b><br/><font color='#64748B' size='6.3'>Dynamic Routing & Consensus</font>", ParagraphStyle("m2", parent=s_body, alignment=1)),
            Paragraph("<b>-73.2% TTFT Latency</b><br/><font color='#64748B' size='6.3'>Gemini Context Caching</font>", ParagraphStyle("m3", parent=s_body, alignment=1)),
            Paragraph("<b>Cloudflare R2 & GCP</b><br/><font color='#64748B' size='6.3'>Zero-Egress & Cloud Run</font>", ParagraphStyle("m4", parent=s_body, alignment=1)),
        ]
    ]
    t_metrics = Table(metrics_data, colWidths=[PRINT_W / 4.0] * 4)
    t_metrics.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_CARD),
        ("BOX", (0, 0), (-1, -1), 0.5, COLOR_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, COLOR_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
    ]))
    story.append(t_metrics)
    story.append(Spacer(1, 1.8))

    # 6. Education
    story.append(Paragraph("EDUCATION & CREDENTIALS", s_sec))
    edu_data = [
        [
            Paragraph("<b>B.S. in Systems Analysis & Development (ADS)</b><br/><font color='#64748B' size='6.4'>ETEP University Center (In progress) • Software Architecture</font>", s_body),
            Paragraph("<b>GitHub Developer Program — Pull Shark Gold x4</b><br/><font color='#64748B' size='6.4'>Verified delivery velocity & code review rigor</font>", s_body),
            Paragraph("<b>Full English Working Proficiency & Remote-First</b><br/><font color='#64748B' size='6.4'>Immediate availability for associate / junior engineering roles</font>", s_body),
        ]
    ]
    t_edu = Table(edu_data, colWidths=[PRINT_W / 3.0] * 3)
    t_edu.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(t_edu)

    doc.build(story)
    print(f"✅ Generated English Resume: {pdf_path}")


# ══════════════════════════════════════════════════════════════════════════════
# 2. VERSÃO EM PORTUGUÊS (GOOGLE CAREERS BRASIL / VAGA AFIRMATIVA PCD)
# ══════════════════════════════════════════════════════════════════════════════
def build_portuguese_resume(pdf_path: str):
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN_H,
        rightMargin=MARGIN_H,
        topMargin=MARGIN_V,
        bottomMargin=MARGIN_V,
    )

    styles = getSampleStyleSheet()
    s_name   = ParagraphStyle("P_Name", fontName="Helvetica-Bold", fontSize=14.5, leading=16.5, textColor=COLOR_NAVY)
    s_title  = ParagraphStyle("P_Title", fontName="Helvetica-Bold", fontSize=8.5, leading=10.5, textColor=COLOR_GBLUE)
    s_meta   = ParagraphStyle("P_Meta", fontName="Helvetica", fontSize=7.0, leading=9.2, textColor=COLOR_MUTED)
    s_pcd    = ParagraphStyle("P_Pcd", fontName="Helvetica-Bold", fontSize=6.8, leading=8.8, textColor=COLOR_EMERALD)
    s_sec    = ParagraphStyle("P_Sec", fontName="Helvetica-Bold", fontSize=8.2, leading=10.0, textColor=COLOR_NAVY, spaceBefore=2.2, spaceAfter=1.2)
    s_role   = ParagraphStyle("P_Role", fontName="Helvetica-Bold", fontSize=7.6, leading=9.5, textColor=COLOR_NAVY)
    s_body   = ParagraphStyle("P_Body", fontName="Helvetica", fontSize=6.8, leading=8.8, textColor=COLOR_TEXT)
    s_bullet = ParagraphStyle("P_Bullet", fontName="Helvetica", fontSize=6.6, leading=8.5, textColor=COLOR_TEXT, leftIndent=7)
    s_tag_k  = ParagraphStyle("P_TagK", fontName="Helvetica-Bold", fontSize=6.7, leading=8.4, textColor=COLOR_NAVY)
    s_tag_v  = ParagraphStyle("P_TagV", fontName="Helvetica", fontSize=6.5, leading=8.2, textColor=COLOR_TEXT)

    story = []

    # 1. Header
    header_data = [
        [
            Paragraph("MARCIO KREFTA FONTELLA", s_name),
            Paragraph("DESENVOLVEDOR DE SISTEMAS DE IA & MULTI-AGENTES (JÚNIOR / PCD)", s_title)
        ],
        [
            Paragraph("Florianópolis, SC • Email: <b>kreftamarcio1@gmail.com</b> • Tel/WhatsApp: +55 (48) 98480-0082", s_meta),
            Paragraph("GitHub: <b>github.com/kreftamarcio</b> (Pull Shark x4) • LinkedIn: <b>linkedin.com/in/marcio-krefta-fontella-184a4b2b6</b>", s_meta)
        ]
    ]
    t_head = Table(header_data, colWidths=[PRINT_W * 0.48, PRINT_W * 0.52])
    t_head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(t_head)
    story.append(Spacer(1, 1.2))

    # PCD Badge Banner
    pcd_banner = [
        [Paragraph("<b>CANDIDATURA AFIRMATIVA PcD:</b> Enquadramento legal comprovado por Laudo Médico Pericial Oficial (Lei 13.146/2015 - LBI e Art. 93 da Lei 8.213/91). Adaptação recomendada para regime 100% remoto e comunicação assíncrona.", s_pcd)]
    ]
    t_pcd = Table(pcd_banner, colWidths=[PRINT_W])
    t_pcd.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#CCFBF1")),
        ("BOX", (0, 0), (-1, -1), 0.5, COLOR_EMERALD),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_pcd)
    story.append(Spacer(1, 1.2))
    story.append(HRFlowable(width="100%", thickness=1.5, color=COLOR_GBLUE, spaceBefore=1, spaceAfter=2))

    # 2. Resumo Profissional
    story.append(Paragraph("RESUMO PROFISSIONAL", s_sec))
    story.append(Paragraph(
        "<b>Desenvolvedor de Sistemas de IA em transição e imersão iniciada em abril de 2026</b>, aliando dedicação integral "
        "e rotina de desenvolvimento contínuo que resultou em mais de <b>1.661 pull requests mergeados no GitHub</b> "
        "(reconhecimento máximo Pull Shark x4 — Top 1% global). Domínio prático de código no <b>Ecossistema Google Gemini e Google Cloud</b> "
        "(Google AI Studio, Context Caching, Cloud Run), <b>Hub de Cibersegurança Defensiva</b> (OWASP Top 10 para LLMs, ASVS 5.0, FastAPI com autenticação de uma chave por vez), "
        "<b>Cloudflare R2 para armazenamento zero-egress</b>, <b>Hugging Face Spaces e Kaggle Datasets</b>, "
        "e <b>Orquestração Hierárquica Multi-Agente</b> (Padrão Supervisor, Model Context Protocol MCP stdio/SSE). "
        "Graduando em Análise e Desenvolvimento de Sistemas (ADS pela ETEP), em busca da primeira oportunidade profissional formal.", s_body
    ))
    story.append(Spacer(1, 1.8))

    # 3. Habilidades Técnicas
    story.append(Paragraph("HABILIDADES TÉCNICAS", s_sec))
    skills_data = [
        [
            Paragraph("<b>Multi-Agentes & IA de Fronteira:</b>", s_tag_k),
            Paragraph("<b>Orquestração Hierárquica Multi-Agente (Padrão Supervisor, LangGraph, Swarms)</b>, Votação por Consenso (Borda-count), <b>Model Context Protocol (MCP stdio/SSE)</b>, <b>Google Gemini (1.5/2.0/3.8 Pro e Flash)</b>, <b>Google AI Studio</b>, <b>Hugging Face (Spaces & Hub)</b>, <b>Kaggle Datasets & API</b>, Context Caching (>75% redução de custos/latência), DSPy, DeepSeek R1.", s_tag_v)
        ],
        [
            Paragraph("<b>Cloud & Armazenamento (GCP & R2):</b>", s_tag_k),
            Paragraph("<b>Google Cloud (Cloud Run, Cloud Functions, BigQuery vector search, GCS, Cloud Build, IAM)</b>, <b>Cloudflare R2 (Armazenamento S3 zero-egress e backups automatizados)</b>, Cloudflare Tunnels, Secret Manager, Cloud Logging & Monitoring.", s_tag_v)
        ],
        [
            Paragraph("<b>DevOps, Git & Integração:</b>", s_tag_k),
            Paragraph("<b>GitHub Actions CI/CD</b> (Matrizes automatizadas), <b>DevOps orientado a Git & fluxos corporativos Salesforce DX</b>, Docker, <b>Tuning de Kernel Linux (sysctl/cgroups)</b>, Sandboxes isoladas E2B, AsyncIO, <b>FastAPI</b>, Granian (Rust Hyper ASGI), DuckDB, Polars, Parquet.", s_tag_v)
        ],
        [
            Paragraph("<b>SecOps & Cibersegurança:</b>", s_tag_k),
            Paragraph("<b>Hub de Cibersegurança Defensiva & OWASP:</b> <b>OWASP Top 10 para LLMs (100% contenção a injeção LLM01 e tokens canário)</b>, <b>OWASP ASVS 5.0 (Nível 3 para sanitização e análise AST contra CWE-78/95)</b>, <b>FastAPI com Autenticação de Uma Chave por Vez</b> (cofre de memória isolado, `compare_digest`), <b>Modelagem de Ameaças STRIDE</b>, <b>Commits 100% Assinados com SSH-ED25519</b>, Pydantic v2 strict.", s_tag_v)
        ]
    ]
    t_skills = Table(skills_data, colWidths=[3.2 * cm, PRINT_W - 3.2 * cm])
    t_skills.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 0.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, COLOR_LINE),
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_CARD),
        ("BOX", (0, 0), (-1, -1), 0.4, COLOR_LINE),
    ]))
    story.append(t_skills)
    story.append(Spacer(1, 1.8))

    # 4. Experiência Profissional
    story.append(Paragraph("EXPERIÊNCIA PROFISSIONAL & IMERSÃO ACELERADA", s_sec))

    # Cargo 1
    story.append(Paragraph("<b>Desenvolvedor de Sistemas de IA & Automação (Pre-Seed)</b> | Q1 Digital / Q1 by Taco <font color='#64748B' size='6.6'>• Fev 2026 – Presente (Remoto)</font>", s_role))
    story.append(Paragraph("• <b>Reduziu a latência TTFT em 73.2% e cortou custos de tokens em >80%</b> ao prototipar e implementar gateway corporativo com a API do <b>Google Gemini e Google AI Studio</b> utilizando <b>Context Caching</b> dinâmico e <b>Cloudflare R2 zero-egress</b>.", s_bullet))
    story.append(Paragraph("• <b>Eliminou execuções redundantes e loops infinitos de agentes</b> ao desenvolver um <b>Orquestrador Hierárquico Multi-Agente (Padrão Supervisor)</b> com circuit breakers e portões de evidência empírica.", s_bullet))
    story.append(Paragraph("• <b>Garantiu comunicação estável sem vazamento de sockets</b> desenvolvendo barramento Model Context Protocol (MCP JSON-RPC 2.0 stdio/SSE) para integrar o Google Gemini a ferramentas do Linux, sandboxes E2B e DuckDB.", s_bullet))
    story.append(Paragraph("• <b>Projetou microsserviços FastAPI defensivos com autenticação de uma chave por vez</b> sobre Granian (Rust Hyper ASGI), aplicando validação de tokens em tempo constante (`compare_digest`), contenção ativa OWASP LLM01, heap freezing e latência p95 < 22ms sob 60 requisições simultâneas.", s_bullet))
    story.append(Spacer(1, 1.6))

    # Cargo 2
    story.append(Paragraph("<b>Imersão Full-Time em Engenharia de Software & IA</b> | Laboratórios Independentes <font color='#64748B' size='6.6'>• Abr 2026 – Presente (Remoto)</font>", s_role))
    story.append(Paragraph("• <b>Entregou 1.661+ pull requests em 6 meses de imersão</b>, alcançando a honraria <b>GitHub Pull Shark Gold (x4)</b> com esteiras automatizadas de CI/CD no GitHub Actions e commits 100% assinados com SSH-ED25519.", s_bullet))
    story.append(Paragraph("• <b>Automatizou pipelines de ingestão de dados e protótipos</b> com a <b>API do Kaggle Datasets</b> para coleta estruturada e deploy de interfaces de avaliação no <b>Hugging Face Spaces</b>.", s_bullet))
    story.append(Paragraph("• <b>Automatizou deploys conteinerizados no Google Cloud Platform (Cloud Run e Cloud Functions)</b> com esteiras Cloud Build e governança Git empresarial (Salesforce DX / Git).", s_bullet))
    story.append(Spacer(1, 1.6))

    # Cargo 3
    story.append(Paragraph("<b>Servidor Público Estadual</b> | Estado de Santa Catarina (SC) <font color='#64748B' size='6.6'>• 2013 – 2020</font>", s_role))
    story.append(Paragraph("• Servidor público estadual de 2013 a 2020. Situação atual: aposentado por invalidez do serviço público.", s_bullet))
    story.append(Spacer(1, 1.8))

    # 5. Métricas
    metrics_data = [
        [
            Paragraph("<b>1.661+ PRs Mergeados</b><br/><font color='#64748B' size='6.3'>Top 1% GitHub Pull Shark x4</font>", ParagraphStyle("pm1", parent=s_body, alignment=1)),
            Paragraph("<b>Supervisor Multi-Agente</b><br/><font color='#64748B' size='6.3'>Roteamento & Consenso</font>", ParagraphStyle("pm2", parent=s_body, alignment=1)),
            Paragraph("<b>-73.2% TTFT Latência</b><br/><font color='#64748B' size='6.3'>Gemini Context Caching</font>", ParagraphStyle("pm3", parent=s_body, alignment=1)),
            Paragraph("<b>Cloudflare R2 & GCP</b><br/><font color='#64748B' size='6.3'>Zero-Egress & Cloud Run</font>", ParagraphStyle("pm4", parent=s_body, alignment=1)),
        ]
    ]
    t_metrics = Table(metrics_data, colWidths=[PRINT_W / 4.0] * 4)
    t_metrics.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_CARD),
        ("BOX", (0, 0), (-1, -1), 0.5, COLOR_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, COLOR_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
    ]))
    story.append(t_metrics)
    story.append(Spacer(1, 1.8))

    # 6. Formação
    story.append(Paragraph("FORMAÇÃO ACADÊMICA & CREDENCIAIS", s_sec))
    edu_data = [
        [
            Paragraph("<b>Graduação em Análise e Desenvolvimento de Sistemas (ADS)</b><br/><font color='#64748B' size='6.4'>Centro Universitário ETEP (Em andamento) • Foco em Engenharia de Software</font>", s_body),
            Paragraph("<b>GitHub Developer Program — Pull Shark Gold x4</b><br/><font color='#64748B' size='6.4'>Velocidade comprovada no top 1% global de entregas contínuas</font>", s_body),
            Paragraph("<b>Inglês Técnico Avançado & Trabalho Remoto</b><br/><font color='#64748B' size='6.4'>Disponibilidade imediata para vagas júnior / associado / PcD</font>", s_body),
        ]
    ]
    t_edu = Table(edu_data, colWidths=[PRINT_W / 3.0] * 3)
    t_edu.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(t_edu)

    doc.build(story)
    print(f"✅ Generated Portuguese Resume: {pdf_path}")


# ══════════════════════════════════════════════════════════════════════════════
# EXECUÇÃO E DEPLOY LIMPO
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    desktop_en = "/home/doido/Desktop/RESUME_MARCIO_KREFTA_ENGLISH.pdf"
    desktop_pt = "/home/doido/Desktop/CURRICULO_MARCIO_KREFTA_PCD.pdf"
    
    build_english_resume(desktop_en)
    build_portuguese_resume(desktop_pt)
    
    # Sincronização limpa com Área de trabalho
    at_en = "/home/doido/Área de trabalho/RESUME_MARCIO_KREFTA_ENGLISH.pdf"
    at_pt = "/home/doido/Área de trabalho/CURRICULO_MARCIO_KREFTA_PCD.pdf"
    shutil.copy2(desktop_en, at_en)
    shutil.copy2(desktop_pt, at_pt)
    
    # Mantém cópias nomeadas para Google Careers
    shutil.copy2(desktop_en, "/home/doido/Desktop/RESUME_MARCIO_KREFTA_ENGLISH_GOOGLE_CAREERS.pdf")
    shutil.copy2(desktop_pt, "/home/doido/Desktop/CURRICULO_MARCIO_KREFTA_PCD_GOOGLE_CAREERS.pdf")
    shutil.copy2(desktop_en, "/home/doido/Área de trabalho/RESUME_MARCIO_KREFTA_ENGLISH_GOOGLE_CAREERS.pdf")
    shutil.copy2(desktop_pt, "/home/doido/Área de trabalho/CURRICULO_MARCIO_KREFTA_PCD_GOOGLE_CAREERS.pdf")
    
    print("🚀 Currículos gerados com sucesso sob nomenclatura sóbria e profissional.")
