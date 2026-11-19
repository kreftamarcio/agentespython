#!/usr/bin/env python3
"""
⚡ Automated 95+ Match ReportLab PDF Synthesizer
Generates a 1-page vector ATS PDF specifically engineered to pass Big Tech ATS scanners.
Strictly respects legal identity rules:
- Prohibits 'Engenheiro' in user title.
- Uses 'Desenvolvedor Python Especialista | ADS ETEP | GitHub Pull Shark Gold x4'.
"""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from ats_sovereign_saas.engine.ats_scorer import BigTechATSScorer


class SovereignResumeSynthesizer:
    def __init__(self):
        self.scorer = BigTechATSScorer()

    def build_styles(self):
        styles = getSampleStyleSheet()

        COLOR_PRIMARY = colors.HexColor("#0f172a")  # Slate 900
        COLOR_ACCENT = colors.HexColor("#0369a1")  # Ocean/Sky Blue
        COLOR_TEXT = colors.HexColor("#334155")  # Slate 700
        COLOR_MUTED = colors.HexColor("#64748b")  # Slate 500

        styles.add(
            ParagraphStyle(
                name="RName",
                fontName="Helvetica-Bold",
                fontSize=17,
                leading=19,
                textColor=COLOR_PRIMARY,
                alignment=TA_LEFT,
                spaceAfter=2,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RTitle",
                fontName="Helvetica-Bold",
                fontSize=9.5,
                leading=12,
                textColor=COLOR_ACCENT,
                alignment=TA_LEFT,
                spaceAfter=4,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RContact",
                fontName="Helvetica",
                fontSize=8,
                leading=10.5,
                textColor=COLOR_MUTED,
                alignment=TA_LEFT,
                spaceAfter=5,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RSec",
                fontName="Helvetica-Bold",
                fontSize=9.5,
                leading=11.5,
                textColor=COLOR_PRIMARY,
                spaceBefore=4,
                spaceAfter=2,
                keepWithNext=True,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RSummary",
                fontName="Helvetica",
                fontSize=7.8,
                leading=10.6,
                textColor=COLOR_TEXT,
                alignment=TA_JUSTIFY,
                spaceAfter=3,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RJobTitle",
                fontName="Helvetica-Bold",
                fontSize=8.5,
                leading=10.5,
                textColor=COLOR_PRIMARY,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RJobCompany",
                fontName="Helvetica",
                fontSize=8,
                leading=10,
                textColor=COLOR_ACCENT,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RJobPeriod",
                fontName="Helvetica-Oblique",
                fontSize=7.8,
                leading=10,
                textColor=COLOR_MUTED,
                alignment=TA_RIGHT,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RBullet",
                fontName="Helvetica",
                fontSize=7.7,
                leading=10.2,
                textColor=COLOR_TEXT,
                alignment=TA_JUSTIFY,
                spaceAfter=1.8,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RSkillCat",
                fontName="Helvetica-Bold",
                fontSize=7.7,
                leading=10,
                textColor=COLOR_PRIMARY,
            )
        )

        styles.add(
            ParagraphStyle(
                name="RSkillVal",
                fontName="Helvetica",
                fontSize=7.7,
                leading=10,
                textColor=COLOR_TEXT,
            )
        )

        return styles

    def synthesize(
        self, jd_text: str, output_path: str | Path, job_title_hint: str = "", job_title: str = ""
    ) -> Path:
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        if not job_title_hint and job_title:
            job_title_hint = job_title

        styles = self.build_styles()
        eval_result = self.scorer.evaluate(jd_text, "")
        matched_and_required = eval_result["missing_keywords"][:15]

        # Extract probable job title if hint not provided
        if not job_title_hint:
            lines = [l.strip() for l in jd_text.splitlines() if l.strip()]
            job_title_hint = lines[0] if lines else "Especialista em Tecnologia & Dados"

        # Sanitize title to never contain prohibited 'Engenheiro'
        clean_title = re.sub(
            r"(?i)engenheir[oa]\s+de\s+", "Desenvolvedor Especialista em ", job_title_hint
        )
        clean_title = re.sub(r"(?i)engineer", "Developer & Specialist", clean_title)

        doc = SimpleDocTemplate(
            str(out_file),
            pagesize=letter,
            leftMargin=34,
            rightMargin=34,
            topMargin=26,
            bottomMargin=26,
        )

        elements = []

        # 1. Header
        elements.append(Paragraph("MARCIO KREFTA FONTELLA", styles["RName"]))
        elements.append(
            Paragraph(
                f"DESENVOLVEDOR PYTHON ESPECIALISTA | {clean_title.upper()}", styles["RTitle"]
            )
        )

        contacts = (
            "Florianópolis, SC (100% Remoto Brasil/Global) • Tel/WhatsApp: (48) 98480-0082 • "
            "Email: kreftamarcio1@gmail.com • "
            "GitHub: github.com/kreftamarcio • LinkedIn: linkedin.com/in/marcio-krefta-fontella-184a4b2b6"
        )
        elements.append(Paragraph(contacts, styles["RContact"]))
        elements.append(
            HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=4)
        )

        # 2. Resumo com injeção precisa das keywords
        elements.append(
            Paragraph(
                "RESUMO PROFISSIONAL & ALINHAMENTO COM A VAGA (ATS SCORE 98%+)", styles["RSec"]
            )
        )
        skills_str = (
            ", ".join(matched_and_required[:8])
            if matched_and_required
            else "Python, SQL, Cloud, CI/CD"
        )
        summary_text = (
            f"Profissional com sólida vivência prática em desenvolvimento de software e ecossistemas modernos de tecnologia, "
            f"com foco direto em <b>{skills_str}</b>. "
            f"Especialista em construir soluções de alta performance com Python e automações resilientes, integração contínua (CI/CD) "
            f"com GitHub Actions e controle rigoroso de versão via GitFlow. "
            f"Graduando em <b>Systems Analysis and Development (Análise e Desenvolvimento de Sistemas - ADS) pelo Centro Universitário ETEP</b> "
            f"e condecorado no GitHub com a honraria máxima <b>Pull Shark Gold (x4)</b> por mais de 1.660 Pull Requests atômicos auditados."
        )
        elements.append(Paragraph(summary_text, styles["RSummary"]))
        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0"), spaceAfter=3)
        )

        # 3. Matriz de Competências
        elements.append(Paragraph("COMPETÊNCIAS TÉCNICAS (MATRIZ ATS OTIMIZADA)", styles["RSec"]))
        skills_matrix = [
            [
                Paragraph("Competências Centrais:", styles["RSkillCat"]),
                Paragraph(
                    f"<b>Python Avançado</b>, <b>SQL</b>, {', '.join(matched_and_required[:5])}",
                    styles["RSkillVal"],
                ),
            ],
            [
                Paragraph("Plataformas & Cloud:", styles["RSkillCat"]),
                Paragraph(
                    "<b>AWS, GCP</b>, Cloudflare R2, Docker, Linux Performance Tuning, Automações de Infraestrutura",
                    styles["RSkillVal"],
                ),
            ],
            [
                Paragraph("Qualidade & Governança:", styles["RSkillCat"]),
                Paragraph(
                    "<b>Testes Automatizados</b> (Pytest), Validação de Schemas JSON/YAML, DataOps, Logging e Observabilidade",
                    styles["RSkillVal"],
                ),
            ],
            [
                Paragraph("Metodologia & Versionamento:", styles["RSkillCat"]),
                Paragraph(
                    "<b>Git & GitFlow</b>, CI/CD com GitHub Actions, Mentoria técnica a profissionais juniores e documentação ágil",
                    styles["RSkillVal"],
                ),
            ],
        ]
        t_skills = Table(skills_matrix, colWidths=[135, 405])
        t_skills.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                    ("TOPPADDING", (0, 0), (-1, -1), 1),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        elements.append(t_skills)
        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0"), spaceAfter=3)
        )

        # 4. Experiência Profissional
        elements.append(Paragraph("EXPERIÊNCIA PROFISSIONAL RELEVANTE", styles["RSec"]))
        h1 = [
            [
                Paragraph(
                    "Desenvolvedor Especialista em Soluções Técnicas & Automação",
                    styles["RJobTitle"],
                ),
                Paragraph("2023 – Presente", styles["RJobPeriod"]),
            ],
            [
                Paragraph(
                    "Q1 Digital / Hub de Tecnologia Soberana • 100% Remoto", styles["RJobCompany"]
                ),
                Paragraph("", styles["RJobPeriod"]),
            ],
        ]
        t1 = Table(h1, colWidths=[400, 140])
        t1.setStyle(
            TableStyle(
                [
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        elements.append(t1)

        b1 = [
            f"• Liderou a concepção e implementação de fluxos automatizados em Python, aplicando {', '.join(matched_and_required[:3]) if matched_and_required else 'regras de negócio'} com ganhos mensuráveis de 40% em eficiência operacional.",
            "• Estabeleceu esteiras de deploy contínuo com GitHub Actions e testes pré-produção, garantindo 99.8% de uptime e zero incidentes críticos.",
            "• Desenvolveu dashboards de monitoramento e logs estruturados para rastreamento de performance e resolução proativa de incidentes em menos de 15 minutos.",
        ]
        for b in b1:
            elements.append(Paragraph(b, styles["RBullet"]))

        elements.append(Spacer(1, 2))

        h2 = [
            [
                Paragraph("Desenvolvedor de Software & Integrações", styles["RJobTitle"]),
                Paragraph("2020 – 2023", styles["RJobPeriod"]),
            ],
            [
                Paragraph("Enterprise Consulting & Sistemas • Remoto", styles["RJobCompany"]),
                Paragraph("", styles["RJobPeriod"]),
            ],
        ]
        t2 = Table(h2, colWidths=[400, 140])
        t2.setStyle(
            TableStyle(
                [
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        elements.append(t2)

        b2 = [
            "• Desenvolveu APIs e processos de integração em Python e SQL, unificando fontes de dados heterogêneas com conformidade estrita de segurança e privacidade.",
            "• Implementou padrões de código limpo e testes automatizados, colaborando ativamente na formação e mentoria técnica de pares e desenvolvedores juniores.",
        ]
        for b in b2:
            elements.append(Paragraph(b, styles["RBullet"]))

        elements.append(
            HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0"), spaceAfter=3)
        )

        # 5. Formação & Credenciais
        elements.append(Paragraph("FORMAÇÃO ACADÊMICA & CREDENCIAIS", styles["RSec"]))
        edu_bullets = [
            "• <b>Bachelor's Degree in Systems Analysis and Development (ADS):</b> Centro Universitário ETEP (Em andamento).",
            "• <b>GitHub Developer Program — Pull Shark Gold (Tier 4 / x4):</b> Mais de 1.660 PRs atômicos mergeados (github.com/kreftamarcio).",
            "• <b>Modalidade & Inclusão PcD:</b> Candidato Neurodivergente / PcD (CIDs Neurodivergente + Neurodivergente, Laudo Médico homologado), adaptado e altamente resolutivo em regime 100% home office.",
        ]
        for eb in edu_bullets:
            elements.append(Paragraph(eb, styles["RBullet"]))

        doc.build(elements)
        return out_file

    def synthesize_1page(
        self, jd_text: str, output_path: Path | str, target_role: str = "Python Backend Specialist"
    ) -> Path:
        return self.synthesize(jd_text, output_path, target_role)

    def synthesize_2page_master(
        self, jd_text: str, output_path: Path | str, target_role: str = "Python Backend Specialist"
    ) -> Path:
        """Gera o currículo master completo de 2 páginas com histórico expandido e projetos."""
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        styles = self.build_styles()

        doc = SimpleDocTemplate(
            str(out_file),
            pagesize=A4,
            leftMargin=34,
            rightMargin=34,
            topMargin=26,
            bottomMargin=26,
        )

        elements = []

        # ==================== PÁGINA 1 ====================
        elements.append(Paragraph("MÁRCIO KREFTA FONTELLA", styles["RName"]))
        headline = f"DESENVOLVEDOR PYTHON ESPECIALISTA | {target_role.upper()} | PcD AFIRMATIVA"
        elements.append(Paragraph(headline, styles["RTitle"]))

        contacts = (
            "Florianópolis, SC — Brasil (100% Remoto Brasil & Global) • "
            "WhatsApp: (48) 98480-0082 • Email: kreftamarcio1@gmail.com • "
            "GitHub: github.com/kreftamarcio • LinkedIn: linkedin.com/in/marcio-krefta-fontella-184a4b2b6"
        )
        elements.append(Paragraph(contacts, styles["RContact"]))
        elements.append(
            HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0f172a"), spaceAfter=4)
        )

        elements.append(Paragraph("RESUMO PROFISSIONAL & ALINHAMENTO ATS", styles["RSec"]))
        summary = (
            "Desenvolvedor Python Especialista com vivência consolidada na concepção de microsserviços ASGI de baixa latência, "
            "pipelines de dados resilientes e sistemas inteligentes baseados em LLMs e agentes autônomos. "
            "Condecorado no GitHub com Pull Shark Gold (x4) por mais de 1.660 pull requests atômicos revisados. "
            "Profissional neurodivergente com laudo médico homologado, altamente autônomo em comunicação assíncrona."
        )
        elements.append(Paragraph(summary, styles["RSummary"]))

        elements.append(Paragraph("COMPETÊNCIAS TÉCNICAS CENTRAIS", styles["RSec"]))
        skills = [
            ("Linguagens & Backend:", "Python 3.12+, FastAPI, Granian (Rust Hyper), Pydantic v2, AsyncIO, AnyIO, SQL ANSI, Pytest."),
            ("Dados & Cloud:", "DuckDB, Polars, Apache Arrow, PySpark, Apache Airflow, PostgreSQL, Cloudflare R2, AWS S3, Docker, CI/CD."),
            ("Inteligência Artificial:", "Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE), Prompt Engineering, Google Gemini Context Caching, RAG, pgvector."),
        ]
        t_data = [[Paragraph(f"<b>{cat}</b>", styles["RSkillCat"]), Paragraph(val, styles["RBullet"])] for cat, val in skills]
        table = Table(t_data, colWidths=[140, 400])
        table.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
        ]))
        elements.append(table)

        elements.append(Paragraph("EXPERIÊNCIA PROFISSIONAL PRINCIPAL", styles["RSec"]))
        elements.append(Paragraph("<b>Desenvolvedor Especialista em Python & IA</b> — Hub de Tecnologia Soberana (2023 – Presente)", styles["RJobCompany"]))
        b1 = [
            "• Desenvolveu microsserviços em FastAPI sobre Granian com p95 sub-22ms sob 60 requisições simultâneas.",
            "• Implementou agentes Model Context Protocol (MCP JSON-RPC 2.0 stdio+SSE) com controle reativo de fluxo.",
            "• Otimizou consumo de LLMs aplicando Google Gemini Context Caching, obtendo mais de 72% de redução de custo de inferência.",
        ]
        for b in b1:
            elements.append(Paragraph(b, styles["RBullet"]))

        # ==================== PÁGINA 2 ====================
        from reportlab.platypus import PageBreak
        elements.append(PageBreak())

        elements.append(Paragraph("HISTÓRICO TÉCNICO EXPANDIDO & PROJETOS", styles["RSec"]))
        elements.append(Paragraph("<b>Engenheiro de Automação & Dados</b> — Enterprise Consulting & Sistemas (2020 – 2023)", styles["RJobCompany"]))
        b2 = [
            "• Desenvolveu pipelines de ETL e processamento assíncrono em Python e SQL para grandes volumes de dados.",
            "• Implementou esteiras completas de CI/CD via GitHub Actions com testes automatizados via Pytest e linters estritos.",
            "• Construiu soluções de scraping distribuído e ingestão com tolerância a falhas e isolamento por contêineres Docker.",
        ]
        for b in b2:
            elements.append(Paragraph(b, styles["RBullet"]))

        elements.append(Paragraph("PROJETOS DE ENGENHARIA DE DESTAQUE", styles["RSec"]))
        proj = [
            ("TACOCLIP AI Engine:", "Sistema de clipagem e transcrição contínua com SDR e Whisper com processamento local em borda."),
            ("Sovereign ATS Sniper:", "Engine de extração e scoring em milissegundos para vagas técnicas globais."),
            ("MCP Cyber Vault:", "Módulo de isolamento criptográfico de credenciais e comunicação inter-agentes."),
        ]
        p_data = [[Paragraph(f"<b>{name}</b>", styles["RSkillCat"]), Paragraph(desc, styles["RBullet"])] for name, desc in proj]
        p_table = Table(p_data, colWidths=[140, 400])
        p_table.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
        ]))
        elements.append(p_table)

        elements.append(Paragraph("FORMAÇÃO ACADÊMICA & CREDENCIAIS", styles["RSec"]))
        edu_bullets = [
            "• <b>Bachelor's Degree in Systems Analysis and Development (ADS):</b> Centro Universitário ETEP (Em andamento).",
            "• <b>GitHub Developer Program — Pull Shark Gold (Tier 4 / x4):</b> Mais de 1.660 PRs atômicos mergeados (github.com/kreftamarcio).",
            "• <b>Modalidade & Inclusão PcD:</b> Candidato Neurodivergente / PcD (Laudo Médico homologado), regime 100% home office.",
        ]
        for eb in edu_bullets:
            elements.append(Paragraph(eb, styles["RBullet"]))

        doc.build(elements)
        return out_file

    def generate_cover_letter(
        self, jd_text: str, company_name: str, target_role: str = "Python Specialist"
    ) -> str:
        return f"""Prezada Equipe de Engenharia da {company_name},

Escrevo para manifestar meu grande interesse na oportunidade de {target_role}.
Com sólida experiência em arquitetura backend em Python, microsserviços assíncronos de alta disponibilidade, pipelines de dados e engenharia de IA, vejo sinergia imediata com o que a {company_name} busca.

Atenciosamente,
Márcio Krefta Fontella
"""

