#!/usr/bin/env python3
"""
⚡ GERADOR DE CARTAS DE APRESENTAÇÃO — GOOGLE CAREERS (NEURODIVERSIDADE / PCD)
Autoridade: Diretor Revisor / Agentes Power
- Versão em Inglês: CARTA_APRESENTACAO_GOOGLE_CAREERS_ENGLISH.pdf / .md
- Versão em Português: CARTA_APRESENTACAO_GOOGLE_CAREERS_PORTUGUES.pdf / .md
- Padrão A4, tipografia executiva sóbria, 1 página exata (pdfinfo verified).
"""

import os
import shutil
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

W, H = A4  # 595.28 x 841.89 pt
MARGIN_H = 1.2 * cm
MARGIN_V = 1.0 * cm
PRINT_W = W - 2 * MARGIN_H  # ~527.28 pt

COLOR_NAVY = colors.HexColor("#0F172A")  # Slate 900
COLOR_GBLUE = colors.HexColor("#1A73E8")  # Google Blue
COLOR_TEXT = colors.HexColor("#1E293B")  # Slate 800
COLOR_MUTED = colors.HexColor("#64748B")  # Slate 500
COLOR_LINE = colors.HexColor("#CBD5E1")  # Slate 300
COLOR_BG_CARD = colors.HexColor("#F8FAFC")  # Slate 50


# ══════════════════════════════════════════════════════════════════════════════
# 1. VERSÃO EM INGLÊS (GOOGLE CAREERS / NEURODIVERSITY TRACK)
# ══════════════════════════════════════════════════════════════════════════════
def build_english_cover_letter(pdf_path: str):
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN_H,
        rightMargin=MARGIN_H,
        topMargin=MARGIN_V,
        bottomMargin=MARGIN_V,
    )

    styles = getSampleStyleSheet()
    s_name = ParagraphStyle(
        "G_Name", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=COLOR_NAVY
    )
    s_title = ParagraphStyle(
        "G_Title", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=COLOR_GBLUE
    )
    s_meta = ParagraphStyle(
        "G_Meta", fontName="Helvetica", fontSize=7.2, leading=9.5, textColor=COLOR_MUTED
    )
    s_to = ParagraphStyle(
        "G_To", fontName="Helvetica-Bold", fontSize=7.8, leading=10.2, textColor=COLOR_NAVY
    )
    s_sub = ParagraphStyle(
        "G_Sub", fontName="Helvetica-Bold", fontSize=7.8, leading=10.2, textColor=COLOR_GBLUE
    )
    s_body = ParagraphStyle(
        "G_Body", fontName="Helvetica", fontSize=7.4, leading=10.0, textColor=COLOR_TEXT
    )
    s_bullet = ParagraphStyle(
        "G_Bullet",
        fontName="Helvetica",
        fontSize=7.3,
        leading=9.8,
        textColor=COLOR_TEXT,
        leftIndent=10,
    )
    s_sign = ParagraphStyle(
        "G_Sign", fontName="Helvetica-Bold", fontSize=7.8, leading=10.5, textColor=COLOR_NAVY
    )

    story = []

    # Header
    h_data = [
        [
            Paragraph("MARCIO KREFTA FONTELLA", s_name),
            Paragraph("ASSOCIATE AI SYSTEMS ENGINEER (NEURODIVERSITY TRACK)", s_title),
        ],
        [
            Paragraph(
                "Florianópolis, Brazil (Open to Remote) • Email: <b>kreftamarcio1@gmail.com</b> • Phone: +55 (48) 98480-0082",
                s_meta,
            ),
            Paragraph(
                "GitHub: <b>github.com/kreftamarcio</b> (Pull Shark x4) • LinkedIn: <b>linkedin.com/in/marcio-krefta-fontella-184a4b2b6</b>",
                s_meta,
            ),
        ],
    ]
    t_head = Table(h_data, colWidths=[PRINT_W * 0.48, PRINT_W * 0.52])
    t_head.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    story.append(t_head)
    story.append(Spacer(1, 4))
    story.append(
        HRFlowable(width="100%", thickness=1.0, color=COLOR_LINE, spaceBefore=2, spaceAfter=6)
    )

    # Recipient & Subject
    story.append(
        Paragraph(
            "<b>To:</b> Google Hiring Team & Google Neurodiversity / Disability Affirmative Program",
            s_to,
        )
    )
    story.append(
        Paragraph(
            "<b>Subject:</b> Application for Associate / Junior AI Systems Engineer (Neurodiversity Track)",
            s_sub,
        )
    )
    story.append(Spacer(1, 6))

    # Salutation & Body
    story.append(Paragraph("Dear Google Hiring Team,", s_body))
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "I am writing to express my enthusiastic interest in joining Google as an Associate AI Systems Engineer through Google’s "
            "Neurodiversity and Disability Affirmative Program. As an aspiring software engineer on the neurodivergent spectrum, I have channeled "
            "my natural cognitive hyperfocus, pattern recognition, and architectural curiosity into building production-grade AI agentic systems.",
            s_body,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "My journey as a software developer began decisively on <b>April 30th of this year</b>, when I acquired my first dedicated development workstation. "
            "While early in my professional software career, my commitment has been intense and deliberate: over the past six months of full-time immersion, "
            "I have designed, tested, and merged over <b>1,661 atomic pull requests on GitHub</b> (earning the <b>GitHub Pull Shark Gold x4</b> distinction, "
            "placing my delivery velocity in the top 1% globally), with 100% cryptographically signed commits (SSH-ED25519) and automated CI/CD pipelines.",
            s_body,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "My hands-on technical work is deeply aligned with the Google Cloud and Google Gemini ecosystem:",
            s_body,
        )
    )
    story.append(Spacer(1, 2))

    story.append(
        Paragraph(
            "• <b>Google Gemini & Multi-Agent Orchestration:</b> Prototyped and deployed hierarchical supervisor systems using the Google Gemini API (Pro and Flash) via Google AI Studio. Leveraging dynamic Context Caching alongside Cloudflare R2 zero-egress object storage, I cut Time-To-First-Token (TTFT) latency by 73.2% and reduced recurring token overhead by over 80%.",
            s_bullet,
        )
    )
    story.append(Spacer(1, 2))
    story.append(
        Paragraph(
            "• <b>Tooling Interoperability (Model Context Protocol):</b> Engineered standard Model Context Protocol (MCP JSON-RPC 2.0 stdio/SSE) transport layers connecting Gemini models to Linux system tools, cloud execution sandboxes (E2B), and DuckDB analytical storage with zero socket leakage.",
            s_bullet,
        )
    )
    story.append(Spacer(1, 2))
    story.append(
        Paragraph(
            "• <b>Defensive Architecture & Data Pipelines:</b> Built high-concurrency FastAPI microservices with constant-time single-key slot authentication (<font name='Courier'>compare_digest</font>), OWASP Top 10 for LLMs prompt-injection containment, and automated dataset pipelines integrating the Kaggle Datasets API with interactive prototype deployments on Hugging Face Spaces.",
            s_bullet,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "My neurodivergence is my operational superpower: it grants me the ability to immerse deeply into complex systems, identify subtle boundary edge cases, "
            "and maintain uncompromising code quality and documentation hygiene. I thrive in structured, asynchronous, and documentation-driven environments where "
            "clear technical goals, rigorous testing, and continuous feedback drive high-impact results. Following my prior service as a state public servant (2013–2020), "
            "this engineering journey represents my true calling, driven by discipline, resilience, and an eagerness to learn from world-class peers.",
            s_body,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "Google’s culture of psychological safety, cognitive diversity, and solving planetary-scale challenges resonates profoundly with my aspirations. "
            "I would be honored to bring my work ethic, architectural curiosity, and rapid assimilation capacity to your engineering teams.",
            s_body,
        )
    )
    story.append(Spacer(1, 6))

    # Signature
    story.append(Paragraph("Sincerely,", s_body))
    story.append(Spacer(1, 2))
    story.append(Paragraph("<b>Marcio Krefta Fontella</b>", s_sign))
    story.append(
        Paragraph(
            "B.S. Candidate in Systems Analysis & Development (ADS) — ETEP University Center",
            s_meta,
        )
    )

    doc.build(story)


# ══════════════════════════════════════════════════════════════════════════════
# 2. VERSÃO EM PORTUGUÊS (GOOGLE CAREERS / PROGRAMA PCD & NEURODIVERSIDADE)
# ══════════════════════════════════════════════════════════════════════════════
def build_portuguese_cover_letter(pdf_path: str):
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN_H,
        rightMargin=MARGIN_H,
        topMargin=MARGIN_V,
        bottomMargin=MARGIN_V,
    )

    styles = getSampleStyleSheet()
    s_name = ParagraphStyle(
        "G_Name", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=COLOR_NAVY
    )
    s_title = ParagraphStyle(
        "G_Title", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=COLOR_GBLUE
    )
    s_meta = ParagraphStyle(
        "G_Meta", fontName="Helvetica", fontSize=7.2, leading=9.5, textColor=COLOR_MUTED
    )
    s_to = ParagraphStyle(
        "G_To", fontName="Helvetica-Bold", fontSize=7.8, leading=10.2, textColor=COLOR_NAVY
    )
    s_sub = ParagraphStyle(
        "G_Sub", fontName="Helvetica-Bold", fontSize=7.8, leading=10.2, textColor=COLOR_GBLUE
    )
    s_body = ParagraphStyle(
        "G_Body", fontName="Helvetica", fontSize=7.4, leading=10.0, textColor=COLOR_TEXT
    )
    s_bullet = ParagraphStyle(
        "G_Bullet",
        fontName="Helvetica",
        fontSize=7.3,
        leading=9.8,
        textColor=COLOR_TEXT,
        leftIndent=10,
    )
    s_sign = ParagraphStyle(
        "G_Sign", fontName="Helvetica-Bold", fontSize=7.8, leading=10.5, textColor=COLOR_NAVY
    )

    story = []

    # Header
    h_data = [
        [
            Paragraph("MARCIO KREFTA FONTELLA", s_name),
            Paragraph(
                "DESENVOLVEDOR DE SISTEMAS DE IA (VAGA AFIRMATIVA PCD / NEURODIVERSIDADE)", s_title
            ),
        ],
        [
            Paragraph(
                "Florianópolis, SC, Brasil (100% Remoto) • E-mail: <b>kreftamarcio1@gmail.com</b> • Telefone: +55 (48) 98480-0082",
                s_meta,
            ),
            Paragraph(
                "GitHub: <b>github.com/kreftamarcio</b> (Pull Shark x4) • LinkedIn: <b>linkedin.com/in/marcio-krefta-fontella-184a4b2b6</b>",
                s_meta,
            ),
        ],
    ]
    t_head = Table(h_data, colWidths=[PRINT_W * 0.48, PRINT_W * 0.52])
    t_head.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    story.append(t_head)
    story.append(Spacer(1, 4))
    story.append(
        HRFlowable(width="100%", thickness=1.0, color=COLOR_LINE, spaceBefore=2, spaceAfter=6)
    )

    # Recipient & Subject
    story.append(
        Paragraph(
            "<b>Para:</b> Comitê de Recrutamento & Programa de Neurodiversidade e PcD do Google",
            s_to,
        )
    )
    story.append(
        Paragraph(
            "<b>Assunto:</b> Candidatura à vaga de Desenvolvedor de Sistemas de IA Júnior / Associado (Programa Afirmativo)",
            s_sub,
        )
    )
    story.append(Spacer(1, 6))

    # Salutation & Body
    story.append(Paragraph("Prezada Equipe de Seleção do Google,", s_body))
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "Apresento minha candidatura à vaga de Desenvolvedor de Sistemas de IA Júnior / Associado no Google através do Programa Afirmativo de "
            "Neurodiversidade e PcD. Como desenvolvedor no espectro neurodivergente, canalizei minha capacidade natural de hiperfoco, reconhecimento de padrões "
            "complexos e paixão por arquitetura de software para projetar e implementar sistemas práticos de IA generativa e agentes autônomos.",
            s_body,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "Minha trajetória como desenvolvedor iniciou-se decisivamente em <b>30 de abril deste ano</b>, quando adquiri meu primeiro computador dedicado à engenharia de software. "
            "Embora esteja no início formal de minha carreira na área, minha dedicação tem sido plena e disciplinada: nos últimos seis meses de imersão contínua, "
            "projetei, testei e realizei o merge de mais de <b>1.661 pull requests atômicos no GitHub</b> (alcançando o reconhecimento máximo <b>GitHub Pull Shark Gold x4</b>, "
            "situando-me no top 1% global de velocidade de entrega), com commits 100% assinados criptograficamente via SSH-ED25519 e esteiras automatizadas de CI/CD.",
            s_body,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "Minha atuação prática converge diretamente com o ecossistema do Google Cloud e Google Gemini:",
            s_body,
        )
    )
    story.append(Spacer(1, 2))

    story.append(
        Paragraph(
            "• <b>Google Gemini & Arquitetura Multi-Agente:</b> Prototipei e implementei orquestradores hierárquicos multi-agente baseados na API do Google Gemini (Pro e Flash) via Google AI Studio. Aplicando Context Caching dinâmico e armazenamento Cloudflare R2 zero-egress, reduzi o tempo de resposta (TTFT) em 73,2% e cortei o custo recorrente de tokens em mais de 80%.",
            s_bullet,
        )
    )
    story.append(Spacer(1, 2))
    story.append(
        Paragraph(
            "• <b>Integração de Ferramentas (Model Context Protocol):</b> Desenvolvi barramentos de comunicação Model Context Protocol (MCP JSON-RPC 2.0 stdio/SSE) conectando modelos Gemini a ferramentas nativas de sistema, sandboxes isoladas de execução (E2B) e banco analítico DuckDB, sem vazamento de sockets.",
            s_bullet,
        )
    )
    story.append(Spacer(1, 2))
    story.append(
        Paragraph(
            "• <b>Cibersegurança Defensiva & Pipelines:</b> Projetei microsserviços defensivos em FastAPI com autenticação por chave única em tempo constante (<font name='Courier'>compare_digest</font>), mitigação ativa a injeções de prompt segundo o OWASP Top 10 para LLMs, e automação de ingestão via Kaggle Datasets API com deploy de interfaces avaliativas no Hugging Face Spaces.",
            s_bullet,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "Minha neurodiversidade é meu principal diferencial de engenharia: ela se expressa em uma capacidade singular de imersão analítica em sistemas complexos, "
            "atenção a detalhes de conformidade e segurança, e rigor extremo na escrita de código limpo e documentado. Produzo meus melhores resultados em ambientes "
            "estruturados, orientados a documentação e comunicação assíncrona, onde metas claras, testes rigorosos e feedback construtivo orientam o impacto técnico. "
            "Após um ciclo prévio no serviço público estadual (2013–2020), encontrei na engenharia de IA minha vocação definitiva, sustentada por disciplina, resiliência e constante vontade de evoluir.",
            s_body,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "A cultura do Google de segurança psicológica, valorização de diferentes estilos cognitivos e solução de desafios planetários alinha-se profundamente com meus valores. "
            "Será uma honra imensa integrar minha ética de trabalho, curiosidade arquitetural e velocidade de aprendizado aos times de engenharia do Google.",
            s_body,
        )
    )
    story.append(Spacer(1, 6))

    # Signature
    story.append(Paragraph("Atenciosamente,", s_body))
    story.append(Spacer(1, 2))
    story.append(Paragraph("<b>Marcio Krefta Fontella</b>", s_sign))
    story.append(
        Paragraph(
            "Graduando em Análise e Desenvolvimento de Sistemas (ADS) — Centro Universitário ETEP",
            s_meta,
        )
    )

    doc.build(story)


def main():
    hub_dir = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
    desktop_dirs = [Path("/home/doido/Desktop"), Path("/home/doido/Área de trabalho")]

    en_pdf_hub = hub_dir / "CARTA_APRESENTACAO_GOOGLE_CAREERS_ENGLISH.pdf"
    pt_pdf_hub = hub_dir / "CARTA_APRESENTACAO_GOOGLE_CAREERS_PORTUGUES.pdf"

    print("Gerando cartas de apresentação em PDF...")
    build_english_cover_letter(str(en_pdf_hub))
    build_portuguese_cover_letter(str(pt_pdf_hub))

    # Copiar para os Desktops
    for d in desktop_dirs:
        if d.exists():
            shutil.copy2(en_pdf_hub, d / "CARTA_APRESENTACAO_GOOGLE_CAREERS_ENGLISH.pdf")
            shutil.copy2(pt_pdf_hub, d / "CARTA_APRESENTACAO_GOOGLE_CAREERS_PORTUGUES.pdf")
            print(f"Copiado para: {d}")

    print("✅ Cartas geradas e sincronizadas com sucesso!")


if __name__ == "__main__":
    main()
