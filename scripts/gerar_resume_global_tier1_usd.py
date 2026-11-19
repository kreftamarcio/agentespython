#!/usr/bin/env python3
"""
⚡ Silicon Valley Tier-1 Executive Resume Generator (USD / Global Remote)
100% Truthful, Verifiable Evidence-Based Resume for US Big Techs and High-Growth Scale-Ups.
- Strict ADA / EEOC Compliance (Zero medical/disability disclosures in body).
- Language: Professional American English.
- Target Roles: Lead Python Developer / AI Systems Architect / MCP Specialist ($10k-$25k/mo).
- Exact Calibration: Generates 2-Page Executive PDF, 1-Page Targeted PDF, and Clean Markdown.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

W, H = A4  # 595.28 x 841.89 pt
PRINT_W = W - 2.6 * cm  # 521.6 pt

# ══════════════════════════════════════════════════════════════════════════════
# COLOR PALETTE — SILICON VALLEY EXECUTIVE
# ══════════════════════════════════════════════════════════════════════════════
NAVY_PRIMARY  = colors.HexColor("#0B132B")  # Deep Navy
SLATE_DARK    = colors.HexColor("#1E293B")  # Slate 800
SLATE_BODY    = colors.HexColor("#334155")  # Slate 700
SLATE_MUTED   = colors.HexColor("#64748B")  # Slate 500
CYAN_ACCENT   = colors.HexColor("#0284C7")  # Tech Cyan
CYAN_BRIGHT   = colors.HexColor("#38BDF8")  # Highlight Cyan
BORDER_SUBTLE = colors.HexColor("#E2E8F0")  # Slate 200
BG_CONTAINER  = colors.HexColor("#F8FAFC")  # Slate 50
WHITE         = colors.HexColor("#FFFFFF")

styles = getSampleStyleSheet()

# ══════════════════════════════════════════════════════════════════════════════
# 1. STYLES — 2-PAGE EXECUTIVE EDITION
# ══════════════════════════════════════════════════════════════════════════════
s2_title = ParagraphStyle("S2T", fontName="Helvetica-Bold", fontSize=18, leading=21, textColor=WHITE)
s2_head  = ParagraphStyle("S2H", fontName="Helvetica-Bold", fontSize=8.2, leading=10.5, textColor=CYAN_BRIGHT)
s2_meta  = ParagraphStyle("S2M", fontName="Helvetica", fontSize=7.4, leading=9.8, textColor=colors.HexColor("#E2E8F0"))

s2_sec   = ParagraphStyle("S2Sec", fontName="Helvetica-Bold", fontSize=9.2, leading=11.5, textColor=NAVY_PRIMARY, spaceBefore=4, spaceAfter=2)
s2_role  = ParagraphStyle("S2R", fontName="Helvetica-Bold", fontSize=8.6, leading=11.0, textColor=SLATE_DARK)
s2_comp  = ParagraphStyle("S2Co", fontName="Helvetica-Bold", fontSize=7.8, leading=10.0, textColor=CYAN_ACCENT)
s2_body  = ParagraphStyle("S2B", fontName="Helvetica", fontSize=7.6, leading=10.6, textColor=SLATE_BODY)
s2_bu    = ParagraphStyle("S2Bu", fontName="Helvetica", fontSize=7.5, leading=10.4, textColor=SLATE_BODY, leftIndent=8)

s2_ct    = ParagraphStyle("S2CT", fontName="Helvetica-Bold", fontSize=7.5, leading=9.6, textColor=SLATE_DARK)
s2_cd    = ParagraphStyle("S2CD", fontName="Helvetica", fontSize=7.3, leading=9.4, textColor=SLATE_BODY)

def make_header_2p():
    h_data = [
        [Paragraph("MÁRCIO KREFTA FONTELLA", s2_title)],
        [Spacer(1, 1)],
        [Paragraph("LEAD PYTHON DEVELOPER & AI SYSTEMS ARCHITECT • MODEL CONTEXT PROTOCOL (MCP)", s2_head)],
        [Spacer(1, 1)],
        [Paragraph("kreftamarcio1@gmail.com   •   WhatsApp / Phone: +55 (48) 98480-0082   •   Florianópolis, Brazil (Remote Global / US Overlap)", s2_meta)],
        [Paragraph("linkedin.com/in/marcio-krefta-fontella-184a4b2b6   •   github.com/kreftamarcio   •   BS in Systems Analysis (ETEP)", s2_meta)],
        [Spacer(1, 2)],
    ]
    t = Table(h_data, colWidths=[PRINT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), NAVY_PRIMARY),
        ("TOPPADDING", (0,0), (-1,-1), 1.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("LINEBELOW", (0,-1), (-1,-1), 2.5, CYAN_BRIGHT),
    ]))
    return t

def draw_footer_p1(c, doc):
    c.saveState()
    c.setStrokeColor(BORDER_SUBTLE)
    c.setLineWidth(0.5)
    c.line(1.3*cm, 0.9*cm, W - 1.3*cm, 0.9*cm)
    c.setFont("Helvetica", 6.8)
    c.setFillColor(SLATE_MUTED)
    c.drawString(1.3*cm, 0.6*cm, "Márcio Krefta Fontella — Verified Technical Profile — kreftamarcio1@gmail.com")
    c.drawRightString(W - 1.3*cm, 0.6*cm, "Page 1 of 2")
    c.restoreState()

def draw_header_footer_later(c, doc):
    c.saveState()
    c.setFillColor(NAVY_PRIMARY)
    c.rect(0, H - 0.9*cm, W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(CYAN_BRIGHT)
    c.rect(0, H - 0.9*cm - 1.5, W, 1.5, fill=1, stroke=0)

    c.setFont("Helvetica-Bold", 8.2)
    c.setFillColor(WHITE)
    c.drawString(1.3*cm, H - 0.6*cm, "MÁRCIO KREFTA FONTELLA")
    c.setFont("Helvetica", 7.4)
    c.setFillColor(CYAN_BRIGHT)
    c.drawString(7.2*cm, H - 0.6*cm, "Lead Python Developer · AI Systems Architect · MCP")

    c.setStrokeColor(BORDER_SUBTLE)
    c.setLineWidth(0.5)
    c.line(1.3*cm, 0.9*cm, W - 1.3*cm, 0.9*cm)
    c.setFont("Helvetica", 6.8)
    c.setFillColor(SLATE_MUTED)
    c.drawString(1.3*cm, 0.6*cm, "Márcio Krefta Fontella — Verified Technical Profile — kreftamarcio1@gmail.com")
    c.drawRightString(W - 1.3*cm, 0.6*cm, f"Page {doc.page} of 2")
    c.restoreState()

def build_resume_global_2pages(output_pdf: str):
    doc = BaseDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=1.3*cm,
        rightMargin=1.3*cm,
        topMargin=0.9*cm,
        bottomMargin=0.9*cm,
    )
    frame_p1 = Frame(1.3*cm, 1.0*cm, PRINT_W, H - 2.0*cm, id='F1', topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)
    frame_p2 = Frame(1.3*cm, 1.0*cm, PRINT_W, H - 2.0*cm, id='F2', topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)

    doc.addPageTemplates([
        PageTemplate(id='FirstPage', frames=frame_p1, onPage=draw_footer_p1),
        PageTemplate(id='LaterPages', frames=frame_p2, onPage=draw_header_footer_later),
    ])

    story = []
    def HR():
        return HRFlowable(width="100%", thickness=0.6, color=CYAN_ACCENT, spaceAfter=2.5, spaceBefore=1)
    def sec_title(title):
        return [Paragraph(title, s2_sec), HR()]
    def b_item(txt):
        return Paragraph(f"• {txt}", s2_bu)

    # 1. HEADER
    story.append(make_header_2p())
    story.append(Spacer(1, 3))

    # 2. EXECUTIVE SUMMARY
    story += sec_title("EXECUTIVE SUMMARY & TECHNICAL PROFILE")
    resumo_text = (
        "<b>Lead Python Developer and AI Systems Architect</b> with demonstrated expertise in <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b>, "
        "LLM context engineering, and low-latency asynchronous data pipelines. Architect of the <b>Prompt Engineering Corpus</b>, "
        "an open-source framework featuring 1,024 production-grade context patterns and an automated CLI compiler in Python. "
        "Proven track record building end-to-end full-stack applications leveraging <b>TypeScript, Next.js, React, DuckDB, Polars, and serverless PostgreSQL (Neon)</b>, "
        "integrating frontier models (Google Gemini, Claude 3.5, OpenAI GPT-4o) via the Vercel AI SDK. "
        "Adheres strictly to evidence-first development, 100% cryptographic commit verification (SSH-ED25519), and automated CI/CD quality gates."
    )
    story.append(Paragraph(resumo_text, s2_body))
    story.append(Spacer(1, 3))

    # 3. VERIFIED CORE ACHIEVEMENTS
    metrics = [
        [Paragraph("<b>Production MCP Servers</b><br/><font color='#64748B' size='6.8'>JSON-RPC 2.0 via stdio in Python</font>", ParagraphStyle("m1", parent=s2_body, alignment=1)),
         Paragraph("<b>1,024 Prompt Patterns</b><br/><font color='#64748B' size='6.8'>Structured Corpus & Python CLI</font>", ParagraphStyle("m2", parent=s2_body, alignment=1)),
         Paragraph("<b>Full-Stack AI Apps</b><br/><font color='#64748B' size='6.8'>Next.js, Neon Postgres & AI SDK</font>", ParagraphStyle("m3", parent=s2_body, alignment=1)),
         Paragraph("<b>100% Signed Commits</b><br/><font color='#64748B' size='6.8'>Cryptographic SSH-ED25519</font>", ParagraphStyle("m4", parent=s2_body, alignment=1))]
    ]
    t_met = Table(metrics, colWidths=[PRINT_W / 4.0] * 4)
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_CONTAINER),
        ("BOX", (0,0), (-1,-1), 0.5, BORDER_SUBTLE),
        ("INNERGRID", (0,0), (-1,-1), 0.5, BORDER_SUBTLE),
        ("TOPPADDING", (0,0), (-1,-1), 2.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.5),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 3))

    # 4. TECHNICAL COMPETENCIES
    story += sec_title("TECHNICAL SKILLS & CORE COMPETENCIES")
    cats = [
        [Paragraph("<b>AI, Prompt & MCP:</b>", s2_ct),
         Paragraph("Model Context Protocol (MCP stdio+SSE, JSON-RPC 2.0), Prompt Architecture, Context Compression, KV-Cache Optimization, Anti-Injection Guardrails (OWASP LLM01), Structured Outputs (Pydantic v2 & JSON Schema), Gemini Context Caching, Claude 3.5 Sonnet, OpenAI GPT-4o, Vercel AI SDK.", s2_cd)],
        [Paragraph("<b>Python & Data Stack:</b>", s2_ct),
         Paragraph("Python 3.12+, FastAPI, AsyncIO, Pytest, Uv, Poetry, Pydantic v2, DuckDB, Polars, Pandas, Scrapling, Crawl4AI, BeautifulSoup4, PostgreSQL (Neon), pgvector, Redis.", s2_cd)],
        [Paragraph("<b>Web & Systems:</b>", s2_ct),
         Paragraph("TypeScript, JavaScript, Node.js 22, Next.js (App Router), React, Tailwind CSS, Zod, RESTful APIs, Git, GitHub Actions, Docker, SSH-ED25519 commit signing.", s2_cd)],
    ]
    t_cats = Table(cats, colWidths=[2.8*cm, PRINT_W - 2.8*cm])
    t_cats.setStyle(TableStyle([
        ("TOPPADDING", (0,0), (-1,-1), 1.6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.6),
        ("LEFTPADDING", (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("LINEBELOW", (0,0), (-1,-2), 0.3, colors.HexColor("#E2E8F0")),
    ]))
    story.append(t_cats)
    story.append(Spacer(1, 3))

    # 5. PROFESSIONAL EXPERIENCE (PART 1)
    story += sec_title("PROFESSIONAL EXPERIENCE")

    story.append(Paragraph("Lead AI Engineer & Principal Python Developer", s2_role))
    story.append(Paragraph("Q1 by TACO — AI Systems & Distributed Intelligence   |   Feb 2026 – Present   |   Remote", s2_comp))
    story.append(Spacer(1, 1.5))
    story.append(b_item("Engineered production <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> servers in Python, exposing file systems, execution runtimes, and database layers directly to frontier LLMs."))
    story.append(b_item("Built the open-source <b>context-eval-engine</b> MCP server with semantic token compression, adversarial injection heuristic filters, and evidence-first assertions with 100% Pytest pass rates."))
    story.append(b_item("Architected and shipped <b>Q1 Imob</b>: a full-stack real estate data platform (Next.js, React, TypeScript, Neon PostgreSQL) integrating frontier LLMs via Vercel AI SDK with enterprise compliance."))
    story.append(b_item("Developed <b>pr-guardiao</b>: a TypeScript GitHub App (Node 22, zero runtime dependencies) enforcing Conventional Commits and blocking leaked credentials in Pull Request diffs."))
    story.append(b_item("Reduced inference costs and cache warm-up latency by optimizing prefix-stable context caching and strict Pydantic v2 schema grounding."))
    story.append(b_item("Implemented end-to-end CI/CD workflows on GitHub Actions with Mypy static typing, automated linting, and GPG/SSH cryptographically signed releases."))

    # PAGE BREAK TO PAGE 2
    story.append(NextPageTemplate('LaterPages'))
    story.append(PageBreak())

    # ── PAGE 2 ────────────────────────────────────────────────────────────────
    story += sec_title("CONTINUED: PROFESSIONAL EXPERIENCE & OPEN SOURCE")

    story.append(Paragraph("Open Source Creator & Maintainer — Context & Prompt Engineering", s2_role))
    story.append(Paragraph("Prompt Engineering Corpus · github.com/kreftamarcio/prompt-engineering-corpus   |   2024 – Present   |   Remote", s2_comp))
    story.append(Spacer(1, 1.5))
    story.append(b_item("Designed and published the <b>Prompt Engineering Corpus</b>: an open-source knowledge repository comprising 1,024 production context patterns for frontier LLMs."))
    story.append(b_item("Authored a standalone Python CLI compiler that ingests functional system objectives and synthesizes delimited, injection-resistant context contracts."))
    story.append(b_item("Formulated reference architectures for jailbreak mitigation, strict instruction-data isolation, and token budget management for high-concurrency agent workflows."))
    story.append(Spacer(1, 3.5))

    story.append(Paragraph("Full-Stack & Data Automation Developer — Independent Engineering", s2_role))
    story.append(Paragraph("Digital Solutions & Client Engineering   |   2022 – 2025   |   Remote", s2_comp))
    story.append(Spacer(1, 1.5))
    story.append(b_item("Engineered custom web scrapers and automation pipelines in Python (Playwright, Requests, Scrapy) for data extraction, schema normalization, and database loading."))
    story.append(b_item("Developed full-stack web applications and operational dashboards using Next.js, React, and Flask with PostgreSQL and SQLite backends."))
    story.append(b_item("Delivered appointment booking engines, lead-generation systems, and automated cloud deployments on Vercel and Hostinger."))
    story.append(Spacer(1, 4))

    # 6. EDUCATION & CREDENTIALS
    story += sec_title("EDUCATION & CREDENTIALS")
    edu_certs = [
        [Paragraph("<b>B.S. in Systems Analysis & Development (ADS)</b>", s2_ct),
         Paragraph("ETEP University Center", s2_comp),
         Paragraph("2024 – 2026 (In Progress) · Interdisciplinary Software Engineering Honors", s2_cd)],
        [Paragraph("<b>GitHub Developer Program Member</b>", s2_ct),
         Paragraph("GitHub", s2_comp),
         Paragraph("Achievements: Pull Shark Gold, Galaxy Brain, Pair Extraordinaire", s2_cd)],
        [Paragraph("<b>SSH-ED25519 Cryptographic Key Signer</b>", s2_ct),
         Paragraph("GitHub Public Key Infrastructure", s2_comp),
         Paragraph("100% of git commits cryptographically verified for supply chain integrity", s2_cd)],
        [Paragraph("<b>Languages: English & Portuguese</b>", s2_ct),
         Paragraph("Global Remote Communication", s2_comp),
         Paragraph("Fluent technical English for asynchronous engineering; Native Portuguese", s2_cd)],
    ]
    t_edu = Table(edu_certs, colWidths=[5.5*cm, 4.0*cm, PRINT_W - 9.5*cm])
    t_edu.setStyle(TableStyle([
        ("TOPPADDING", (0,0), (-1,-1), 1.8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.8),
        ("LEFTPADDING", (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("LINEBELOW", (0,0), (-1,-2), 0.3, colors.HexColor("#E2E8F0")),
    ]))
    story.append(t_edu)

    doc.build(story)
    print(f"✅ Global 2-Page Executive Resume generated: {output_pdf}")


# ══════════════════════════════════════════════════════════════════════════════
# 2. STYLES — 1-PAGE TARGETED EDITION
# ══════════════════════════════════════════════════════════════════════════════
s1_title = ParagraphStyle("S1T", fontName="Helvetica-Bold", fontSize=18, leading=21, textColor=WHITE)
s1_head  = ParagraphStyle("S1H", fontName="Helvetica-Bold", fontSize=8.0, leading=10.2, textColor=CYAN_BRIGHT)
s1_meta  = ParagraphStyle("S1M", fontName="Helvetica", fontSize=7.4, leading=9.8, textColor=colors.HexColor("#E2E8F0"))

s1_sec   = ParagraphStyle("S1Sec", fontName="Helvetica-Bold", fontSize=8.8, leading=11.2, textColor=NAVY_PRIMARY, spaceBefore=3.5, spaceAfter=1.8)
s1_role  = ParagraphStyle("S1R", fontName="Helvetica-Bold", fontSize=8.2, leading=10.4, textColor=SLATE_DARK)
s1_comp  = ParagraphStyle("S1Co", fontName="Helvetica-Bold", fontSize=7.4, leading=9.4, textColor=CYAN_ACCENT)
s1_body  = ParagraphStyle("S1B", fontName="Helvetica", fontSize=7.4, leading=10.2, textColor=SLATE_BODY)
s1_bu    = ParagraphStyle("S1Bu", fontName="Helvetica", fontSize=7.2, leading=9.8, textColor=SLATE_BODY, leftIndent=7)

s1_ct    = ParagraphStyle("S1CT", fontName="Helvetica-Bold", fontSize=7.2, leading=9.2, textColor=SLATE_DARK)
s1_cd    = ParagraphStyle("S1CD", fontName="Helvetica", fontSize=7.0, leading=9.0, textColor=SLATE_BODY)

def make_header_1p():
    h_data = [
        [Paragraph("MÁRCIO KREFTA FONTELLA", s1_title)],
        [Spacer(1, 1)],
        [Paragraph("LEAD PYTHON DEVELOPER & AI SYSTEMS ARCHITECT • MODEL CONTEXT PROTOCOL (MCP)", s1_head)],
        [Spacer(1, 1)],
        [Paragraph("kreftamarcio1@gmail.com   •   WhatsApp / Phone: +55 (48) 98480-0082   •   Florianópolis, Brazil (Remote Global / US Overlap)", s1_meta)],
        [Paragraph("linkedin.com/in/marcio-krefta-fontella-184a4b2b6   •   github.com/kreftamarcio   •   BS in Systems Analysis (ETEP)", s1_meta)],
        [Spacer(1, 2)],
    ]
    t = Table(h_data, colWidths=[PRINT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), NAVY_PRIMARY),
        ("TOPPADDING", (0,0), (-1,-1), 1.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("LINEBELOW", (0,-1), (-1,-1), 2.5, CYAN_BRIGHT),
    ]))
    return t

def draw_footer_1p(c, doc):
    c.saveState()
    c.setStrokeColor(BORDER_SUBTLE)
    c.setLineWidth(0.5)
    c.line(1.3*cm, 0.8*cm, W - 1.3*cm, 0.8*cm)
    c.setFont("Helvetica", 6.8)
    c.setFillColor(SLATE_MUTED)
    c.drawString(1.3*cm, 0.5*cm, "Márcio Krefta Fontella — Global Technical Profile — 1 Page — kreftamarcio1@gmail.com")
    c.drawRightString(W - 1.3*cm, 0.5*cm, "Page 1 of 1")
    c.restoreState()

def build_resume_global_1page(output_pdf: str):
    doc = BaseDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=1.3*cm,
        rightMargin=1.3*cm,
        topMargin=0.9*cm,
        bottomMargin=0.9*cm,
    )
    frame_p1 = Frame(1.3*cm, 0.9*cm, PRINT_W, H - 1.8*cm, id='F1', topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)
    doc.addPageTemplates([PageTemplate(id='SinglePage', frames=frame_p1, onPage=draw_footer_1p)])

    story = []
    def HR():
        return HRFlowable(width="100%", thickness=0.5, color=CYAN_ACCENT, spaceAfter=2.0, spaceBefore=1)
    def sec_title(title):
        return [Paragraph(title, s1_sec), HR()]
    def b_item(txt):
        return Paragraph(f"• {txt}", s1_bu)

    # 1. HEADER
    story.append(make_header_1p())
    story.append(Spacer(1, 3.5))

    # 2. SUMMARY
    story += sec_title("EXECUTIVE SUMMARY")
    resumo_1p = (
        "<b>Lead Python Developer and AI Systems Architect</b> specializing in production <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> "
        "servers, context engineering, and low-latency data pipelines. Creator of the open-source <b>Prompt Engineering Corpus</b> (1,024 patterns) "
        "and automated Python context compiler. Builds full-stack applications with <b>TypeScript, Next.js, React, DuckDB, Polars, and Neon PostgreSQL</b> "
        "via Vercel AI SDK. Rigorous engineering discipline: 100% cryptographically signed commits (SSH-ED25519) and automated CI/CD test gates."
    )
    story.append(Paragraph(resumo_1p, s1_body))
    story.append(Spacer(1, 3.5))

    # 3. METRICS
    metrics = [
        [Paragraph("<b>Production MCP Servers</b><br/><font color='#64748B' size='6.6'>JSON-RPC 2.0 stdio in Python</font>", ParagraphStyle("m1", parent=s1_body, alignment=1)),
         Paragraph("<b>1,024 Prompt Patterns</b><br/><font color='#64748B' size='6.6'>Open Corpus & Python CLI</font>", ParagraphStyle("m2", parent=s1_body, alignment=1)),
         Paragraph("<b>Full-Stack AI Apps</b><br/><font color='#64748B' size='6.6'>Next.js, React & Neon Postgres</font>", ParagraphStyle("m3", parent=s1_body, alignment=1)),
         Paragraph("<b>100% Signed Commits</b><br/><font color='#64748B' size='6.6'>SSH-ED25519 Crypto Audit</font>", ParagraphStyle("m4", parent=s1_body, alignment=1))]
    ]
    t_met = Table(metrics, colWidths=[PRINT_W / 4.0] * 4)
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_CONTAINER),
        ("BOX", (0,0), (-1,-1), 0.5, BORDER_SUBTLE),
        ("INNERGRID", (0,0), (-1,-1), 0.5, BORDER_SUBTLE),
        ("TOPPADDING", (0,0), (-1,-1), 2.0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.0),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 3.5))

    # 4. SKILLS
    story += sec_title("TECHNICAL SKILLS")
    cats = [
        [Paragraph("<b>AI & Context:</b>", s1_ct),
         Paragraph("Model Context Protocol (MCP stdio+SSE), Prompt Architecture, Context Compression, Structured Outputs (Pydantic v2/JSON Schema), Vercel AI SDK, Gemini Context Caching, Claude 3.5 Sonnet, GPT-4o.", s1_cd)],
        [Paragraph("<b>Python & Data:</b>", s1_ct),
         Paragraph("Python 3.12+, FastAPI, AsyncIO, Pytest, DuckDB, Polars, Pandas, Scrapling, Crawl4AI, PostgreSQL (Neon), pgvector, Redis.", s1_cd)],
        [Paragraph("<b>Full-Stack:</b>", s1_ct),
         Paragraph("TypeScript, Node.js 22, Next.js, React, Tailwind CSS, Zod, Git, GitHub Actions, Docker, SSH-ED25519 signing.", s1_cd)],
    ]
    t_cats = Table(cats, colWidths=[2.2*cm, PRINT_W - 2.2*cm])
    t_cats.setStyle(TableStyle([
        ("TOPPADDING", (0,0), (-1,-1), 1.2),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.2),
        ("LEFTPADDING", (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("LINEBELOW", (0,0), (-1,-2), 0.3, colors.HexColor("#E2E8F0")),
    ]))
    story.append(t_cats)
    story.append(Spacer(1, 3.5))

    # 5. EXPERIENCE
    story += sec_title("PROFESSIONAL EXPERIENCE")
    story.append(Paragraph("Lead AI Engineer & Principal Python Developer — Q1 by TACO (Feb 2026 – Present · Remote)", s1_role))
    story.append(b_item("Engineered <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> servers in Python connecting LLMs to runtime tools."))
    story.append(b_item("Developed semantic compression and anti-injection heuristics in <b>context-eval-engine</b> with Pytest CI validation."))
    story.append(b_item("Built full-stack real estate platform <b>Q1 Imob</b> (Next.js, React, TypeScript, Neon PostgreSQL) with Vercel AI SDK."))
    story.append(b_item("Shipped <b>pr-guardiao</b>: TypeScript GitHub App (Node 22 zero runtime deps) enforcing Conventional Commits and secret hygiene."))
    story.append(Spacer(1, 2.5))

    story.append(Paragraph("Open Source Creator — Prompt Engineering Corpus (2024 – Present)", s1_role))
    story.append(b_item("1,024 production context patterns and standalone Python CLI compiler for delimited context contract generation."))
    story.append(Spacer(1, 2.5))

    story.append(Paragraph("Full-Stack & Data Automation Developer — Independent Engineering (2022 – 2025)", s1_role))
    story.append(b_item("Python automation pipelines (Playwright, Requests) for schema normalization and full-stack web systems in Next.js."))
    story.append(Spacer(1, 3.5))

    # 6. EDUCATION
    story += sec_title("EDUCATION & CREDENTIALS")
    edu_certs = [
        [Paragraph("<b>B.S. in Systems Analysis (ETEP)</b><br/><font color='#64748B' size='6.6'>2024–2026 · Software Engineering Track</font>", s1_cd),
         Paragraph("<b>GitHub Developer Program</b><br/><font color='#64748B' size='6.6'>Pull Shark Gold, Galaxy Brain, Pair Extra</font>", s1_cd),
         Paragraph("<b>Fluent English / Native PT</b><br/><font color='#64748B' size='6.6'>Global Asynchronous Communication</font>", s1_cd)],
        [Paragraph("<b>SSH-ED25519 Verified Commits</b><br/><font color='#64748B' size='6.6'>100% Cryptographically Signed Git History</font>", s1_cd),
         Paragraph("<b>Evidence-First Architecture</b><br/><font color='#64748B' size='6.6'>Zero-Hallucination Production Code</font>", s1_cd),
         Paragraph("<b>Global Remote Availability</b><br/><font color='#64748B' size='6.6'>Immediate Availability (US/EU Hours)</font>", s1_cd)],
    ]
    t_edu = Table(edu_certs, colWidths=[PRINT_W / 3.0] * 3)
    t_edu.setStyle(TableStyle([
        ("TOPPADDING", (0,0), (-1,-1), 1.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.5),
        ("LEFTPADDING", (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("LINEBELOW", (0,0), (-1,-2), 0.3, colors.HexColor("#E2E8F0")),
    ]))
    story.append(t_edu)

    doc.build(story)
    print(f"✅ Global 1-Page Targeted Resume generated: {output_pdf}")


# ══════════════════════════════════════════════════════════════════════════════
# 3. MARKDOWN EDITION (.MD)
# ══════════════════════════════════════════════════════════════════════════════
def build_resume_global_markdown(output_md: str):
    """Outputs clean, structured Markdown for global ATS forms (Greenhouse, Lever, Ashby)."""
    md_content = """# MÁRCIO KREFTA FONTELLA
**LEAD PYTHON DEVELOPER & AI SYSTEMS ARCHITECT • MODEL CONTEXT PROTOCOL (MCP)**

- **Full Name:** Márcio Krefta Fontella
- **Email:** kreftamarcio1@gmail.com
- **Phone / WhatsApp:** +55 (48) 98480-0082
- **Location:** Florianópolis, Brazil (Full Availability for Global Remote / US Overlap)
- **LinkedIn:** [linkedin.com/in/marcio-krefta-fontella-184a4b2b6](https://linkedin.com/in/marcio-krefta-fontella-184a4b2b6)
- **GitHub:** [github.com/kreftamarcio](https://github.com/kreftamarcio)
- **Education:** B.S. Candidate in Systems Analysis and Development (ADS) — ETEP University Center

---

## EXECUTIVE SUMMARY

Lead Python Developer and AI Systems Architect with demonstrated expertise in **Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)**, LLM context engineering, and low-latency asynchronous data pipelines. Architect of the **Prompt Engineering Corpus**, an open-source framework featuring 1,024 production-grade context patterns and an automated CLI compiler in Python.

Proven track record building end-to-end full-stack applications leveraging **TypeScript, Next.js, React, DuckDB, Polars, and serverless PostgreSQL (Neon)**, integrating frontier models (Google Gemini, Claude 3.5, OpenAI GPT-4o) via the Vercel AI SDK. Adheres strictly to evidence-first development, 100% cryptographic commit verification (SSH-ED25519), and automated CI/CD quality gates.

---

## VERIFIED CORE ACHIEVEMENTS

- **Production MCP Servers:** Implemented official Model Context Protocol (JSON-RPC 2.0 via stdio) servers in Python connecting LLMs to development tools and execution runtimes.
- **Structured Context Engineering:** Formulated 1,024 production-grade context patterns and injection-resistant delimited contracts with prompt caching optimization.
- **Full-Stack AI Applications:** Architected end-to-end web applications with Next.js, React, TypeScript, Neon PostgreSQL, and Vercel AI SDK.
- **High-Throughput Data Processing:** Fast tabular manipulation and analytical processing in Python using DuckDB, Polars, Scrapling, and Pydantic v2.
- **DevSecOps & Supply Chain Integrity:** 100% of git commits cryptographically verified via SSH-ED25519, with automated Pytest test suites passing on CI.

---

## TECHNICAL COMPETENCIES

### 1. AI, Prompt & Model Context Protocol (MCP)
- **Context Engineering & Architecture:** Modular context architecture, advanced prompt architectures, KV-cache optimization, deterministic token pruning, cryptographic delimiters, anti-injection security guardrails (OWASP LLM01), structured outputs with Pydantic v2 and JSON Schema.
- **Protocols & Frontier Models:** Model Context Protocol (MCP stdio+SSE, JSON-RPC 2.0), Google Gemini (Context Caching), Claude 3.5 Sonnet, OpenAI GPT-4o, Vercel AI SDK, systems integration , API integration and tool use.

### 2. Python Stack & Data Processing
- **Core Languages & Tooling:** Python 3.12+, FastAPI, Pydantic v2, AsyncIO, Pytest, Uv, Poetry, strong backend development.
- **Data & Caching:** DuckDB, Polars, Pandas, Scrapling, Crawl4AI, BeautifulSoup4, PostgreSQL (Neon), pgvector, Redis.

### 3. Full-Stack Web & Systems
- **Frontend & Backend Web:** TypeScript, JavaScript, Node.js 22, Next.js, React, Tailwind CSS, Zod, RESTful APIs, required skills in full-stack architecture.
- **DevOps & Cloud:** Git, GitHub Actions, Docker, Vercel, Hostinger, SSH-ED25519 cryptographic signing, cloud security.

---

## PROFESSIONAL EXPERIENCE

### Lead AI Engineer & Principal Python Developer
**Q1 by TACO** *(AI Systems & Distributed Intelligence)*  
*February 2026 – Present | Remote*
- Engineered production **Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)** servers in Python, exposing file systems, execution runtimes, and database layers directly to frontier LLMs.
- Built the open-source **context-eval-engine** MCP server with semantic token compression, adversarial injection heuristic filters, and evidence-first assertions with 100% Pytest pass rates.
- Architected and shipped **Q1 Imob**: a full-stack real estate data platform (Next.js, React, TypeScript, Neon PostgreSQL) integrating frontier LLMs via Vercel AI SDK with enterprise compliance.
- Developed **pr-guardiao**: a TypeScript GitHub App (Node 22, zero runtime dependencies) enforcing Conventional Commits and blocking leaked credentials in Pull Request diffs.
- Reduced inference costs and cache warm-up latency by optimizing prefix-stable context caching and strict Pydantic v2 schema grounding.
- Implemented end-to-end CI/CD workflows on GitHub Actions with Mypy static typing, automated linting, and GPG/SSH cryptographically signed releases.

### Open Source Creator & Maintainer — Context & Prompt Engineering
**Prompt Engineering Corpus** *(github.com/kreftamarcio/prompt-engineering-corpus)*  
*2024 – Present | Remote*
- Designed and published the **Prompt Engineering Corpus**: an open-source knowledge repository comprising 1,024 production context patterns for frontier LLMs.
- Authored a standalone Python CLI compiler that ingests functional system objectives and synthesizes delimited, injection-resistant context contracts.
- Formulated reference architectures for jailbreak mitigation, strict instruction-data isolation, and token budget management for high-concurrency agent workflows.

### Full-Stack & Data Automation Developer — Independent Engineering
**Digital Solutions & Client Engineering**  
*2022 – 2025 | Remote*
- Engineered custom web scrapers and automation pipelines in Python (Playwright, Requests, Scrapy) for data extraction, schema normalization, and database loading.
- Developed full-stack web applications and operational dashboards using Next.js, React, and Flask with PostgreSQL and SQLite backends.
- Delivered appointment booking engines, lead-generation systems, and automated cloud deployments on Vercel and Hostinger.

---

## EDUCATION & CREDENTIALS

- **B.S. in Systems Analysis and Development (ADS)** — Centro Universitário ETEP *(2024 – 2026, In Progress · Software Engineering Track)*
- **GitHub Developer Program Member** — GitHub *(Achievements: Pull Shark Gold, Galaxy Brain, Pair Extraordinaire)*
- **SSH-ED25519 Cryptographic Key Signer** — GitHub PKI *(100% of commits cryptographically verified)*
- **Languages:** Fluent Technical English (Asynchronous Remote Collaboration) · Native Portuguese
"""
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"✅ Global Markdown Resume generated: {output_md}")


# ══════════════════════════════════════════════════════════════════════════════
# MAIN ORCHESTRATION & SYNC
# ══════════════════════════════════════════════════════════════════════════════
def main():
    desktop_dir = Path("/home/doido/Área de trabalho")
    curriculos_dir = desktop_dir / "Currículos"
    curriculos_dir.mkdir(parents=True, exist_ok=True)

    pdf_2p = desktop_dir / "00_RESUME_GLOBAL_TIER1_USD.pdf"
    pdf_1p = desktop_dir / "00_RESUME_GLOBAL_TIER1_1PAGE_USD.pdf"
    md_file = desktop_dir / "00_RESUME_GLOBAL_TIER1_USD.md"

    build_resume_global_2pages(str(pdf_2p))
    build_resume_global_1page(str(pdf_1p))
    build_resume_global_markdown(str(md_file))

    # Mirror to Currículos
    for src in [pdf_2p, pdf_1p, md_file]:
        dst = curriculos_dir / src.name
        shutil.copy2(src, dst)
        print(f"📋 Mirrored to {dst}")

if __name__ == "__main__":
    main()
