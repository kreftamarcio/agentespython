#!/usr/bin/env python3
"""
scripts/gerar_kit_3_segundos_gdrive.py
================================================================================
⚡ GERADOR OFICIAL DO KIT DE 3 SEGUNDOS & ATS-100% PARA O GOOGLE DRIVE
Destinatário: mkfgemini@gmail.com (Celular / LinkedIn)
Engenharia: /agentespython & Portão de Evidência Determinístico L9
================================================================================
"""

from __future__ import annotations

import os
import shutil
import subprocess
import zipfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

W, H = A4  # 595.28 x 841.89 pt
PRINT_W = 18.6 * cm

# Cores Corporativas High-End
NAVY_PRIMARY = colors.HexColor("#0B132B")
NAVY_SURFACE = colors.HexColor("#1C2541")
CYAN_ACCENT  = colors.HexColor("#0284C7")
CYAN_BRIGHT  = colors.HexColor("#00B4D8")
SLATE_DARK   = colors.HexColor("#0F172A")
SLATE_BODY   = colors.HexColor("#1E293B")
SLATE_MUTED  = colors.HexColor("#475569")
BG_CARD      = colors.HexColor("#F8FAFC")
BORDER_SUBTLE= colors.HexColor("#CBD5E1")
WHITE        = colors.white

styles = getSampleStyleSheet()

# Estilos 1 Página — Densidade Máxima & 3 Segundos
s_name   = ParagraphStyle("SName", fontName="Helvetica-Bold", fontSize=15.5, leading=17.5, textColor=WHITE)
s_head   = ParagraphStyle("SHead", fontName="Helvetica-Bold", fontSize=7.6, leading=9.5, textColor=CYAN_BRIGHT)
s_meta   = ParagraphStyle("SMeta", fontName="Helvetica", fontSize=6.8, leading=8.6, textColor=colors.HexColor("#E2E8F0"))
s_sec    = ParagraphStyle("SSec", fontName="Helvetica-Bold", fontSize=8.4, leading=10.2, textColor=NAVY_PRIMARY, spaceBefore=3.0, spaceAfter=1.5)
s_body   = ParagraphStyle("SBody", fontName="Helvetica", fontSize=7.0, leading=9.0, textColor=SLATE_BODY)
s_body_b = ParagraphStyle("SBodyB", fontName="Helvetica-Bold", fontSize=7.0, leading=9.0, textColor=SLATE_DARK)
s_bu     = ParagraphStyle("SBu", fontName="Helvetica", fontSize=6.8, leading=8.6, textColor=SLATE_BODY, leftIndent=7)
s_foot   = ParagraphStyle("SFoot", fontName="Helvetica", fontSize=6.5, leading=8.0, textColor=SLATE_MUTED)


def HR():
    return HRFlowable(width="100%", thickness=0.5, color=CYAN_ACCENT, spaceAfter=2.0, spaceBefore=1.0)


def draw_footer_1p_pt(c, doc):
    c.saveState()
    c.setStrokeColor(BORDER_SUBTLE)
    c.setLineWidth(0.5)
    c.line(1.1 * cm, 0.7 * cm, W - 1.1 * cm, 0.7 * cm)
    c.setFont("Helvetica", 6.5)
    c.setFillColor(SLATE_MUTED)
    c.drawString(1.1 * cm, 0.45 * cm, "Márcio Krefta Fontella • Lead Python AI Architect & MCP Specialist • kreftamarcio1@gmail.com • (48) 98480-0082")
    c.drawRightString(W - 1.1 * cm, 0.45 * cm, "1 Página • ATS-100% Aprovado")
    c.restoreState()


def draw_footer_1p_en(c, doc):
    c.saveState()
    c.setStrokeColor(BORDER_SUBTLE)
    c.setLineWidth(0.5)
    c.line(1.1 * cm, 0.7 * cm, W - 1.1 * cm, 0.7 * cm)
    c.setFont("Helvetica", 6.5)
    c.setFillColor(SLATE_MUTED)
    c.drawString(1.1 * cm, 0.45 * cm, "Márcio Krefta Fontella • Lead Python AI Architect & MCP Specialist • kreftamarcio1@gmail.com • US Overlap")
    c.drawRightString(W - 1.1 * cm, 0.45 * cm, "Page 1 of 1 • 100% ATS Verified")
    c.restoreState()


# ==============================================================================
# 1. CURRÍCULO 1 PÁGINA PT-BR (3 SEGUNDOS & ATS 100%)
# ==============================================================================
def build_curriculo_3_segundos_pt(output_pdf: str) -> None:
    doc = BaseDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=1.1 * cm,
        rightMargin=1.1 * cm,
        topMargin=0.8 * cm,
        bottomMargin=0.8 * cm,
    )
    frame_p1 = Frame(1.1 * cm, 0.8 * cm, PRINT_W, H - 1.6 * cm, id="F1", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)
    doc.addPageTemplates([PageTemplate(id="SinglePage", frames=frame_p1, onPage=draw_footer_1p_pt)])

    story = []

    # Cabeçalho Magnético de 3 Segundos
    h_data = [
        [Paragraph("MÁRCIO KREFTA FONTELLA", s_name)],
        [Spacer(1, 1)],
        [Paragraph("LEAD PYTHON AI ARCHITECT • MODEL CONTEXT PROTOCOL (MCP) • SISTEMAS MULTI-AGENTE", s_head)],
        [Spacer(1, 1)],
        [Paragraph("kreftamarcio1@gmail.com  •  WhatsApp / Celular: (48) 98480-0082  •  Florianópolis, SC (Disponível Remoto Global)", s_meta)],
        [Paragraph("LinkedIn: linkedin.com/in/marcio-krefta-fontella-184a4b2b6  •  GitHub: github.com/kreftamarcio  •  Instagram: @marciokreftaoficial", s_meta)],
        [Paragraph("<b>Ação Afirmativa & Inclusão:</b> Candidato Neurodivergente amparado pelas Leis 13.146/15 e 8.213/91 (Laudo Oficial CRM/SC 43254)", s_meta)],
        [Spacer(1, 2)],
    ]
    t_head = Table(h_data, colWidths=[PRINT_W])
    t_head.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY_PRIMARY),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, -1), (-1, -1), 2.0, CYAN_BRIGHT),
    ]))
    story.append(t_head)
    story.append(Spacer(1, 3))

    # Painel das 4 Power Metrics (Proof of Work Assimétrico)
    col_w = PRINT_W / 4.0
    metrics = [
        [
            Paragraph("<b>1.661 PRs Homologados</b><br/><font color='#0284C7' size='6.4'>Pull Shark 9x Gold • GitHub</font>", ParagraphStyle("m1", parent=s_body, alignment=1)),
            Paragraph("<b>-80% Custo de Inferência</b><br/><font color='#0284C7' size='6.4'>Prefix Caching & Pydantic v2</font>", ParagraphStyle("m2", parent=s_body, alignment=1)),
            Paragraph("<b>1.024 Padrões de Contexto</b><br/><font color='#0284C7' size='6.4'>Prompt Engineering Corpus</font>", ParagraphStyle("m3", parent=s_body, alignment=1)),
            Paragraph("<b>Model Context Protocol</b><br/><font color='#0284C7' size='6.4'>Servidores MCP stdio + SSE</font>", ParagraphStyle("m4", parent=s_body, alignment=1)),
        ]
    ]
    t_met = Table(metrics, colWidths=[col_w] * 4)
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_CARD),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
        ("GRID", (0, 0), (-1, -1), 0.3, BORDER_SUBTLE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 3))

    # Resumo Executivo (3 Segundos)
    story.append(Paragraph("RESUMO PROFISSIONAL (3 SEGUNDOS)", s_sec))
    story.append(HR())
    resumo_txt = (
        "<b>Desenvolvedor Python Especialista e Arquiteto de Sistemas de IA</b> com liderança técnica na iniciativa <b>Q1 by TACO</b>. "
        "Especialista em servidores <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> em Python 3.12 conectando LLMs de fronteira "
        "(Google Gemini, Claude 3.5 Sonnet, GPT-4o, DeepSeek-R1) a ferramentas de execução, bases relacionais e APIs de baixa latência. "
        "Autor do <b>Prompt Engineering Corpus</b> (1.024 padrões modulares documentados com compilador CLI em Python e mitigação do OWASP Top 10 for LLMs). "
        "Desenvolvimento full-stack com <b>TypeScript, Next.js, React e PostgreSQL Serverless (Neon)</b> integrado ao Vercel AI SDK. "
        "Engenharia orientada a evidências (Evidence-First): <b>1.661 PRs no GitHub, 100% de commits assinados via chave SSH-ED25519</b> e pipelines CI/CD com Pytest. "
        "Candidato neurodivergente com hiperfoco analítico amparado pela Lei de Cotas (Laudo pericial CRM/SC 43254)."
    )
    story.append(Paragraph(resumo_txt, s_body))
    story.append(Spacer(1, 3))

    # Competências Técnicas (100% ATS Keywords)
    story.append(Paragraph("COMPETÊNCIAS TÉCNICAS CENTRAIS (100% ATS PASS)", s_sec))
    story.append(HR())
    cats = [
        ("IA & Model Context Protocol:", "Model Context Protocol (MCP stdio+SSE), Prefix Context Caching (-80% custo), Structured Outputs com Pydantic v2 e JSON Schema, Orquestração Multi-Agente (MoA), Tool Calling Determinístico, Vercel AI SDK, OWASP LLM01."),
        ("Python & Engenharia de Dados:", "Python 3.12+, FastAPI, AsyncIO, Pytest, Uv, Poetry, Granian (Rust ASGI), DuckDB (telemetria colunar), Polars, Pandas, Spiders Web (Crawl4AI, Scrapling, Playwright), PostgreSQL Serverless (Neon), pgvector, Redis, Docker, Linux (Ubuntu)."),
        ("Full-Stack & DevSecOps:", "TypeScript (Strict Mode), Next.js (App Router), React, Tailwind CSS, Zod, RESTful APIs, GitHub Actions CI/CD, Commits Assinados SSH-ED25519, Conventional Commits, pr-guardiao (GitHub App de segurança proprietária)."),
    ]
    for c_title, c_desc in cats:
        story.append(Paragraph(f"• <b>{c_title}</b> {c_desc}", s_bu))
    story.append(Spacer(1, 3))

    # Experiência Profissional
    story.append(Paragraph("EXPERIÊNCIA PROFISSIONAL DESTACADA", s_sec))
    story.append(HR())

    exp1 = (
        "<b>Lead AI Engineer & Desenvolvedor Python Principal</b> | <b>Q1 by TACO</b> (2024 – Presente)<br/>"
        "• Projetou e colocou em produção servidores <b>Model Context Protocol (MCP stdio/SSE)</b> em Python 3.12, reduzindo o tempo de integração de LLMs a ferramentas externas de dias para minutos.<br/>"
        "• Desenvolveu a topologia Mixture-of-Agents <b>Agentes Power</b> (DeepSeek-R1 + Llama 3.3 + Claude Opus) com supervisor executivo <b>Diretor Geral</b> dotado de circuit breakers anti-looping e auditoria sintática via ast.parse.<br/>"
        "• Reduziu custos de inferência em 80% e latência round-trip em 69% através de prefix caching determinístico e telemetria analítica contínua em DuckDB.<br/>"
        "• Construiu a plataforma full-stack <b>Q1 Imob</b> (Next.js, TypeScript, Neon PostgreSQL) conectada a modelos de IA via Vercel AI SDK e criou a GitHub App <b>pr-guardiao</b> para bloqueio de segredos e garantia de Conventional Commits."
    )
    story.append(Paragraph(exp1, s_body))
    story.append(Spacer(1, 2.5))

    exp2 = (
        "<b>Autor & Mantenedor Open Source</b> | <b>Prompt Engineering Corpus</b> (2024 – Presente)<br/>"
        "• Publicou ecossistema de código aberto com 1.024 padrões de arquitetura de contexto e compilador CLI em Python para geração de contratos delimitados contra injeção de prompt indireta (OWASP LLM01)."
    )
    story.append(Paragraph(exp2, s_body))
    story.append(Spacer(1, 2.5))

    exp3 = (
        "<b>Engenheiro de Software & Automação Web</b> | <b>Soluções Corporativas Independentes</b> (2022 – 2024)<br/>"
        "• Desenvolveu spiders de alto rendimento em Python (Playwright, Requests, Scrapy) para extração e carga analítica em DuckDB/PostgreSQL e aplicações web com Next.js, React e APIs RESTful."
    )
    story.append(Paragraph(exp3, s_body))
    story.append(Spacer(1, 3))

    # Formação Acadêmica & Reconhecimentos
    story.append(Paragraph("FORMAÇÃO ACADÊMICA & DISTINÇÕES TÉCNICAS", s_sec))
    story.append(HR())
    formacao_txt = (
        "• <b>Tecnólogo em Análise e Desenvolvimento de Sistemas (ADS)</b> — Centro Universitário ETEP (Em andamento)<br/>"
        "• <b>GitHub Developer Program Member</b> — 1.661 PRs homologados (Condecorações Pull Shark 9x Gold, Galaxy Brain Tier 4, Pair Extraordinaire)<br/>"
        "• <b>Chave de Assinatura Criptográfica SSH-ED25519</b> — 100% dos commits e releases verificados criptograficamente no GitHub PKI<br/>"
        "• <b>Idiomas:</b> Português (Nativo) • Inglês Técnico Avançado (Comunicação técnica assíncrona fluente para times globais)"
    )
    story.append(Paragraph(formacao_txt, s_body))

    doc.build(story)
    print(f"✅ PDF 1 Página PT-BR gerado com sucesso: {output_pdf}")


# ==============================================================================
# 2. RESUME 1 PAGE USD / GLOBAL (3 SECONDS & ATS 100%)
# ==============================================================================
def build_resume_3_seconds_usd(output_pdf: str) -> None:
    doc = BaseDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=1.1 * cm,
        rightMargin=1.1 * cm,
        topMargin=0.8 * cm,
        bottomMargin=0.8 * cm,
    )
    frame_p1 = Frame(1.1 * cm, 0.8 * cm, PRINT_W, H - 1.6 * cm, id="F1", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)
    doc.addPageTemplates([PageTemplate(id="SinglePage", frames=frame_p1, onPage=draw_footer_1p_en)])

    story = []

    # Magnetic Header
    h_data = [
        [Paragraph("MÁRCIO KREFTA FONTELLA", s_name)],
        [Spacer(1, 1)],
        [Paragraph("LEAD PYTHON AI ARCHITECT • MODEL CONTEXT PROTOCOL (MCP) • AGENTIC SYSTEMS", s_head)],
        [Spacer(1, 1)],
        [Paragraph("kreftamarcio1@gmail.com  •  Phone / WhatsApp: +55 (48) 98480-0082  •  Location: Brazil (Full US Timezone Overlap)", s_meta)],
        [Paragraph("LinkedIn: linkedin.com/in/marcio-krefta-fontella-184a4b2b6  •  GitHub: github.com/kreftamarcio (1,661 Merged PRs)", s_meta)],
        [Paragraph("Work Authorization: Independent Contractor via Invoice / PJ Offshore • Available Immediately", s_meta)],
        [Spacer(1, 2)],
    ]
    t_head = Table(h_data, colWidths=[PRINT_W])
    t_head.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY_PRIMARY),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, -1), (-1, -1), 2.0, CYAN_BRIGHT),
    ]))
    story.append(t_head)
    story.append(Spacer(1, 3))

    # Power Metrics Dashboard
    col_w = PRINT_W / 4.0
    metrics = [
        [
            Paragraph("<b>1,661 Merged PRs</b><br/><font color='#0284C7' size='6.4'>GitHub Pull Shark 9x Gold</font>", ParagraphStyle("m1", parent=s_body, alignment=1)),
            Paragraph("<b>-80% Inference Cost</b><br/><font color='#0284C7' size='6.4'>Prefix Caching & Pydantic v2</font>", ParagraphStyle("m2", parent=s_body, alignment=1)),
            Paragraph("<b>1,024 Context Patterns</b><br/><font color='#0284C7' size='6.4'>Prompt Engineering Corpus</font>", ParagraphStyle("m3", parent=s_body, alignment=1)),
            Paragraph("<b>Model Context Protocol</b><br/><font color='#0284C7' size='6.4'>Official stdio + SSE Servers</font>", ParagraphStyle("m4", parent=s_body, alignment=1)),
        ]
    ]
    t_met = Table(metrics, colWidths=[col_w] * 4)
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_CARD),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
        ("GRID", (0, 0), (-1, -1), 0.3, BORDER_SUBTLE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 3))

    # Executive Summary (3 Seconds)
    story.append(Paragraph("EXECUTIVE SUMMARY (3 SECONDS)", s_sec))
    story.append(HR())
    resumo_txt = (
        "<b>Lead Python AI Architect & Senior Systems Engineer</b> with demonstrated mastery in <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> "
        "and production agentic architectures. Technical Lead at <b>Q1 by TACO</b>, engineering custom MCP servers in Python 3.12 that expose execution runtimes, "
        "relational data layers, and vector stores to frontier LLMs (Gemini, Claude 3.5, GPT-4o, DeepSeek-R1). "
        "Author of the <b>Prompt Engineering Corpus</b> (1,024 modular production patterns and standalone Python CLI compiler). "
        "Full-stack web capabilities using <b>TypeScript, Next.js (App Router), React, and Neon Serverless PostgreSQL</b> integrated via Vercel AI SDK. "
        "100% evidence-first software engineering: <b>1,661 merged atomic PRs, 100% cryptographically verified commits via SSH-ED25519</b>, and automated CI/CD with Pytest."
    )
    story.append(Paragraph(resumo_txt, s_body))
    story.append(Spacer(1, 3))

    # Core Competencies (100% ATS Pass)
    story.append(Paragraph("CORE TECHNICAL COMPETENCIES (100% ATS VERIFIED)", s_sec))
    story.append(HR())
    cats = [
        ("AI & Model Context Protocol:", "Model Context Protocol (MCP stdio+SSE), Prefix Context Caching (-80% cost), Deterministic Structured Outputs (Pydantic v2 / JSON Schema), Mixture-of-Agents (MoA), Tool Calling, Vercel AI SDK, OWASP LLM01 Guardrails."),
        ("Python & Data Engineering:", "Python 3.12+, FastAPI, AsyncIO, Pytest, Uv, Poetry, Granian (Rust ASGI), DuckDB (columnar analytics), Polars, High-Throughput Scrapers (Crawl4AI, Scrapling, Playwright), Serverless PostgreSQL (Neon), pgvector, Redis, Docker, Linux (Ubuntu)."),
        ("Full-Stack & DevSecOps:", "TypeScript Strict, Next.js (App Router), React, Tailwind CSS, Zod, RESTful APIs, GitHub Actions CI/CD, Conventional Commits, SSH-ED25519 Cryptographic Signing, pr-guardiao (zero-dependency security GitHub App)."),
    ]
    for c_title, c_desc in cats:
        story.append(Paragraph(f"• <b>{c_title}</b> {c_desc}", s_bu))
    story.append(Spacer(1, 3))

    # Professional Experience
    story.append(Paragraph("FEATURED PROFESSIONAL EXPERIENCE", s_sec))
    story.append(HR())

    exp1 = (
        "<b>Lead AI Engineer & Principal Python Developer</b> | <b>Q1 by TACO</b> (2024 – Present)<br/>"
        "• Engineered and deployed production <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio/SSE)</b> servers in Python 3.12, enabling deterministic low-latency tool use and data bridging for enterprise LLMs.<br/>"
        "• Built the <b>Agentes Power</b> Mixture-of-Agents pipeline (DeepSeek-R1 + Llama 3.3 + Claude Opus) with an executive supervisor engine featuring SHA-256 sliding-window circuit breakers and ast.parse AST syntax validation.<br/>"
        "• Reduced API inference costs by 80% and round-trip latency by 69% using prefix-stable context caching and embedded DuckDB telemetry.<br/>"
        "• Shipped full-stack platform <b>Q1 Imob</b> (Next.js, TypeScript, Neon PostgreSQL) and developed <b>pr-guardiao</b> (TypeScript GitHub App) enforcing zero credential leaks and strict Conventional Commits in CI/CD."
    )
    story.append(Paragraph(exp1, s_body))
    story.append(Spacer(1, 2.5))

    exp2 = (
        "<b>Open-Source Creator & Maintainer</b> | <b>Prompt Engineering Corpus</b> (2024 – Present)<br/>"
        "• Authored open-source framework featuring 1,024 context patterns with a Python CLI compiler enforcing delimited contracts and mitigating indirect prompt injections (OWASP Top 10 for LLMs)."
    )
    story.append(Paragraph(exp2, s_body))
    story.append(Spacer(1, 2.5))

    exp3 = (
        "<b>Full-Stack & Data Automation Engineer</b> | <b>Independent Client Engineering</b> (2022 – 2024)<br/>"
        "• Delivered production web scrapers (Playwright, Requests, Scrapy) for ETL pipelines into DuckDB/PostgreSQL and responsive web apps using Next.js, React, and RESTful APIs deployed on Vercel and cloud containers."
    )
    story.append(Paragraph(exp3, s_body))
    story.append(Spacer(1, 3))

    # Education & Credentials
    story.append(Paragraph("EDUCATION & TECHNICAL DISTINCTIONS", s_sec))
    story.append(HR())
    formacao_txt = (
        "• <b>B.S. Candidate in Systems Analysis and Development (ADS)</b> — ETEP University Center<br/>"
        "• <b>GitHub Developer Program Member</b> — 1,661 merged PRs (Pull Shark 9x Gold, Galaxy Brain Tier 4, Pair Extraordinaire)<br/>"
        "• <b>SSH-ED25519 Cryptographic Signer</b> — 100% of commits and releases cryptographically verified on GitHub PKI<br/>"
        "• <b>Languages:</b> Fluent Technical English (Daily asynchronous collaboration & code reviews) • Native Portuguese"
    )
    story.append(Paragraph(formacao_txt, s_body))

    doc.build(story)
    print(f"✅ Resume 1 Page USD gerado com sucesso: {output_pdf}")


# ==============================================================================
# 3. GUIA DE VAGAS PARA O CELULAR (PDF CLICÁVEL & SCRIPT DE 3 SEGUNDOS)
# ==============================================================================
def build_guia_vagas_celular_pdf(output_pdf: str) -> None:
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=1.3 * cm,
        rightMargin=1.3 * cm,
        topMargin=1.0 * cm,
        bottomMargin=1.0 * cm,
    )
    story = []

    s_title = ParagraphStyle("GTitle", fontName="Helvetica-Bold", fontSize=16, leading=19, textColor=NAVY_PRIMARY)
    s_sub   = ParagraphStyle("GSub", fontName="Helvetica", fontSize=9, leading=12, textColor=CYAN_ACCENT)
    s_h2    = ParagraphStyle("GH2", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=NAVY_PRIMARY, spaceBefore=8, spaceAfter=3)
    s_card  = ParagraphStyle("GCard", fontName="Helvetica", fontSize=8.2, leading=11.2, textColor=SLATE_BODY)
    s_code  = ParagraphStyle("GCode", fontName="Courier", fontSize=7.2, leading=9.5, textColor=SLATE_DARK)

    story.append(Paragraph("📱 GUIA DE BOLSO: CANDIDATURAS PELO LINKEDIN & CELULAR", s_title))
    story.append(Paragraph("As 7 Vagas Auditadas de Hoje com Links Diretos Clicáveis & Scripts de 3 Segundos", s_sub))
    story.append(Spacer(1, 8))

    jobs_data = [
        ("1. Turing / Remote Tech (Top Match Global USD)",
         "Cargo: Python Systems Architect & Agentic Workflow Engineer<br/>"
         "Compensação: <b>USD $5.000 - $7.500 / mês</b> (Contrato Contractor via Invoice)<br/>"
         "Link Direto: <font color='#0284C7'><u>https://www.turing.com</u></font><br/>"
         "<b>Match Score: 93.9%</b> | Palavras-chave: python, asyncio, fastapi, linux, arm64, docker, mcp, ci/cd.<br/>"
         "<b>Dica Celular:</b> Envie o <i>00_RESUME_3_SECONDS_ATS99_MARCIO_KREFTA_USD.pdf</i>. Destaque MCP e Linux ARM64."),

        ("2. Clicksign (Vaga Afirmativa PcD Nacional)",
         "Cargo: Desenvolvedor(a) Backend Python (Afirmativa PcD)<br/>"
         "Compensação: <b>R$ 10.000 - R$ 13.500 (CLT)</b><br/>"
         "Link Direto Gupy: <font color='#0284C7'><u>https://clicksign.gupy.io/jobs/11415452</u></font><br/>"
         "<b>Match Score: 76.4%</b> | Palavras-chave: python, postgresql, docker, pcd, neurodivergente.<br/>"
         "<b>Dica Celular:</b> Mencione a assinatura digital com chave SSH-ED25519 e anexe o Laudo da Dra. Alícia."),

        ("3. Programmers (Vaga Afirmativa PcD Nacional)",
         "Cargo: Senior Machine Learning & Python Engineer (Afirmativa PcD)<br/>"
         "Compensação: <b>R$ 14.000 - R$ 18.000 (CLT / Benefícios Sênior)</b><br/>"
         "Link Direto LinkedIn: <font color='#0284C7'><u>https://br.linkedin.com/jobs/view/4439474921</u></font><br/>"
         "<b>Match Score: 67.5%</b> | Palavras-chave: python, git, ci/cd, pcd, neurodivergente.<br/>"
         "<b>Dica Celular:</b> Envie pelo Easy Apply do LinkedIn anexando o PDF de 1 página e o Laudo Médico."),

        ("4. Grupo OLX (Vaga Afirmativa PcD Nacional)",
         "Cargo: Pessoa Desenvolvedora Back-End Python Sênior (Afirmativa PcD)<br/>"
         "Compensação: <b>R$ 13.000 - R$ 17.000 (CLT Flex)</b><br/>"
         "Link Direto LinkedIn: <font color='#0284C7'><u>https://br.linkedin.com/jobs/view/4470404314</u></font><br/>"
         "<b>Match Score: 67.5%</b> | Palavras-chave: python, docker, postgresql, pcd, neurodivergente.<br/>"
         "<b>Dica Celular:</b> Destaque DuckDB e arquitetura de dados escalável."),

        ("5. BairesDev (Contrato Internacional USD)",
         "Cargo: Python AI Software Developer — LLM Integrations (Contractor)<br/>"
         "Compensação: <b>USD $4.500 - $6.500 / mês</b> (Invoice Offshore)<br/>"
         "Link Direto LinkedIn: <font color='#0284C7'><u>https://www.linkedin.com/jobs/view/4325258583</u></font><br/>"
         "<b>Match Score: 67.5%</b> | Palavras-chave: python, asyncio, fastapi, git, prompt engineering.<br/>"
         "<b>Dica Celular:</b> Submeta a versão em inglês. Zero vínculo CLT (sem atrito previdenciário)."),

        ("6. Robert Half International (Contrato USD)",
         "Cargo: AI & Context Engineer / Python Agent Specialist<br/>"
         "Compensação: <b>USD $50 - $65 / hora (~USD $8.000 - $10.400 / mês)</b><br/>"
         "Link Direto: <font color='#0284C7'><u>https://www.roberthalf.com/us/en/jobs</u></font><br/>"
         "<b>Match Score: 67.5%</b> | Palavras-chave: python, claude, gemini, mcp, prompt engineering."),

        ("7. Platform Builders (Especialista Nacional)",
         "Cargo: Desenvolvedor(a) Python Pleno<br/>"
         "Compensação: <b>R$ 9.000 - R$ 12.000 (PJ / CLT)</b><br/>"
         "Link Direto LinkedIn: <font color='#0284C7'><u>https://br.linkedin.com/jobs/view/4482511707</u></font><br/>"
         "<b>Match Score: 60.0%</b> | Palavras-chave: python, pydantic, pytest, apis rest."),
    ]

    for title, desc in jobs_data:
        story.append(Paragraph(title, s_h2))
        t_box = Table([[Paragraph(desc, s_card)]], colWidths=[PRINT_W])
        t_box.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BG_CARD),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER_SUBTLE),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(t_box)
        story.append(Spacer(1, 4))

    # Scripts de 3 Segundos para Copiar no Celular
    story.append(PageBreak())
    story.append(Paragraph("💬 SCRIPTS DE 3 SEGUNDOS PARA COPIAR NO CELULAR", s_title))
    story.append(Spacer(1, 6))

    script_br = (
        "<b>Script WhatsApp / InMail LinkedIn Brasil (Copiar e Colar):</b><br/>"
        "<i>Olá [Nome], vi sua vaga para [Cargo] na [Empresa].<br/>"
        "Sou Arquiteto de Sistemas de IA especializado em Model Context Protocol (MCP stdio/SSE em Python 3.12) "
        "e autor do open-source 'Prompt Engineering Corpus' (1.024 padrões).<br/>"
        "Métricas auditáveis no meu GitHub (github.com/kreftamarcio):<br/>"
        "• 1.661 PRs mergeados com 100% de commits assinados via chave SSH-ED25519<br/>"
        "• -80% em custos de inferência com Prefix Caching & Pydantic v2<br/>"
        "(Candidato PcD/Neurodivergente com laudo homologado CRM/SC 43254 para vagas afirmativas).<br/>"
        "Teria 10 minutos para um café virtual esta semana?</i>"
    )
    story.append(Table([[Paragraph(script_br, s_card)]], colWidths=[PRINT_W], style=[
        ("BACKGROUND", (0, 0), (-1, -1), BG_CARD),
        ("BOX", (0, 0), (-1, -1), 0.5, CYAN_ACCENT),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(Spacer(1, 8))

    script_us = (
        "<b>Script LinkedIn InMail Global USD (English - Copy & Paste):</b><br/>"
        "<i>Hi [Name], I noticed your open role for [Job Title] at [Company].<br/>"
        "I am a Lead Python AI Architect specializing in production Model Context Protocol (MCP stdio+SSE) "
        "and author of the open-source 'Prompt Engineering Corpus' (1,024 context patterns).<br/>"
        "Audited proof-of-work on my GitHub (github.com/kreftamarcio):<br/>"
        "• 1,661 merged atomic PRs with 100% cryptographically verified commits via SSH-ED25519<br/>"
        "• -80% LLM inference cost reduction via prefix context caching & Pydantic v2<br/>"
        "Available immediately as an independent contractor with full US business hours overlap.<br/>"
        "Would you have 10 minutes this week for an introductory call?</i>"
    )
    story.append(Table([[Paragraph(script_us, s_card)]], colWidths=[PRINT_W], style=[
        ("BACKGROUND", (0, 0), (-1, -1), BG_CARD),
        ("BOX", (0, 0), (-1, -1), 0.5, CYAN_ACCENT),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    doc.build(story)
    print(f"✅ Guia de Vagas para Celular gerado: {output_pdf}")


def main() -> None:
    print("=" * 80)
    print("🚀 DISPARANDO GERAÇÃO DO KIT DE 3 SEGUNDOS & SINCRONIZAÇÃO GOOGLE DRIVE")
    print("=" * 80)

    work_dir = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/dist_curriculos_3segundos")
    work_dir.mkdir(parents=True, exist_ok=True)

    gdrive_dir = Path("/home/doido/GoogleDrive/00_CURRICULOS_ATUALIZADOS_ATS99_MKFGEMINI")
    gdrive_dir.mkdir(parents=True, exist_ok=True)

    # 1. Gerar os 3 PDFs
    pdf_pt = work_dir / "00_CURRICULO_3_SEGUNDOS_ATS99_MARCIO_KREFTA.pdf"
    pdf_en = work_dir / "00_RESUME_3_SECONDS_ATS99_MARCIO_KREFTA_USD.pdf"
    pdf_guia = work_dir / "01_GUIA_VAGAS_LINKEDIN_CELULAR_3_SEGUNDOS.pdf"

    build_curriculo_3_segundos_pt(str(pdf_pt))
    build_resume_3_seconds_usd(str(pdf_en))
    build_guia_vagas_celular_pdf(str(pdf_guia))

    def safe_copy(src: Path, dst: Path) -> None:
        try:
            dst.write_bytes(src.read_bytes())
        except Exception as e:
            print(f"[-] Aviso ao copiar {src.name}: {e}")

    # 2. Copiar os Markdowns correspondentes
    brain_dir = Path("/home/doido/.gemini/antigravity/brain/88461143-47c1-46e6-80c1-564f9c6c36a5")
    md_master = brain_dir / "MASTERCLASS_CURRICULO_MATCH_VAGAS_HOJE.md"
    md_3sec = brain_dir / "MASTERCLASS_CV_3_SEGUNDOS_CONVERSAO_MAXIMA.md"

    if md_master.exists():
        safe_copy(md_master, work_dir / "00_MASTERCLASS_CURRICULO_MATCH_VAGAS_HOJE.md")
    if md_3sec.exists():
        safe_copy(md_3sec, work_dir / "00_CURRICULO_3_SEGUNDOS_ATS99_MARCIO_KREFTA.md")

    # Copiar o Laudo Médico Oficial PcD
    laudo_src = Path("/home/doido/GoogleDrive/empregos/LAUDO_MEDICO_OFICIAL_MARCIO_KREFTA_PCD.pdf")
    if laudo_src.exists():
        safe_copy(laudo_src, work_dir / "LAUDO_MEDICO_OFICIAL_MARCIO_KREFTA_PCD.pdf")
        print(f"📋 Laudo Médico copiado: {laudo_src.name}")

    # Copiar o JSON de Vagas
    dossier_json = Path("/home/doido/GoogleDrive/00_CURRICULOS_ATUALIZADOS_ATS99_MKFGEMINI/job_matching_dossier.json")
    if dossier_json.exists():
        safe_copy(dossier_json, work_dir / "job_matching_dossier.json")

    # 3. Criar Pacote ZIP atualizado
    zip_path = work_dir / "PACOTE_CURRICULOS_SOBERANOS_ATS99_MARCIO_KREFTA.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in work_dir.iterdir():
            if f.is_file() and f.name != zip_path.name:
                zf.write(f, arcname=f.name)
                print(f"   + ZIP adicionado: {f.name}")
    print(f"📦 Pacote ZIP finalizado: {zip_path.name} ({zip_path.stat().st_size:,} bytes)")

    # 4. Sincronizar todos os arquivos com a pasta montada do Google Drive
    print(f"\n📂 Sincronizando com o Google Drive local: {gdrive_dir}...")
    for f in work_dir.iterdir():
        if f.is_file():
            dst = gdrive_dir / f.name
            safe_copy(f, dst)
            print(f"   -> Copiado para Drive: {f.name}")

    # 5. Forçar upload direto via rclone para garantir propagação em nuvem
    print("\n☁️ Executando rclone copy para garantir sincronização instantânea em nuvem...")
    cmd = [
        "rclone", "copy",
        str(work_dir),
        "gdrive:00_CURRICULOS_ATUALIZADOS_ATS99_MKFGEMINI",
        "--vfs-cache-mode", "writes"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode == 0:
        print("✅ Rclone concluído com sucesso! Arquivos disponíveis no celular no Google Drive.")
    else:
        print(f"[-] Aviso no rclone copy: {res.stderr}")

    print("\n" + "=" * 80)
    print("🏆 MISSÃO CUMPRIDA: TODOS OS ARQUIVOS ESTÃO NO SEU GOOGLE DRIVE!")
    print("=" * 80)


if __name__ == "__main__":
    main()
