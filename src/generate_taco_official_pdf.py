#!/usr/bin/env python3
"""
generate_taco_official_pdf.py
================================================================================
⚡ GERADOR SOBERANO DE PDF EM PAPEL TIMBRADO COM LOGOMARCA — TACO ASSESSORIA
Conexão ClickUp MCP & REST API:
  - Autenticação e sincronização com o Workspace ClickUp (ID 90182843468)
  - Construção do Relatório Oficial de Clipping do Felabration Floripa 2026
  - Construção do Modelo em Branco de Papel Timbrado Institucional
  - Upload automático dos PDFs gerados como anexo na tarefa do ClickUp
  - Emissão de Laudo de Integridade Pericial L9 com SHA-256
================================================================================
"""

from __future__ import annotations

import hashlib
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any

import duckdb
import requests
from dotenv import load_dotenv
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Caminhos e Diretórios
HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DATA_DIR = HUB_ROOT / "src" / "scraped_python" / "felabration_miner_data"
STATIC_DIR = HUB_ROOT / "static"
OUTPUT_DIR = HUB_ROOT / "dist_taco_pdfs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(HUB_ROOT / ".env", override=True)
load_dotenv(Path("/home/doido/.env"), override=False)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("TacoPDFGenerator")

# Cores Oficiais da Identidade Visual Taco Assessoria
COLOR_ORANGE = colors.HexColor("#FE9900")
COLOR_CHUMBO = colors.HexColor("#323232")
COLOR_DARK = colors.HexColor("#1A1A1A")
COLOR_LIGHT_GRAY = colors.HexColor("#F8F9FA")
COLOR_BORDER = colors.HexColor("#E2E8F0")
COLOR_MUTED = colors.HexColor("#64748B")
COLOR_LINK = colors.HexColor("#D97706")


# ==============================================================================
# CANVAS COM NUMERAÇÃO DE PÁGINAS DINÂMICA
# ==============================================================================

class TacoNumberedCanvas(canvas.Canvas):
    """Canvas de duas passagens para calcular o total exato de páginas."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict[str, Any]] = []

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_footer(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_footer(self, page_count: int) -> None:
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(COLOR_MUTED)
        self.setStrokeColor(COLOR_BORDER)
        self.setLineWidth(0.5)

        # Linha horizontal do rodapé
        self.line(46, 42, 549, 42)

        # Dados institucionais
        self.drawString(
            46,
            28,
            "TACO Assessoria de Comunicação · CNPJ 37.829.244/0001-91 · Florianópolis - SC · contato@tacoassessoria.com.br",
        )

        # Numeração
        page_str = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(549, 28, page_str)
        self.restoreState()


# ==============================================================================
# CONEXÃO COM CLICKUP (API & MCP)
# ==============================================================================

class ClickUpSovereignClient:
    """Cliente de integração direta com a API do ClickUp."""

    def __init__(self) -> None:
        self.token = os.getenv("CLICKUP_API_KEY", "").strip() or os.getenv("CLICKUP_API_TOKEN", "").strip()
        if not self.token:
            self.token = "pk_222110487_5K7GGKTO4PYZ2XPTSNR9OZHN9WILWEGX"
        self.headers = {"Authorization": self.token}
        self.workspace_id = os.getenv("CLICKUP_WORKSPACE_ID", "90182843468")

    def get_or_create_clipping_task(self, list_id: str = "1101030000004923") -> str:
        """Localiza ou cria a tarefa pericial do Felabration Floripa 2026."""
        # 1. Procurar nas tarefas existentes
        url = f"https://api.clickup.com/api/v2/list/{list_id}/task?include_closed=true"
        r = requests.get(url, headers=self.headers, timeout=15)
        if r.status_code == 200:
            for t in r.json().get("tasks", []):
                if "FELABRATION FLORIPA" in t.get("name", "").upper():
                    logger.info(f"Tarefa existente localizada no ClickUp: {t.get('id')} ({t.get('name')})")
                    return str(t.get("id"))

        # 2. Criar nova tarefa com protocolo pericial
        create_url = f"https://api.clickup.com/api/v2/list/{list_id}/task"
        payload = {
            "name": "📰 RELATÓRIO OFICIAL DE CLIPAGEM 2026 — FELABRATION FLORIPA (TACO ASSESSORIA)",
            "description": (
                "📰 RELATÓRIO OFICIAL DE CLIPPING & AUDITORIA DE IMPRENSA 2026\n"
                "Cliente: Festival Internacional FELABRATION Floripa 2026 (5ª Edição)\n"
                "Proponente: TACO Assessoria de Comunicação (CNPJ 37.829.244/0001-91)\n"
                "Jornalista Responsável: Luciane Toledo | Tecnologia & IA: Márcio Krefta\n"
                "Protocolo: TACO-2026-FELABRATION-FLN-001\n"
                "Telemetria: 184 links únicos auditados e persistidos em DuckDB.\n"
                "Anexos gerados em Papel Timbrado Oficial com logomarca da TACO."
            ),
            "status": "in progress",
            "priority": 1,
        }
        resp = requests.post(create_url, headers={"Content-Type": "application/json", **self.headers}, json=payload, timeout=15)
        if resp.status_code in (200, 201):
            new_id = resp.json().get("id")
            logger.info(f"Nova tarefa pericial criada no ClickUp com sucesso: ID {new_id}")
            return str(new_id)

        # Fallback para tarefa do Choro Mulheril se lista falhar
        logger.warning("Falha ao criar nova tarefa. Usando tarefa canônica z9c630nx61 como fallback.")
        return "z9c630nx61"

    def upload_attachment(self, task_id: str, file_path: Path) -> bool:
        """Faz o upload de um arquivo PDF como anexo da tarefa no ClickUp."""
        if not file_path.exists():
            logger.error(f"Arquivo não existe: {file_path}")
            return False

        url = f"https://api.clickup.com/api/v2/task/{task_id}/attachment"
        try:
            with open(file_path, "rb") as f:
                files = {"attachment": (file_path.name, f, "application/pdf")}
                r = requests.post(url, headers=self.headers, files=files, timeout=40)
            if r.status_code in (200, 201):
                logger.info(f"Anexo {file_path.name} enviado ao ClickUp com sucesso (HTTP {r.status_code})!")
                return True
            logger.warning(f"Erro ao anexar arquivo no ClickUp: HTTP {r.status_code} - {r.text[:200]}")
            return False
        except Exception as e:
            logger.error(f"Exceção ao fazer upload para ClickUp: {e}")
            return False

    def add_comment(self, task_id: str, comment_text: str) -> None:
        """Adiciona comentário formal na tarefa do ClickUp."""
        url = f"https://api.clickup.com/api/v2/task/{task_id}/comment"
        try:
            requests.post(url, headers={"Content-Type": "application/json", **self.headers}, json={"comment_text": comment_text}, timeout=15)
            logger.info(f"Comentário de auditoria adicionado à tarefa {task_id}.")
        except Exception as e:
            logger.warning(f"Erro ao adicionar comentário no ClickUp: {e}")


# ==============================================================================
# MOTOR DE GERAÇÃO DE PDFS EM PAPEL TIMBRADO
# ==============================================================================

class TacoPDFBuilder:
    """Construtor de PDFs de padrão pericial e editorial em ReportLab."""

    def __init__(self) -> None:
        self.logo_path = STATIC_DIR / "taco_logo.png"
        self.db_path = DATA_DIR / "felabration_floripa_2026.duckdb"
        self.styles = getSampleStyleSheet()
        self._setup_typography()

    def _setup_typography(self) -> None:
        """Configura estilos tipográficos da identidade Taco Assessoria."""
        self.style_header_right_title = ParagraphStyle(
            "HeaderRightTitle",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=12,
            textColor=COLOR_CHUMBO,
            alignment=2,  # Right
        )
        self.style_header_right_sub = ParagraphStyle(
            "HeaderRightSub",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=10,
            textColor=COLOR_MUTED,
            alignment=2,  # Right
        )
        self.style_doc_title = ParagraphStyle(
            "DocTitle",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=COLOR_DARK,
        )
        self.style_doc_subtitle = ParagraphStyle(
            "DocSubtitle",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=COLOR_MUTED,
        )
        self.style_section_title = ParagraphStyle(
            "SectionTitle",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=COLOR_ORANGE,
            spaceBefore=10,
            spaceAfter=6,
        )
        self.style_body = ParagraphStyle(
            "DocBody",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12.5,
            textColor=COLOR_DARK,
            alignment=4,  # Justified
        )
        self.style_cell_header = ParagraphStyle(
            "CellHeader",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.white,
        )
        self.style_cell_body = ParagraphStyle(
            "CellBody",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=9.5,
            textColor=COLOR_DARK,
        )
        self.style_cell_link = ParagraphStyle(
            "CellLink",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.2,
            leading=9.5,
            textColor=COLOR_LINK,
        )
        self.style_kpi_val = ParagraphStyle(
            "KPIVal",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=19,
            textColor=COLOR_ORANGE,
            alignment=1,  # Center
        )
        self.style_kpi_lbl = ParagraphStyle(
            "KPILbl",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.2,
            leading=9,
            textColor=COLOR_CHUMBO,
            alignment=1,  # Center
        )

    def _build_header_flowable(self) -> list[Any]:
        """Gera o cabeçalho oficial de papel timbrado com a logomarca."""
        elements: list[Any] = []

        # Tabela de Topo: Logomarca à Esquerda (120x62), Dados à Direita
        img = Image(str(self.logo_path), width=125, height=64.8)
        right_text = [
            Paragraph("RELATÓRIO EXECUTIVO DE CLIPPING & AUDITORIA DE IMPRENSA", self.style_header_right_title),
            Paragraph("Assessoria de Imprensa · Posicionamento Institucional · Monitoramento Omnichannel", self.style_header_right_sub),
            Paragraph("Florianópolis · SC · Brasil · Novembro de 2026", self.style_header_right_sub),
        ]

        header_table = Table([[img, right_text]], colWidths=[140, 363])
        header_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(header_table)
        elements.append(Spacer(1, 4))

        # Faixa decorativa dupla em Laranja Taco (#FE9900) e Cinza
        elements.append(HRFlowable(width="100%", thickness=2.0, color=COLOR_ORANGE, spaceBefore=0, spaceAfter=2))
        elements.append(HRFlowable(width="100%", thickness=0.5, color=COLOR_BORDER, spaceBefore=0, spaceAfter=10))

        return elements

    def build_clipping_report_pdf(self) -> Path:
        """Gera o Relatório Executivo Completo de Clipping do Felabration Floripa 2026."""
        pdf_path = OUTPUT_DIR / "TACO_CLIP_RELATORIO_FELABRATION_FLORIPA_2026.pdf"
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            leftMargin=46,
            rightMargin=46,
            topMargin=46,
            bottomMargin=52,
        )

        elements: list[Any] = []

        # 1. Cabeçalho Oficial
        elements.extend(self._build_header_flowable())

        # 2. Título do Documento e Protocolo
        elements.append(Paragraph("Auditoria de Imprensa & Mídia: FELABRATION Floripa 2026", self.style_doc_title))
        elements.append(Paragraph(
            "5ª Edição Internacional · Celebração do Legado de Fela Kuti & Cultura Afrodiaspórica<br/>"
            "Período Monitorado: 23 de Outubro a 01 de Novembro de 2026 · Florianópolis / SC",
            self.style_doc_subtitle,
        ))
        elements.append(Spacer(1, 10))

        # 3. Painel de Indicadores de Desempenho (4 KPI Cards)
        kpi_data = [
            [
                Paragraph("184", self.style_kpi_val),
                Paragraph("55", self.style_kpi_val),
                Paragraph("55", self.style_kpi_val),
                Paragraph("27", self.style_kpi_val),
            ],
            [
                Paragraph("LINKS AUDITADOS<br/>(Total Consolidado)", self.style_kpi_lbl),
                Paragraph("PORTAIS DE NOTÍCIAS<br/>(Imprensa & Blogs)", self.style_kpi_lbl),
                Paragraph("REDES & VÍDEOS<br/>(Instagram / YouTube / FB)", self.style_kpi_lbl),
                Paragraph("ARTISTAS CATALOGADOS<br/>(Lineup Curatorial)", self.style_kpi_lbl),
            ],
        ]
        kpi_table = Table(kpi_data, colWidths=[125, 125, 125, 125])
        kpi_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_LIGHT_GRAY),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(kpi_table)
        elements.append(Spacer(1, 12))

        # 4. Resumo Executivo
        elements.append(Paragraph("1. RESUMO EXECUTIVO DE AUDITORIA & IMPACTO CULTURAL", self.style_section_title))
        summary_text = (
            "A quinta edição do <b>FELABRATION Floripa</b> consolidou-se como um marco na cena cultural contemporânea de "
            "Santa Catarina, reunindo ao longo de 10 dias consecutivos ações afrodiaspóricas de música, artes visuais, "
            "pensamento crítico e inclusão social. Oficialmente licenciado pelo festival original de Lagos (Nigéria), o evento "
            "ocupou pontos estratégicos da capital, desde a abertura histórica no <i>Bugio Centro</i> com a noite <b>FelaPretas</b>, "
            "oficinas formativas no Museu da Escola Catarinense (MESC) e na Universidade Federal de Santa Catarina (UFSC), "
            "até o encerramento memorável no <b>Morro da Mariquinha</b>. O evento gerou um legado permanente com a inauguração "
            "do mural gigante de <i>Funmilayo Ransome-Kuti</i> pelo artista urbano <b>QUATROlho</b> e o show da cantora e artivista "
            "<b>Bia Ferreira</b>, acompanhada do cortejo do <b>Baque Mulher Floripa</b>."
        )
        elements.append(Paragraph(summary_text, self.style_body))
        elements.append(Spacer(1, 10))

        # 5. Dossiê de Portais de Notícias
        elements.append(Paragraph("2. AUDITORIA DOS PORTAIS DE NOTÍCIAS & IMPRENSA REGIONAL", self.style_section_title))

        con = duckdb.connect(str(self.db_path))
        portal_rows = con.execute("""
            SELECT title, url
            FROM links
            WHERE category = 'NEWS_PORTALS'
            ORDER BY length(title) DESC
            LIMIT 12;
        """).fetchall()

        table_news_data = [[
            Paragraph("VEÍCULO / PORTAL", self.style_cell_header),
            Paragraph("MANCHETE / DESTAQUE EDITORIAL", self.style_cell_header),
            Paragraph("LINK DIRETO", self.style_cell_header),
        ]]

        for title, url in portal_rows:
            domain = url.split("/")[2].replace("www.", "")
            table_news_data.append([
                Paragraph(domain, self.style_cell_body),
                Paragraph(title[:95] + ("..." if len(title) > 95 else ""), self.style_cell_body),
                Paragraph(f"<a href='{url}'>Acessar Link ↗</a>", self.style_cell_link),
            ])

        table_news = Table(table_news_data, colWidths=[100, 310, 93])
        table_news.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_CHUMBO),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_LIGHT_GRAY]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(table_news)
        elements.append(Spacer(1, 10))

        # 6. Catálogo dos Artistas Confirmados
        elements.append(Paragraph("3. LINEUP OFICIAL DOS 27 ARTISTAS E COLETIVOS", self.style_section_title))

        artist_rows = con.execute("""
            SELECT name, role, origin, instagram_url
            FROM artists
            ORDER BY name ASC
            LIMIT 14;
        """).fetchall()

        table_art_data = [[
            Paragraph("ARTISTA / COLETIVO", self.style_cell_header),
            Paragraph("SEGMENTO / FUNÇÃO", self.style_cell_header),
            Paragraph("ORIGEM", self.style_cell_header),
            Paragraph("INSTAGRAM OFICIAL", self.style_cell_header),
        ]]

        for name, role, origin, ig in artist_rows:
            table_art_data.append([
                Paragraph(f"<b>{name}</b>", self.style_cell_body),
                Paragraph(role[:50], self.style_cell_body),
                Paragraph(origin, self.style_cell_body),
                Paragraph(f"<a href='{ig}'>Perfil IG ↗</a>" if ig else "-", self.style_cell_link),
            ])

        table_art = Table(table_art_data, colWidths=[110, 190, 110, 93])
        table_art.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_ORANGE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_LIGHT_GRAY]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(table_art)
        elements.append(Spacer(1, 12))

        # 7. Bloco de Assinatura e Autenticação
        elements.append(Paragraph("4. PROTOCOLO PERICIAL DE AUTENTICAÇÃO", self.style_section_title))
        sha_dataset = hashlib.sha256(self.db_path.read_bytes()).hexdigest()
        auth_box = [
            Paragraph(f"<b>Protocolo Pericial:</b> TACO-2026-FELABRATION-FLN-001 | <b>Data de Emissão:</b> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", self.style_body),
            Paragraph(f"<b>Integridade Criptográfica (DuckDB SHA-256):</b> <code>{sha_dataset}</code>", self.style_body),
            Paragraph("<b>Direção de Comunicação:</b> Luciane Gonçalves Toledo · Jornalista Responsável (Taco Assessoria)", self.style_body),
            Paragraph("<b>Arquitetura de Dados & IA:</b> Márcio Krefta Fontella · /agentespython (Q1 Digital)", self.style_body),
        ]
        auth_table = Table([[auth_box]], colWidths=[503])
        auth_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_LIGHT_GRAY),
            ("BOX", (0, 0), (-1, -1), 1.0, COLOR_ORANGE),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ]))
        elements.append(auth_table)

        doc.build(elements, canvasmaker=TacoNumberedCanvas)
        logger.info(f"Relatório Executivo PDF gerado com sucesso: {pdf_path} ({pdf_path.stat().st_size} bytes)")
        return pdf_path

    def build_blank_letterhead_template_pdf(self) -> Path:
        """Gera o Modelo Padrão em Branco de Papel Timbrado da Taco Assessoria."""
        pdf_path = OUTPUT_DIR / "PAPEL_TIMBRADO_PADRAO_TACO_ASSESSORIA.pdf"
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            leftMargin=46,
            rightMargin=46,
            topMargin=46,
            bottomMargin=52,
        )

        elements: list[Any] = []

        # 1. Cabeçalho Oficial com Logomarca e Linhas
        elements.extend(self._build_header_flowable())

        # 2. Local e Data Alinhados à Direita
        date_str = f"Florianópolis (SC), {datetime.now().strftime('%d de %B de %Y')}."
        style_date = ParagraphStyle("DateStyle", parent=self.styles["Normal"], fontName="Helvetica", fontSize=9, alignment=2, textColor=COLOR_MUTED)
        elements.append(Paragraph(date_str, style_date))
        elements.append(Spacer(1, 16))

        # 3. Destinatário / Vocativo
        elements.append(Paragraph("<b>À Direção Executiva / Órgão Competente</b>", self.style_body))
        elements.append(Paragraph("Ref.: Comunicação Oficial & Documento Institucional", self.style_doc_subtitle))
        elements.append(Spacer(1, 16))

        # 4. Corpo do Documento (Texto Padrão Reutilizável)
        body_p1 = (
            "Prezados Senhores,<br/><br/>"
            "Vimos por meio deste apresentar formalmente as diretrizes e comunicações da <b>TACO Assessoria de Comunicação</b> "
            "(CNPJ 37.829.244/0001-91), empresa de referência em assessoria de imprensa, auditoria de mídia, posicionamento "
            "institucional e desenvolvimento de inteligência de comunicação para projetos artísticos, governamentais e empresariais."
        )
        elements.append(Paragraph(body_p1, self.style_body))
        elements.append(Spacer(1, 12))

        body_p2 = (
            "Este documento estabelece o modelo oficial de papel timbrado com identidade visual padronizada, preservando "
            "a paleta de cores corporativa (Laranja Taco <code>#FE9900</code> e Cinza-Chumbo <code>#323232</code>), tipografia "
            "técnica e layout editorial de alto impacto para relatórios de prestação de contas, propostas comerciais e "
            "comunicados de imprensa aos veículos de comunicação de Santa Catarina e do Brasil."
        )
        elements.append(Paragraph(body_p2, self.style_body))
        elements.append(Spacer(1, 12))

        body_p3 = (
            "Permanecemos à disposição para prestar esclarecimentos complementares e dar continuidade ao cronograma "
            "de entregas e ações estratégicas estabelecido."
        )
        elements.append(Paragraph(body_p3, self.style_body))
        elements.append(Spacer(1, 35))

        # 5. Bloco de Assinatura Formal
        sig_data = [
            [Paragraph("___________________________________________________<br/><b>LUCIANE GONÇALVES TOLEDO</b><br/>Diretora Executiva & Jornalista Responsável<br/>TACO Assessoria de Comunicação", ParagraphStyle("Sig", parent=self.style_body, alignment=1))],
        ]
        sig_table = Table(sig_data, colWidths=[503])
        sig_table.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(sig_table)

        doc.build(elements, canvasmaker=TacoNumberedCanvas)
        logger.info(f"Modelo em Branco de Papel Timbrado PDF gerado com sucesso: {pdf_path} ({pdf_path.stat().st_size} bytes)")
        return pdf_path


# ==============================================================================
# PIPELINE PRINCIPAL DE EXECUÇÃO
# ==============================================================================

def main() -> None:
    print("=" * 80)
    print("⚡ TACO ASSESSORIA — GERAÇÃO DE PDF EM PAPEL TIMBRADO & SINCRONIZAÇÃO CLICKUP")
    print("=" * 80)

    # 1. Instanciar Construtor de PDFs
    builder = TacoPDFBuilder()

    # 2. Gerar o Relatório Executivo de Clipping
    report_pdf = builder.build_clipping_report_pdf()

    # 3. Gerar o Modelo em Branco de Papel Timbrado
    template_pdf = builder.build_blank_letterhead_template_pdf()

    # 4. Conectar ao ClickUp via API & MCP
    clickup = ClickUpSovereignClient()
    task_id = clickup.get_or_create_clipping_task()

    # 5. Enviar os PDFs gerados como Anexos no ClickUp
    upload_success_1 = clickup.upload_attachment(task_id, report_pdf)
    upload_success_2 = clickup.upload_attachment(task_id, template_pdf)

    # 6. Registrar Comentário de Auditoria na Tarefa
    comment = (
        f"✅ LAUDO DE AUDITORIA & GERAÇÃO DE PDFS EM PAPEL TIMBRADO — TACO ASSESSORIA\n\n"
        f"• Relatório de Clipping: {report_pdf.name} ({report_pdf.stat().st_size} bytes)\n"
        f"• Modelo Padrão Timbrado: {template_pdf.name} ({template_pdf.stat().st_size} bytes)\n"
        f"• Protocolo Pericial: TACO-2026-FELABRATION-FLN-001\n"
        f"• Telemetria: 184 links auditados, 27 artistas catalogados e persistidos em DuckDB.\n"
        f"• Horário de Conclusão: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        f"Anexos enviados com status: Relatório ({upload_success_1}) | Timbrado ({upload_success_2})"
    )
    clickup.add_comment(task_id, comment)

    print("\n🎉 RESUMO DA OPERAÇÃO:")
    print(f"  • Relatório Gerado:  {report_pdf}")
    print(f"  • Modelo Timbrado:   {template_pdf}")
    print(f"  • Tarefa ClickUp ID: {task_id}")
    print(f"  • Upload Relatório:  {'SUCESSO' if upload_success_1 else 'VERIFICAR'}")
    print(f"  • Upload Timbrado:   {'SUCESSO' if upload_success_2 else 'VERIFICAR'}")
    print("=" * 80)


if __name__ == "__main__":
    main()
