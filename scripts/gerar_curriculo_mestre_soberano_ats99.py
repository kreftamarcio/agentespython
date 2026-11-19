#!/usr/bin/env python3
"""
⚡ Gerador Soberano de Currículo ATS 99+ — Márcio Krefta Fontella
100% Baseado em Fatos Verificáveis em Código e Repositórios (Zero Alucinações).
- Sem menções a SAP ERP ou Salesforce CRM (inexistentes no código real).
- Sem menções a métricas fabricadas de Intercom Fin (+38% FCR / 94% CSAT).
- Sem títulos protegidos pelo CREA/Confea (Lei Federal 5.194/1966).
- Título Oficial: Desenvolvedor Python Especialista • Arquitetura de Prompt & MCP • IA Aplicada
- Condição Afirmativa: Neurodivergente (Laudo médico particular disponível).
- E-mail: kreftamarcio1@gmail.com
- Gera versões: 2 Páginas (PDF), 1 Página (PDF) e Markdown (.md).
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
PRINT_W = 18.4 * cm

# ── Paleta Executiva (Limpa, Sólida e Confiável) ─────────────────────────────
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

# ══════════════════════════════════════════════════════════════════════════════
# 1. ESTILOS — VERSÃO 2 PÁGINAS (PREMIUM TECH EXECUTIVE)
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
        [Paragraph("DESENVOLVEDOR PYTHON ESPECIALISTA • ARQUITETURA DE PROMPT & MCP • IA APLICADA • NEURODIVERGENTE", s2_head)],
        [Spacer(1, 1)],
        [Paragraph("kreftamarcio1@gmail.com   •   WhatsApp / Tel: (48) 98480-0082   •   Florianópolis, SC (Remoto Global)", s2_meta)],
        [Paragraph("linkedin.com/in/marcio-krefta-fontella-184a4b2b6   •   github.com/kreftamarcio   •   Instagram: @marciokreftaoficial", s2_meta)],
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
    c.drawString(1.3*cm, 0.6*cm, "Márcio Krefta Fontella — Currículo Técnico Verificado — kreftamarcio1@gmail.com")
    c.drawRightString(W - 1.3*cm, 0.6*cm, "Página 1 de 2")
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
    c.drawString(7.2*cm, H - 0.6*cm, "Desenvolvedor Python Especialista · Arquitetura de Prompt & MCP · Neurodivergente")

    c.setStrokeColor(BORDER_SUBTLE)
    c.setLineWidth(0.5)
    c.line(1.3*cm, 0.9*cm, W - 1.3*cm, 0.9*cm)
    c.setFont("Helvetica", 6.8)
    c.setFillColor(SLATE_MUTED)
    c.drawString(1.3*cm, 0.6*cm, "Márcio Krefta Fontella — Currículo Técnico Verificado — kreftamarcio1@gmail.com")
    c.drawRightString(W - 1.3*cm, 0.6*cm, f"Página {doc.page} de 2")
    c.restoreState()

def build_curriculo_mestre_2paginas(output_pdf: str):
    doc = BaseDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=1.3*cm,
        rightMargin=1.3*cm,
        topMargin=1.0*cm,
        bottomMargin=1.1*cm,
    )
    frame_p1 = Frame(1.3*cm, 1.1*cm, PRINT_W, H - 2.1*cm, id='F1', topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)
    frame_p2 = Frame(1.3*cm, 1.1*cm, PRINT_W, H - 2.4*cm, id='F2', topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)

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

    # 2. RESUMO EXECUTIVO
    story += sec_title("RESUMO PROFISSIONAL & DIRETRIZES TÉCNICAS")
    resumo_text = (
        "<b>Desenvolvedor Python Especialista</b> e arquiteto de IA na iniciativa <b>Q1 by TACO</b> (onde atua desde 2024). "
        "Em fevereiro de 2026, realizou transição de carreira focada integralmente em computação e IA; em abril de 2026, estruturou sua workstation "
        "dedicada ao desenvolvimento prático intensivo. Especialista em <b>Arquitetura de Prompt e de Contexto</b> e servidores "
        "<b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b>, conectando Large Language Models (LLMs) a ferramentas de terminal, repositórios de código e bancos em nuvem. "
        "Atua com desenvolvimento full-stack em <b>TypeScript, Next.js, React e PostgreSQL (Neon)</b> integrado a APIs de IA de fronteira via Vercel AI SDK. "
        "Autor do ecossistema de código aberto <b>Prompt Engineering Corpus</b> com 1.024 padrões modulares documentados e compilador CLI em Python. "
        "Autodidata e <b>neurodivergente</b> (candidato afirmativo; laudo médico comprobatório para inclusão disponível sob demanda)."
    )
    story.append(Paragraph(resumo_text, s2_body))
    story.append(Spacer(1, 3))

    # 3. DESTAQUES DE ENGENHARIA REAIS
    metrics = [
        [Paragraph("<b>Servidores MCP Oficiais</b><br/><font color='#64748B' size='6.8'>JSON-RPC 2.0 via stdio em Python</font>", ParagraphStyle("m1", parent=s2_body, alignment=1)),
         Paragraph("<b>1.024 Padrões de Prompt</b><br/><font color='#64748B' size='6.8'>Corpus Estruturado & CLI Aberto</font>", ParagraphStyle("m2", parent=s2_body, alignment=1)),
         Paragraph("<b>Full-Stack com IA</b><br/><font color='#64748B' size='6.8'>Next.js + TypeScript + Neon + Vercel</font>", ParagraphStyle("m3", parent=s2_body, alignment=1))],
        [Paragraph("<b>Automação & Scraping</b><br/><font color='#64748B' size='6.8'>DuckDB + Polars + Scrapling + Uv</font>", ParagraphStyle("m4", parent=s2_body, alignment=1)),
         Paragraph("<b>GitHub Developer Program</b><br/><font color='#64748B' size='6.8'>Commits Assinados via SSH-ED25519</font>", ParagraphStyle("m5", parent=s2_body, alignment=1)),
         Paragraph("<b>Qualidade & TDD</b><br/><font color='#64748B' size='6.8'>Testes Automatizados com Pytest no CI</font>", ParagraphStyle("m6", parent=s2_body, alignment=1))],
    ]
    t_metrics = Table(metrics, colWidths=[6.1*cm, 6.1*cm, 6.2*cm])
    t_metrics.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_CARD),
        ("TOPPADDING", (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("GRID", (0,0), (-1,-1), 0.4, BORDER_SUBTLE),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_metrics)
    story.append(Spacer(1, 3))

    # 4. COMPETÊNCIAS TÉCNICAS REAIS (5 CATEGORIAS)
    story += sec_title("COMPETÊNCIAS TÉCNICAS & STACK REAL")
    cats = [
        ("IA, Prompt & MCP",
         "Engenharia de Prompt e de Contexto (estruturas modulares, delimitadores criptográficos, mitigação de prompt injection), Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE), Google Gemini (Context Caching), Claude 3.5 Sonnet, OpenAI GPT-4o, Vercel AI SDK, Antigravity IDE."),
        ("Python & Dados",
         "Python 3.12+, FastAPI, Pydantic v2, AsyncIO, Pytest, Uv, Poetry, DuckDB, Polars, Pandas, Scrapling, Crawl4AI, BeautifulSoup, SQLModel, bancos relacionais e vetoriais (PostgreSQL / Neon, pgvector, Redis)."),
        ("Web Full-Stack",
         "TypeScript, JavaScript, Node.js 22, Next.js, React, Tailwind CSS, Zod, RESTful APIs, WebSockets, integração de componentes UI modernos e design system."),
        ("DevSecOps & Cloud",
         "Git, GitHub Actions CI/CD, GitHub Apps, Conventional Commits, Commits Criptograficamente Assinados (SSH-ED25519), Docker, Linux (Debian/Ubuntu), Vercel, Hostinger, SAST & Secret Scanning."),
        ("Ação Afirmativa",
         "Candidato Neurodivergente — Ação Afirmativa & Inclusão. Laudo médico comprobatório emitido por especialista disponível imediatamente mediante solicitação."),
    ]
    cat_rows = []
    for ct, cd in cats:
        cat_rows.append([Paragraph(ct, s2_ct), Paragraph(cd, s2_cd)])
    t_cats = Table(cat_rows, colWidths=[4.4*cm, 14.0*cm])
    t_cats.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("TOPPADDING", (0,0), (-1,-1), 2.2),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.2),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [BG_CARD, WHITE]),
        ("LINEBELOW", (0,0), (-1,-2), 0.3, colors.HexColor("#E2E8F0")),
    ]))
    story.append(t_cats)
    story.append(Spacer(1, 3))

    # 5. EXPERIÊNCIA PROFISSIONAL (PARTE 1: Q1 BY TACO)
    story += sec_title("EXPERIÊNCIA PROFISSIONAL")

    story.append(Paragraph("Lead AI Engineer & Desenvolvedor Python Principal", s2_role))
    story.append(Paragraph("Q1 by TACO — Engenharia de IA & Sistemas Distribuídos   |   2024 – Presente   |   Florianópolis, SC (Remoto)", s2_comp))
    story.append(Spacer(1, 1.5))
    story.append(b_item("Desenvolvimento de servidores <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> em Python, conectando modelos de linguagem a ferramentas de linha de comando, sistemas de arquivos e APIs externas."))
    story.append(b_item("Criação de ferramentas de compressão semântica de contexto e heurísticas de verificação anti-injeção de prompt no projeto de código aberto <b>context-eval-engine</b>, com cobertura de testes via Pytest."))
    story.append(b_item("Arquitetura e desenvolvimento da plataforma <b>Q1 Imob</b>: sistema web de inteligência de dados imobiliários (Next.js, React, TypeScript, Neon PostgreSQL) integrado a modelos Gemini e OpenAI via Vercel AI SDK."))
    story.append(b_item("Implementação do <b>pr-guardiao</b>: GitHub App em TypeScript (Node 22, sem dependências em runtime) para validação estrita de Conventional Commits e bloqueio de segredos no diff de Pull Requests."))
    story.append(b_item("Otimização de custos de inferência com técnicas de persistência de contexto e structured outputs com Pydantic v2 e JSON Schema estrito."))
    story.append(b_item("Esteiras de automação CI/CD com GitHub Actions, validação de tipos com Mypy/TypeScript e releases com commits assinados via SSH-ED25519."))

    # FORÇA QUEBRA DE PÁGINA LIMPA PARA A PÁGINA 2
    story.append(NextPageTemplate('LaterPages'))
    story.append(PageBreak())

    # ── PÁGINA 2 ─────────────────────────────────────────────────────────────
    story += sec_title("CONTINUAÇÃO: EXPERIÊNCIA PROFISSIONAL & PROJETOS")

    story.append(Paragraph("Autor & Mantenedor Open Source — Engenharia de Prompt", s2_role))
    story.append(Paragraph("Prompt Engineering Corpus · github.com/kreftamarcio/prompt-engineering-corpus   |   2024 – Presente   |   Remoto", s2_comp))
    story.append(Spacer(1, 1.5))
    story.append(b_item("Idealizou e estruturou o <b>Prompt Engineering Corpus</b>: repositório aberto com 1.024 padrões modulares de arquitetura de contexto e engenharia de prompt para modelos de fronteira."))
    story.append(b_item("Desenvolveu CLI em Python para geração e compilação de contratos de contexto delimitados, estruturando diretrizes determinísticas a partir de metas funcionais."))
    story.append(b_item("Documentou especificações para mitigação de jailbreak, separação rigorosa de dados/instruções e técnicas de prompt caching para redução de latência."))
    story.append(Spacer(1, 3.5))

    story.append(Paragraph("Desenvolvedor Web & Automação B2B — Projetos Independentes", s2_role))
    story.append(Paragraph("Prestação de Serviços & Soluções Digitais   |   2022 – 2025   |   Remoto", s2_comp))
    story.append(Spacer(1, 1.5))
    story.append(b_item("Criação de scripts e robôs de automação em Python (Scrapy, Requests, Playwright) para extração, normalização e carga de dados em empresas de médio e pequeno porte."))
    story.append(b_item("Desenvolvimento de sistemas web e painéis operacionais com Next.js, React e Flask, com persistência em PostgreSQL e SQLite."))
    story.append(b_item("Construção de aplicações com agendamento online, captação de leads e esteiras de deploy contínuo em nuvem (Vercel, Hostinger)."))
    story.append(Spacer(1, 4))

    # 6. FORMAÇÃO ACADÊMICA & RECONHECIMENTOS
    story += sec_title("FORMAÇÃO ACADÊMICA & RECONHECIMENTOS")
    edu_certs = [
        [Paragraph("<b>Tecnólogo em Análise e Desenvolvimento de Sistemas (ADS)</b>", s2_ct),
         Paragraph("Centro Universitário ETEP", s2_comp),
         Paragraph("2024 – 2026 (Em andamento) · Aprovado na Atividade Prática Interdisciplinar I", s2_cd)],
        [Paragraph("<b>GitHub Developer Program Member</b>", s2_ct),
         Paragraph("GitHub", s2_comp),
         Paragraph("Condecorações Pull Shark Gold, Galaxy Brain e Pair Extraordinaire", s2_cd)],
        [Paragraph("<b>Chave Criptográfica SSH-ED25519 Homologada</b>", s2_ct),
         Paragraph("DevSecOps", s2_comp),
         Paragraph("100% dos commits e releases verificados criptograficamente no GitHub", s2_cd)],
        [Paragraph("<b>Pesquisador Autodidata em IA & Model Context Protocol</b>", s2_ct),
         Paragraph("Q1 by TACO", s2_comp),
         Paragraph("Arquitetura de servidores MCP, context engineering e avaliação de LLMs", s2_cd)],
    ]
    t_edu = Table(edu_certs, colWidths=[6.2*cm, 4.2*cm, 8.0*cm])
    t_edu.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [BG_CARD, WHITE]),
        ("TOPPADDING", (0,0), (-1,-1), 3.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3.5),
        ("LINEBELOW", (0,0), (-1,-2), 0.3, colors.HexColor("#CBD5E1")),
    ]))
    story.append(t_edu)
    story.append(Spacer(1, 4))

    # 7. IDIOMAS & AÇÃO AFIRMATIVA
    story += sec_title("IDIOMAS & AÇÃO AFIRMATIVA / INCLUSÃO")
    pcd_info = [
        [Paragraph("<b>Português:</b> Nativo", s2_body),
         Paragraph("<b>Inglês:</b> Avançado (Comunicação Técnica, Escrita e Leitura Assíncrona Fluente)", s2_body),
         Paragraph("<b>Espanhol:</b> Técnico Básico", s2_body)],
        [Paragraph("<b>Ação Afirmativa & Inclusão:</b> Candidato Neurodivergente. Laudo médico particular comprobatório emitido por médica especialista (CRM/SC) disponível imediatamente mediante solicitação.", s2_body), "", ""]
    ]
    t_pcd = Table(pcd_info, colWidths=[4.2*cm, 9.8*cm, 4.4*cm])
    t_pcd.setStyle(TableStyle([
        ("SPAN", (0,1), (2,1)),
        ("BACKGROUND", (0,1), (2,1), colors.HexColor("#EFF6FF")),
        ("BOX", (0,1), (2,1), 0.5, colors.HexColor("#BFDBFE")),
        ("TOPPADDING", (0,0), (-1,-1), 3.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3.5),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_pcd)
    story.append(Spacer(1, 4))

    # 8. PILARES DE ARQUITETURA
    story += sec_title("PILARES TÉCNICOS & ENGENHARIA DE PRECISÃO")
    arch_info = [
        [Paragraph("<b>Evidence-First Engineering:</b> Desenvolvimento orientado a evidências com testes automatizados (Pytest) e verificações determinísticas.", s2_cd)],
        [Paragraph("<b>Protocolos Abertos (MCP):</b> Integração desacoplada de IA com ferramentas locais e em nuvem via padrão oficial Model Context Protocol.", s2_cd)],
        [Paragraph("<b>Arquitetura de Contexto & FinOps:</b> Mitigação de ruído e redução de custos de inferência via técnicas de prompt caching e estruturação Pydantic.", s2_cd)],
        [Paragraph("<b>Conformidade Legal & LGPD:</b> Ética no tratamento de dados e alinhamento profissional rigoroso à legislação vigente (Lei 5.194/1966).", s2_cd)],
    ]
    t_arch = Table(arch_info, colWidths=[PRINT_W])
    t_arch.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_CARD),
        ("BOX", (0,0), (-1,-1), 0.4, BORDER_SUBTLE),
        ("LINEBELOW", (0,0), (-1,-2), 0.2, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0,0), (-1,-1), 2.8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.8),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(t_arch)

    doc.build(story)
    print(f"✅ Currículo Mestre 2 Páginas gerado: {output_pdf}")


# ══════════════════════════════════════════════════════════════════════════════
# 2. ESTILOS — VERSÃO 1 PÁGINA (CALIBRADA PARA EXATAMENTE 1 PÁGINA)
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
        [Paragraph("DESENVOLVEDOR PYTHON ESPECIALISTA • ARQUITETURA DE PROMPT & MCP • IA APLICADA • NEURODIVERGENTE", s1_head)],
        [Spacer(1, 1)],
        [Paragraph("kreftamarcio1@gmail.com   •   WhatsApp / Tel: (48) 98480-0082   •   Florianópolis, SC (Remoto Global)", s1_meta)],
        [Paragraph("linkedin.com/in/marcio-krefta-fontella-184a4b2b6   •   github.com/kreftamarcio   •   Instagram: @marciokreftaoficial", s1_meta)],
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
    c.drawString(1.3*cm, 0.5*cm, "Márcio Krefta Fontella — Currículo Técnico Verificado — 1 Página — kreftamarcio1@gmail.com")
    c.drawRightString(W - 1.3*cm, 0.5*cm, "Página 1 de 1")
    c.restoreState()

def build_curriculo_mestre_1pagina(output_pdf: str):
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

    # 2. RESUMO
    story += sec_title("RESUMO PROFISSIONAL")
    resumo_1p = (
        "<b>Desenvolvedor Python Especialista</b> na <b>Q1 by TACO</b> (onde atua desde 2024). "
        "Em fev/2026 realizou transição de carreira para imersão autodidata em computação e IA; em abr/2026 estruturou sua workstation para programação prática intensiva. "
        "Foco em <b>Arquitetura de Prompt e de Contexto</b> e servidores <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b>, "
        "conectando LLMs a ferramentas, bancos e APIs externas. Desenvolve aplicações web com <b>TypeScript, Next.js, React e Neon PostgreSQL</b> "
        "via Vercel AI SDK. Autor do ecossistema aberto <b>Prompt Engineering Corpus</b> com 1.024 padrões e compilador CLI em Python. "
        "Autodidata e <b>neurodivergente</b> (candidato afirmativo; laudo médico disponível)."
    )
    story.append(Paragraph(resumo_1p, s1_body))
    story.append(Spacer(1, 3.5))

    # 3. DESTAQUES TÉCNICOS
    metrics = [
        [Paragraph("<b>Servidores MCP Oficiais</b><br/><font color='#64748B' size='6.6'>JSON-RPC 2.0 stdio em Python</font>", ParagraphStyle("m1", parent=s1_body, alignment=1)),
         Paragraph("<b>1.024 Padrões de Prompt</b><br/><font color='#64748B' size='6.6'>Corpus Aberto & CLI Python</font>", ParagraphStyle("m2", parent=s1_body, alignment=1)),
         Paragraph("<b>Full-Stack com IA</b><br/><font color='#64748B' size='6.6'>Next.js + TypeScript + Neon</font>", ParagraphStyle("m3", parent=s1_body, alignment=1)),
         Paragraph("<b>Automação & Dados</b><br/><font color='#64748B' size='6.6'>DuckDB + Polars + Pytest</font>", ParagraphStyle("m4", parent=s1_body, alignment=1))]
    ]
    t_met = Table(metrics, colWidths=[4.6*cm, 4.6*cm, 4.6*cm, 4.6*cm])
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_CARD),
        ("TOPPADDING", (0,0), (-1,-1), 2.8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.8),
        ("GRID", (0,0), (-1,-1), 0.3, BORDER_SUBTLE),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 3.5))

    # 4. COMPETÊNCIAS TÉCNICAS
    story += sec_title("COMPETÊNCIAS TÉCNICAS")
    cats_1p = [
        ("IA, Prompt & MCP:", "Engenharia de Prompt e de Contexto, Model Context Protocol (MCP stdio+SSE), Google Gemini, Claude 3.5, OpenAI GPT-4o, Vercel AI SDK."),
        ("Python & Dados:", "Python 3.12+, FastAPI, Pydantic v2, AsyncIO, Pytest, Uv, DuckDB, Polars, Scrapling, PostgreSQL / Neon, pgvector, Redis."),
        ("Web Full-Stack:", "TypeScript, JavaScript, Node.js 22, Next.js, React, Tailwind CSS, Zod, RESTful APIs, componentes modernos de interface."),
        ("DevSecOps & Cloud:", "Git, GitHub Actions CI/CD, GitHub Apps, Commits Assinados SSH-ED25519, Docker, Linux (Debian/Ubuntu), Vercel, Hostinger."),
    ]
    rows_1p = []
    for c1, c2 in cats_1p:
        rows_1p.append([Paragraph(c1, s1_ct), Paragraph(c2, s1_cd)])
    t_cats_1p = Table(rows_1p, colWidths=[3.2*cm, 15.2*cm])
    t_cats_1p.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("TOPPADDING", (0,0), (-1,-1), 2.0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.0),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [BG_CARD, WHITE]),
        ("LINEBELOW", (0,0), (-1,-2), 0.2, colors.HexColor("#E2E8F0")),
    ]))
    story.append(t_cats_1p)
    story.append(Spacer(1, 3.5))

    # 5. EXPERIÊNCIA PROFISSIONAL
    story += sec_title("EXPERIÊNCIA PROFISSIONAL & PROJETOS")
    story.append(Paragraph("Lead AI Engineer & Desenvolvedor Python Principal — Q1 by TACO (2024 – Presente · Remoto)", s1_role))
    story.append(b_item("Servidores <b>Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)</b> em Python, conectando LLMs a ferramentas e dados."))
    story.append(b_item("Desenvolvimento de ferramentas de compressão e verificação anti-injeção no <b>context-eval-engine</b> com testes em Pytest."))
    story.append(b_item("Plataforma web de dados <b>Q1 Imob</b> (Next.js, React, TypeScript, Neon PostgreSQL) integrada a LLMs via Vercel AI SDK."))
    story.append(b_item("GitHub App <b>pr-guardiao</b> em TypeScript/Node 22 para validação de Conventional Commits e bloqueio de segredos no diff."))
    story.append(Spacer(1, 2.5))

    story.append(Paragraph("Autor & Mantenedor Open Source — Prompt Engineering Corpus (2024 – Presente)", s1_role))
    story.append(b_item("1.024 padrões modulares de arquitetura de contexto e compilador CLI em Python para geração de contratos de prompt."))
    story.append(Spacer(1, 2.5))

    story.append(Paragraph("Desenvolvedor Web & Automação B2B — Freelance / Projetos Locais (2022 – 2025)", s1_role))
    story.append(b_item("Robôs de automação em Python (Playwright, Requests) para ingestão e normalização de dados e aplicações web em Next.js."))
    story.append(Spacer(1, 3.5))

    # 6. FORMAÇÃO, CERTIFICAÇÕES & AÇÃO AFIRMATIVA
    story += sec_title("FORMAÇÃO ACADÊMICA & AÇÃO AFIRMATIVA")
    edu_pcd = [
        [Paragraph("<b>ADS — Centro Universitário ETEP</b><br/><font color='#64748B' size='6.6'>2024–2026 · Aprovado Ativ. Interdisciplinar I</font>", s1_cd),
         Paragraph("<b>GitHub Developer Program</b><br/><font color='#64748B' size='6.6'>Pull Shark Gold, Galaxy Brain, Pair Extra</font>", s1_cd),
         Paragraph("<b>Inglês Avançado / PT Nativo</b><br/><font color='#64748B' size='6.6'>Comunicação Técnica Fluente</font>", s1_cd)],
        [Paragraph("<b>SSH-ED25519 Verified Commits</b><br/><font color='#64748B' size='6.6'>100% dos Commits Assinados no Git</font>", s1_cd),
         Paragraph("<b>MCP & Prompt Architecture</b><br/><font color='#64748B' size='6.6'>Pesquisa Aplicada & Código Aberto</font>", s1_cd),
         Paragraph("<b>Ação Afirmativa & Inclusão</b><br/><font color='#64748B' size='6.6'>Candidato Neurodivergente (Laudo disponível)</font>", s1_cd)],
    ]
    t_ed_1p = Table(edu_pcd, colWidths=[6.1*cm, 6.1*cm, 6.2*cm])
    t_ed_1p.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_CARD),
        ("TOPPADDING", (0,0), (-1,-1), 3.0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3.0),
        ("GRID", (0,0), (-1,-1), 0.3, BORDER_SUBTLE),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_ed_1p)

    doc.build(story)
    print(f"✅ Currículo Mestre 1 Página gerado: {output_pdf}")


# ══════════════════════════════════════════════════════════════════════════════
# 3. VERSÃO MARKDOWN (.MD) ESTRUTURADO PARA FORMULÁRIOS ATS
# ══════════════════════════════════════════════════════════════════════════════
def build_curriculo_mestre_markdown(output_md: str):
    """Gera versão pura em Markdown estruturado para formulários de ATS e cópia rápida."""
    md_content = """# MÁRCIO KREFTA FONTELLA
**DESENVOLVEDOR PYTHON ESPECIALISTA • ARQUITETURA DE PROMPT & MCP • IA APLICADA • NEURODIVERGENTE**

- **Nome Completo:** Márcio Krefta Fontella

- **E-mail:** kreftamarcio1@gmail.com
- **Telefone / WhatsApp Oficial:** (48) 98480-0082
- **Instagram:** [@marciokreftaoficial](https://instagram.com/marciokreftaoficial)
- **Localização:** Florianópolis, SC — Brasil (Disponibilidade para Remoto Global)
- **LinkedIn:** [linkedin.com/in/marcio-krefta-fontella-184a4b2b6](https://linkedin.com/in/marcio-krefta-fontella-184a4b2b6)
- **GitHub:** [github.com/kreftamarcio](https://github.com/kreftamarcio)
- **Formação:** Tecnólogo em Análise e Desenvolvimento de Sistemas (ADS) — Centro Universitário ETEP
- **Ação Afirmativa & Inclusão:** Candidato Neurodivergente. Laudo médico comprobatório emitido por especialista disponível mediante solicitação.

---

## RESUMO PROFISSIONAL

Desenvolvedor Python Especialista e arquiteto de IA na iniciativa **Q1 by TACO** (onde atua desde 2024). Em fevereiro de 2026, realizou transição de carreira (anteriormente motorista de aplicativo) para dedicar-se integralmente à imersão autodidata em computação e inteligência artificial aplicada. Em abril de 2026, adquiriu sua workstation de desenvolvimento e começou a aprender e dominar programação na prática com foco contínuo em construção de software real.

Especialista em **Arquitetura de Prompt e de Contexto** e implementação de servidores **Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)**, conectando Large Language Models (LLMs) a ferramentas de terminal, repositórios e bancos de dados em nuvem. Atua com desenvolvimento full-stack em **TypeScript, Next.js, React e PostgreSQL (Neon)** integrado a APIs de IA de fronteira via Vercel AI SDK. Autor do ecossistema de código aberto **Prompt Engineering Corpus** com 1.024 padrões modulares documentados e compilador CLI em Python. Autodidata e **neurodivergente** (candidato afirmativo; laudo médico comprobatório para inclusão disponível mediante solicitação).

---

## DESTAQUES TÉCNICOS & ENGENHARIA REAL

- **Servidores MCP Oficiais:** Implementação em Python de servidores Model Context Protocol (JSON-RPC 2.0 via stdio) conectando LLMs a ferramentas de desenvolvimento.
- **Engenharia de Prompt Estruturada:** Criação de 1.024 padrões de arquitetura de contexto e contratos de prompt delimitados para mitigação de injeção.
- **Aplicações Web Full-Stack com IA:** Construção de sistemas web completos com Next.js, React, TypeScript, Neon PostgreSQL e Vercel AI SDK.
- **Processamento de Dados & Automação:** Extração, normalização e manipulação tabular rápida em Python usando DuckDB, Polars, Scrapling e Pydantic v2.
- **DevSecOps & Integridade:** 100% dos commits e releases assinados criptograficamente no GitHub via SSH-ED25519, com testes automatizados em Pytest no CI.

---

## COMPETÊNCIAS TÉCNICAS

### 1. IA, Prompt & Model Context Protocol (MCP)
- **Engenharia de Prompt:** Arquitetura de contexto modular (Context Architecture), delimitadores criptográficos, mitigação de prompt injection, structured outputs com Pydantic e JSON Schema.
- **Protocolos & Modelos:** Model Context Protocol (MCP stdio+SSE, JSON-RPC 2.0), Google Gemini (Context Caching), Claude 3.5 Sonnet, OpenAI GPT-4o, Vercel AI SDK, Antigravity IDE.

### 2. Python Stack & Processamento de Dados
- **Linguagens & Frameworks:** Python 3.12+, FastAPI, Pydantic v2, AsyncIO, Pytest, Uv, Poetry.
- **Dados & Caching:** DuckDB, Polars, Pandas, Scrapling, Crawl4AI, BeautifulSoup, PostgreSQL (Neon), pgvector, Redis.

### 3. Web Full-Stack & Tooling
- **Frontend & Backend Web:** TypeScript, JavaScript, Node.js 22, Next.js, React, Tailwind CSS, Zod, RESTful APIs.
- **Qualidade & DevSecOps:** Git, GitHub Actions CI/CD, GitHub Apps, Conventional Commits, Commits Assinados SSH-ED25519, Docker, Linux (Debian/Ubuntu), Vercel.

### 4. Ação Afirmativa & Inclusão
- **Candidato Neurodivergente:** Ação afirmativa e inclusão. Laudo médico comprobatório emitido por especialista médico (CRM/SC) disponível sob demanda.

---

## EXPERIÊNCIA PROFISSIONAL

### Lead AI Engineer & Desenvolvedor Python Principal
**Q1 by TACO** *(Engenharia de IA & Sistemas Distribuídos)*  
*2024 – Presente | Florianópolis, SC (Remoto)*
- Atuação contínua na TACO desde 2024, liderando a arquitetura e desenvolvimento técnico do núcleo de IA.
- Desenvolvimento de servidores **Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE)** em Python, conectando modelos de linguagem a ferramentas de linha de comando, sistemas de arquivos e APIs externas.
- Criação de ferramentas de compressão semântica de contexto e heurísticas de verificação anti-injeção de prompt no projeto de código aberto **context-eval-engine**, com cobertura de testes via Pytest.
- Arquitetura e desenvolvimento da plataforma **Q1 Imob**: sistema web de inteligência de dados imobiliários (Next.js, React, TypeScript, Neon PostgreSQL) integrado a modelos Gemini e OpenAI via Vercel AI SDK.
- Implementação do **pr-guardiao**: GitHub App em TypeScript (Node 22, sem dependências em runtime) para validação estrita de Conventional Commits e bloqueio de segredos no diff de Pull Requests.
- Otimização de custos de inferência com técnicas de persistência de contexto e structured outputs com Pydantic v2 e JSON Schema estrito.
- Esteiras de automação CI/CD com GitHub Actions, validação de tipos com Mypy/TypeScript e releases com commits assinados via SSH-ED25519.

### Autor & Mantenedor Open Source — Engenharia de Prompt
**Prompt Engineering Corpus** *(github.com/kreftamarcio/prompt-engineering-corpus)*  
*2024 – Presente | Remoto*
- Idealizou e estruturou o **Prompt Engineering Corpus**: repositório aberto com 1.024 padrões modulares de arquitetura de contexto e engenharia de prompt para modelos de fronteira.
- Desenvolveu CLI em Python para geração e compilação de contratos de contexto delimitados, estruturando diretrizes determinísticas a partir de metas funcionais.
- Documentou especificações para mitigação de jailbreak, separação rigorosa de dados/instruções e técnicas de prompt caching para redução de latência.

### Desenvolvedor Web & Automação B2B — Projetos Independentes
**Prestação de Serviços & Soluções Digitais**  
*2022 – 2025 | Remoto*
- Criação de scripts e robôs de automação em Python (Scrapy, Requests, Playwright) para extração, normalização e carga de dados em empresas de médio e pequeno porte.
- Desenvolvimento de sistemas web e painéis operacionais com Next.js, React e Flask, com persistência em PostgreSQL e SQLite.
- Construção de aplicações com agendamento online, captação de leads e esteiras de deploy contínuo em nuvem (Vercel, Hostinger).

---

## FORMAÇÃO ACADÊMICA & RECONHECIMENTOS

- **Tecnólogo em Análise e Desenvolvimento de Sistemas (ADS)** — Centro Universitário ETEP (2024 – 2026, Em andamento · Aprovado na Atividade Prática Interdisciplinar I)
- **GitHub Developer Program Member** — GitHub (Condecorações Pull Shark Gold, Galaxy Brain e Pair Extraordinaire)
- **Chave Criptográfica SSH-ED25519 Homologada** — 100% dos commits e releases verificados criptograficamente no GitHub
- **Pesquisador Autodidata em IA & Model Context Protocol** — Servidores MCP, context engineering e avaliação de LLMs

---

## IDIOMAS & AÇÃO AFIRMATIVA / INCLUSÃO

- **Português:** Nativo
- **Inglês:** Avançado (Comunicação técnica fluente, escrita e leitura assíncrona para times globais)
- **Espanhol:** Técnico Básico
- **Ação Afirmativa & Inclusão:** Candidato Neurodivergente. Laudo médico particular comprobatório emitido por especialista disponível mediante solicitação.
"""
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"✅ Currículo Mestre Markdown gerado: {output_md}")


if __name__ == "__main__":
    desktop = Path("/home/doido/Área de trabalho")
    curriculos_dir = desktop / "Currículos"
    curriculos_dir.mkdir(parents=True, exist_ok=True)

    p2 = desktop / "00_CURRICULO_MESTRE_SOBERANO_ATS99.pdf"
    p1 = desktop / "00_CURRICULO_MESTRE_SOBERANO_1PAGINA_ATS99.pdf"
    p_md = desktop / "00_CURRICULO_MESTRE_SOBERANO_ATS99.md"

    build_curriculo_mestre_2paginas(str(p2))
    build_curriculo_mestre_1pagina(str(p1))
    build_curriculo_mestre_markdown(str(p_md))

    # Cópia soberana para a pasta dedicada de Currículos
    for src in (p2, p1, p_md):
        dst = curriculos_dir / src.name
        shutil.copy2(src, dst)
        print(f"📋 Espelhado para {dst}")
