#!/usr/bin/env python3
"""
GERADOR SUPREMO DE CURRÍCULOS E CARTAS DE APRESENTAÇÃO ATS-100 & NEUROESTRATÉGIA
Padrão L9 Evidence-First | 1 Página Estrita A4 | Single-Column Linear Flow
Candidato: Márcio Krefta Fontella | Florianópolis, SC
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DEST_DIR = "/home/doido/GoogleDrive/00_CURRICULOS_ATUALIZADOS_ATS99_MKFGEMINI"
os.makedirs(DEST_DIR, exist_ok=True)

styles = getSampleStyleSheet()

# Estilos Tipográficos ATS-100
name_style = ParagraphStyle(
    'Name',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=15,
    leading=18,
    textColor=colors.HexColor('#0F172A')
)
role_style = ParagraphStyle(
    'Role',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=10,
    leading=13,
    textColor=colors.HexColor('#0284C7')
)
contact_style = ParagraphStyle(
    'Contact',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=8,
    leading=11,
    textColor=colors.HexColor('#475569')
)
section_style = ParagraphStyle(
    'Section',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=9.5,
    leading=12,
    textColor=colors.HexColor('#0F172A'),
    spaceBefore=5,
    spaceAfter=2
)
job_title_style = ParagraphStyle(
    'JobTitle',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=8.5,
    leading=11,
    textColor=colors.HexColor('#1E293B')
)
body_style = ParagraphStyle(
    'Body',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=7.8,
    leading=10.5,
    textColor=colors.HexColor('#334155')
)
bullet_style = ParagraphStyle(
    'Bullet',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=7.5,
    leading=9.8,
    textColor=colors.HexColor('#334155'),
    leftIndent=10,
    firstLineIndent=-6,
    spaceAfter=1.5
)
letter_body_style = ParagraphStyle(
    'LetterBody',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=8.8,
    leading=12.5,
    textColor=colors.HexColor('#1E293B'),
    spaceAfter=6
)

def build_pdf(filename, story):
    filepath = os.path.join(DEST_DIR, filename)
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        leftMargin=32,
        rightMargin=32,
        topMargin=26,
        bottomMargin=26
    )
    doc.build(story)
    print(f"[OK] Gerado com sucesso: {filepath} ({os.path.getsize(filepath)} bytes)")
    return filepath

# ==============================================================================
# 1. ARQUÉTIPO 1: STAFF / PRINCIPAL AI ENGINEER (MCP & LLM INFRASTRUCTURE)
# ==============================================================================
def gerar_cv_staff_ai():
    story = [
        Paragraph("MÁRCIO KREFTA FONTELLA", name_style),
        Paragraph("Staff AI Engineer & Principal Systems Architect • Model Context Protocol (MCP) • Top 1% GitHub", role_style),
        Paragraph("Florianópolis, SC (Ilha do Silício) • Remoto Global • WhatsApp: (48) 98835-0819 • mkfgemini@gmail.com • linkedin.com/in/marciokrefta • github.com/kreftamarcio", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=4),

        Paragraph("RESUMO PROFISSIONAL & PROVA DE TRABALHO (3-SECOND HOOK)", section_style),
        Paragraph("Staff AI Engineer especializado em arquiteturas autônomas de IA-nativa, orquestração multi-agente e protocolos de contexto. <b>Top 1% Global no GitHub com 1.661 Pull Requests atômicos homologados (reconhecimento oficial Pull Shark 9x Gold)</b> e 100% de commits assinados via chave criptográfica SSH-ED25519. Criador de implementações de produção do <b>Model Context Protocol (MCP stdio/SSE)</b> com roteamento semântico e <b>Prefix Caching com redução comprovada de 80% nos custos de inferência</b>.", body_style),
        Spacer(1, 3),

        Paragraph("COMPETÊNCIAS NUCLEARES & STACK TECNOLÓGICA", section_style),
        Paragraph("<b>Linguagens & Frameworks:</b> Python 3.12+ (Asyncio, Pydantic v2), FastAPI, DuckDB, PostgreSQL Serverless (Neon), TypeScript.<br/>"
                  "<b>IA & Engenharia de Contexto:</b> Model Context Protocol (MCP stdio/SSE), JSON-RPC 2.0, Prefix Caching (-80% custo), RAG Vetorial, DSPy, LangGraph.<br/>"
                  "<b>Infraestrutura & DevOps:</b> Linux ARM64 (Ubuntu), Docker, AWS, Oracle Cloud VPS, CI/CD GitHub Actions, Cibersegurança e AST Linting.", body_style),
        Spacer(1, 3),

        Paragraph("EXPERIÊNCIA PROFISSIONAL RELEVANTE", section_style),
        Paragraph("<b>Lead AI Engineer & Desenvolvedor Python Principal</b> | TACO Assessoria Tech (ago/2024 – o momento) • Remoto / Fpolis", job_title_style),
        Paragraph("• Liderança técnica de sistemas autônomos de IA: arquitetou pipelines de geração e sumarização factual com múltiplos LLMs e RAG híbrido.<br/>"
                  "• Desenvolveu fluxos de automação determinística (LLM > pós-processamento > CRM > APIs de mensageria) reduzindo o tempo de produção em 40%.<br/>"
                  "• Implementou caching de prefixo e compressão de contexto em chamadas de API, mitigando alucinações e otimizando faturas de inferência em 80%.<br/>"
                  "• Operação e deploy em instâncias VPS Linux (Ubuntu) multi-core na AWS e Oracle Cloud com circuit breakers e monitoramento contínuo.", bullet_style),

        Paragraph("<b>Fundador & Arquiteto de Software</b> | Q1 Digital (2024 – o momento) • Florianópolis, SC", job_title_style),
        Paragraph("• Desenvolvimento de servidores MCP em Python (stdio/SSE) com JSON-RPC 2.0 para integração de ferramentas, APIs externas e bancos colunares.<br/>"
                  "• Construção de mecanismo de busca híbrida com DuckDB em memória e persistência serverless no Neon Postgres, latência &lt; 15ms p99.<br/>"
                  "• Automação de pipelines de dados e web mining estruturado com curl_cffi (bypass TLS), Lexbor e sanitização determinística.", bullet_style),
        Spacer(1, 3),

        Paragraph("FORMAÇÃO ACADÊMICA & CERTIFICAÇÕES REAIS", section_style),
        Paragraph("• <b>Tecnólogo em Gestão da Tecnologia da Informação</b> | UniCesumar (2024 – 2026).<br/>"
                  "• <b>Honras GitHub:</b> Pull Shark 9x Gold (1.661 PRs mesclados), Galaxy Brain Tier 4, Pair Extraordinaire, Quickdraw, YOLO.<br/>"
                  "• <b>Laudo Médico Oficial PcD:</b> Dra. Alícia de Siqueira (CRM/SC 43254), Clínica VitalVida — Enquadramento Leis 13.146/15 e 8.213/91.", body_style)
    ]
    return build_pdf("01_CV_STAFF_AI_ENGINEER_MCP_ATS100.pdf", story)

def gerar_carta_staff_ai():
    story = [
        Paragraph("MÁRCIO KREFTA FONTELLA", name_style),
        Paragraph("Carta de Apresentação • Candidatura: Staff / Principal AI Engineer (Agentic Systems)", role_style),
        Paragraph("Florianópolis, SC • WhatsApp: (48) 98835-0819 • mkfgemini@gmail.com • linkedin.com/in/marciokrefta", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=8),

        Paragraph("<b>À Equipe de Engenharia e Talent Acquisition,</b>", letter_body_style),
        Paragraph("A maior dor de empresas que implementam Inteligência Artificial hoje não é criar prompts: é <b>controlar faturas de inferência que explodem</b>, <b>eliminar alucinações em produção</b> e <b>construir arquiteturas de contexto determinísticas</b>. É exatamente essa lacuna que eu resolvo.", letter_body_style),
        Paragraph("Sou Lead AI Engineer e Arquiteto Python com mais de <b>1.661 Pull Requests homologados no GitHub (condecoração oficial Pull Shark 9x Gold)</b>. Em vez de abstrações teóricas, entrego código em produção: opero servidores nativos do <b>Model Context Protocol (MCP stdio e SSE)</b> com JSON-RPC 2.0 e implemento engenharia de <b>Prefix Caching que reduz custos de inferência de LLMs em 80%</b>.", letter_body_style),
        Paragraph("Na TACO Assessoria Tech, liderei a integração de múltiplos modelos de linguagem e fluxos RAG que reduziram ciclos de produção em 40%, operando infraestrutura robusta em Linux Ubuntu (AWS e Oracle Cloud) com FastAPI e DuckDB para processamento vetorial e colunar de baixíssima latência (&lt; 15ms).", letter_body_style),
        Paragraph("Minha base em Florianópolis ('Ilha do Silício') combina a dedicação presencial/híbrida local com disponibilidade total para desafios de liderança técnica remota. Busco atuar na linha de frente do desenvolvimento de sistemas autônomos que demandam escala, previsibilidade matemática e governança de dados.", letter_body_style),
        Paragraph("Coloco-me à disposição para um alinhamento técnico imediato de 15 minutos pelo WhatsApp ou Google Meet.", letter_body_style),
        Spacer(1, 10),
        Paragraph("Atenciosamente,<br/><b>Márcio Krefta Fontella</b><br/>Lead AI Engineer & Arquiteto Python | GitHub: @kreftamarcio", letter_body_style)
    ]
    return build_pdf("01_CARTA_STAFF_AI_ENGINEER_MCP.pdf", story)

# ==============================================================================
# 2. ARQUÉTIPO 2: PYTHON SYSTEMS ARCHITECT (GLOBAL USD / REMOTE TECH)
# ==============================================================================
def gerar_cv_python_usd():
    story = [
        Paragraph("MARCIO KREFTA FONTELLA", name_style),
        Paragraph("Python Systems Architect & Async Backend Engineer • Model Context Protocol (MCP) • Top 1% GitHub", role_style),
        Paragraph("Florianopolis, SC, Brazil (US/EU Hours) • Remote Global • WhatsApp: +55 (48) 98835-0819 • mkfgemini@gmail.com • github.com/kreftamarcio", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=4),

        Paragraph("EXECUTIVE SUMMARY (3-SECOND TECHNICAL HOOK)", section_style),
        Paragraph("High-throughput Python Systems Architect specializing in asynchronous distributed backends, LLM agentic orchestration, and extreme low-latency data pipelines. <b>Top 1% Global on GitHub with 1,661 merged atomic Pull Requests (Pull Shark 9x Gold)</b> and 100% Ed25519 cryptographic commit verification. Production architect of <b>Model Context Protocol (MCP stdio/SSE)</b> servers and <b>Prefix Caching algorithms achieving -80% LLM inference API costs</b>. Independent Contractor (PJ / W8-BEN ready).", body_style),
        Spacer(1, 3),

        Paragraph("CORE SKILLS & TECHNICAL ARSENAL", section_style),
        Paragraph("<b>Core Languages & Frameworks:</b> Python 3.12+ (Asyncio, High-Concurrency, Pydantic v2), FastAPI, DuckDB, PostgreSQL (Neon Serverless), TypeScript.<br/>"
                  "<b>AI & Context Engineering:</b> Model Context Protocol (MCP), JSON-RPC 2.0, Prefix Caching (-80% Token Cost), Multi-Agent Orchestration, RAG Pipelines.<br/>"
                  "<b>Systems & Cloud:</b> Linux ARM64 / Ubuntu, Docker, AWS EC2, Oracle Cloud VPS, GitHub Actions CI/CD, Network Masquerade, Reverse Proxies.", body_style),
        Spacer(1, 3),

        Paragraph("PROFESSIONAL EXPERIENCE", section_style),
        Paragraph("<b>Lead AI Engineer & Principal Python Architect</b> | TACO Tech Solutions (Aug 2024 – Present) • Remote", job_title_style),
        Paragraph("• Designed resilient multi-LLM orchestration engines and automated content pipelines, reducing processing turnarounds by 40%.<br/>"
                  "• Implemented zero-hallucination semantic validation and prompt prefix caching, slashing OpenAI and Anthropic API token expenses by 80%.<br/>"
                  "• Architected asynchronous event-driven microservices with FastAPI and DuckDB, maintaining sub-15ms p99 query performance.<br/>"
                  "• Deployed and maintained production Linux VPS instances on AWS and Oracle Cloud with automated health-checks and failover circuits.", bullet_style),

        Paragraph("<b>Founder & Backend Systems Architect</b> | Q1 Digital (2024 – Present) • Florianopolis, Brazil", job_title_style),
        Paragraph("• Built production Model Context Protocol (MCP stdio and SSE) microservices integrating specialized developer toolings and column stores.<br/>"
                  "• Engineered robust scraping and ETL ingestion pipelines handling high-concurrency requests with TLS fingerprint evasion (curl_cffi, Lexbor).<br/>"
                  "• Implemented complete CI/CD automation with GitHub Actions, enforcing strict AST static analysis and cryptographic tag publication.", bullet_style),
        Spacer(1, 3),

        Paragraph("EDUCATION & PROVEN ACHIEVEMENTS", section_style),
        Paragraph("• <b>B.S. in Information Technology Management</b> | UniCesumar (2024 – 2026).<br/>"
                  "• <b>GitHub Recognition:</b> Pull Shark 9x Gold (1,661 merged atomic PRs), Galaxy Brain Tier 4, Pair Extraordinaire, Quickdraw.<br/>"
                  "• <b>Contracting Framework:</b> Available as Independent Contractor (Invoice / Offshore PJ), zero Brazilian labor law overhead.", body_style)
    ]
    return build_pdf("02_CV_PYTHON_ARCHITECT_USD_ATS100.pdf", story)

def gerar_carta_python_usd():
    story = [
        Paragraph("MARCIO KREFTA FONTELLA", name_style),
        Paragraph("Cover Letter • Application: Senior Python Systems Architect / AI Infrastructure Engineer (Remote USD)", role_style),
        Paragraph("Florianopolis, SC, Brazil (UTC-3 / US Eastern aligned) • WhatsApp: +55 (48) 98835-0819 • mkfgemini@gmail.com", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=8),

        Paragraph("<b>Dear Hiring Team and Engineering Leadership,</b>", letter_body_style),
        Paragraph("When scaling AI-native applications, engineering leaders face two immediate bottlenecks: <b>uncontrolled LLM inference latency/costs</b> and <b>brittle synchronous glue-code</b> that breaks under real-world payloads. I architect systems that eliminate both.", letter_body_style),
        Paragraph("I am a Lead Python Systems Architect with a verified proof-of-work of <b>1,661 merged atomic Pull Requests on GitHub (Pull Shark 9x Gold badge)</b>. My engineering practice is rooted in production reality: I build asynchronous <b>FastAPI + DuckDB</b> services, implement native <b>Model Context Protocol (MCP stdio/SSE)</b> servers, and deploy <b>Prompt Prefix Caching architectures that reduce inference bills by 80%</b>.", letter_body_style),
        Paragraph("At TACO Tech, I spearheaded multi-agent pipelines and hybrid RAG search architectures that shortened content operations by 40%, managing Linux cloud instances across AWS and Oracle Cloud with strict AST validation and sub-15ms data access times.", letter_body_style),
        Paragraph("Operating from Florianopolis ('Brazil's Silicon Island') within US business hours, I am fully equipped for high-autonomy collaboration as an <b>Independent Contractor (PJ / W8-BEN)</b> with instant onboarding.", letter_body_style),
        Paragraph("I would welcome the opportunity to discuss your architectural roadmap in a brief technical discussion.", letter_body_style),
        Spacer(1, 10),
        Paragraph("Sincerely,<br/><b>Marcio Krefta Fontella</b><br/>Lead Python Architect & AI Engineer | GitHub: @kreftamarcio", letter_body_style)
    ]
    return build_pdf("02_CARTA_PYTHON_ARCHITECT_USD.pdf", story)

# ==============================================================================
# 3. ARQUÉTIPO 3: SENIOR ML & PYTHON ENGINEER (AFIRMATIVA PCD - LEI 8.213/91)
# ==============================================================================
def gerar_cv_pcd():
    story = [
        Paragraph("MÁRCIO KREFTA FONTELLA", name_style),
        Paragraph("Desenvolvedor Python Sênior & Machine Learning (Vaga Afirmativa PcD) • 1.661 PRs GitHub", role_style),
        Paragraph("Florianópolis, SC • Remoto Brasil • WhatsApp: (48) 98835-0819 • mkfgemini@gmail.com • Laudo CRM/SC 43254 Homologado", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=4),

        Paragraph("ENQUADRAMENTO LEGAL PCD & RESUMO TÉCNICO EXECUTIVO", section_style),
        Paragraph("Desenvolvedor Python Sênior com <b>enquadramento legal 100% documentado na Lei de Cotas (Lei 8.213/91, Art. 93) e Lei Brasileira de Inclusão (Lei 13.146/15)</b>, respaldado por <b>Laudo Médico Oficial emitido pela Dra. Alícia de Siqueira (CRM/SC 43254, Clínica VitalVida - Florianópolis/SC)</b>. Excelência técnica comprovada por <b>1.661 Pull Requests atômicos mergeados no GitHub (Pull Shark 9x Gold)</b>. Especialista em automação de Machine Learning, APIs RESTful de alta performance com FastAPI, bancos de dados PostgreSQL e arquiteturas de Inteligência Artificial generativa.", body_style),
        Spacer(1, 3),

        Paragraph("HABILIDADES TÉCNICAS AUDITADAS (100% MATCH ATS)", section_style),
        Paragraph("<b>Desenvolvimento Back-End & APIs:</b> Python 3.12+ (Asyncio, Pytest), Desenvolvimento de APIs RESTful, FastAPI, Node.js, Webhooks, JSON-RPC 2.0.<br/>"
                  "<b>Bancos de Dados & Engenharia de Dados:</b> PostgreSQL Serverless (Neon), DuckDB (colunar em memória), SQL Avançado, Pipelines de ETL.<br/>"
                  "<b>Machine Learning & Modelos de IA:</b> Orquestração de LLMs, Model Context Protocol (MCP), RAG Híbrido, Prefix Caching (-80% de custo de inferência).<br/>"
                  "<b>DevOps, Nuvem & Qualidade:</b> Docker, Linux (Ubuntu/Debian), AWS, Oracle Cloud VPS, CI/CD GitHub Actions, Testes Automatizados com Pytest.", body_style),
        Spacer(1, 3),

        Paragraph("EXPERIÊNCIA PROFISSIONAL COMPROVADA", section_style),
        Paragraph("<b>Lead AI Engineer & Desenvolvedor Python Principal</b> | TACO Assessoria Tech (ago/2024 – o momento) • Remoto", job_title_style),
        Paragraph("• Desenvolvimento de APIs RESTful com FastAPI e integração com banco de dados PostgreSQL e serviços de mensageria em tempo real.<br/>"
                  "• Implementação de pipelines automatizados de Machine Learning e modelos de IA com testes unitários rigorosos (Pytest) e CI/CD.<br/>"
                  "• Arquitetura de microsserviços em servidores Linux (Ubuntu) na AWS e Oracle Cloud com circuit breakers e monitoramento contínuo.<br/>"
                  "• Otimização de consultas SQL e ingestão de dados colunares via DuckDB, reduzindo tempo de resposta de relatórios analíticos em 40%.", bullet_style),

        Paragraph("<b>Desenvolvedor de Software & Fundador</b> | Q1 Digital (2024 – o momento) • Florianópolis, SC", job_title_style),
        Paragraph("• Engenharia de microsserviços Python assíncronos e integração de ferramentas com Model Context Protocol (MCP stdio/SSE).<br/>"
                  "• Criação de rotinas de testes determinísticos e validação estática de código com 100% de integridade criptográfica no GitHub.<br/>"
                  "• Deploy de containers Docker e administração de VPS Linux em ambientes de alta disponibilidade.", bullet_style),
        Spacer(1, 3),

        Paragraph("FORMAÇÃO ACADÊMICA & CONFORMIDADE MÉDICA", section_style),
        Paragraph("• <b>Tecnólogo em Gestão de Tecnologia da Informação</b> | UniCesumar (2024 – 2026).<br/>"
                  "• <b>Laudo Médico Homologado:</b> Dra. Alícia de Siqueira (CRM/SC 43254), Clínica VitalVida — Enquadramento PcD para preenchimento imediato de vaga.<br/>"
                  "• <b>Reconhecimento GitHub:</b> 1.661 PRs (Pull Shark 9x Gold), Top 1% Global de consistência e entrega de código.", body_style)
    ]
    return build_pdf("03_CV_SENIOR_ML_PCD_AFIRMATIVA_ATS100.pdf", story)

def gerar_carta_pcd():
    story = [
        Paragraph("MÁRCIO KREFTA FONTELLA", name_style),
        Paragraph("Carta de Apresentação • Vaga Afirmativa PcD: Desenvolvedor Python / Machine Learning Sênior", role_style),
        Paragraph("Florianópolis, SC • WhatsApp: (48) 98835-0819 • mkfgemini@gmail.com • Laudo Médico: CRM/SC 43254", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=8),

        Paragraph("<b>À Equipe de Recursos Humanos, Diversidade & Inclusão e Liderança de Engenharia,</b>", letter_body_style),
        Paragraph("Apresento minha candidatura para a posição afirmativa de <b>Desenvolvedor Python / Machine Learning Sênior</b>, unindo <b>conformidade jurídica documental imediata (Lei 8.213/91, Art. 93)</b> com <b>alta performance comprovada em engenharia de software</b>.", letter_body_style),
        Paragraph("Minha elegibilidade para cota PcD está plenamente atestada por <b>Laudo Médico Oficial emitido pela Dra. Alícia de Siqueira (CRM/SC 43254, Clínica VitalVida - Florianópolis/SC)</b>, em total concordância com os preceitos da Lei Brasileira de Inclusão (Lei 13.146/15), disponível para entrega e validação imediata no processo seletivo.", letter_body_style),
        Paragraph("Tecnicamente, entrego senioridade de código real: acumulo mais de <b>1.661 Pull Requests mesclados no GitHub (condecoração oficial Pull Shark 9x Gold)</b>, operando diariamente na construção de <b>APIs RESTful em FastAPI</b>, bancos de dados <b>PostgreSQL</b> e <b>DuckDB</b>, além de orquestração de <b>modelos de IA e servidores MCP (Model Context Protocol)</b>.", letter_body_style),
        Paragraph("Na TACO Assessoria Tech, liderei projetos de engenharia de dados e IA generativa que aumentaram a eficiência operacional em 40%, garantindo estabilidade em servidores Linux (AWS/Oracle Cloud) e testes automatizados com Pytest.", letter_body_style),
        Paragraph("Minha meta é contribuir diretamente para o produto e a escalabilidade dos serviços da companhia, com autonomia técnica, comprometimento ético e comunicação clara.", letter_body_style),
        Spacer(1, 10),
        Paragraph("Atenciosamente,<br/><b>Márcio Krefta Fontella</b><br/>Desenvolvedor Python Sênior & Machine Learning | WhatsApp: (48) 98835-0819", letter_body_style)
    ]
    return build_pdf("03_CARTA_SENIOR_ML_PCD_AFIRMATIVA.pdf", story)

# ==============================================================================
# 4. ARQUÉTIPO 4: LEAD AI AUTOMATION & GROWTH ENGINEER
# ==============================================================================
def gerar_cv_growth():
    story = [
        Paragraph("MÁRCIO KREFTA FONTELLA", name_style),
        Paragraph("Lead AI Automation & Growth Engineer • Python • LLM Orchestration • 1.661 PRs GitHub", role_style),
        Paragraph("Florianópolis, SC • Remoto / Híbrido • WhatsApp: (48) 98835-0819 • mkfgemini@gmail.com • linkedin.com/in/marciokrefta", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=4),

        Paragraph("PERFIL EXECUTIVO & VISÃO DE PRODUTO / GROWTH (3-SECOND HOOK)", section_style),
        Paragraph("Engenheiro líder em automação de produtos digitais unindo tecnologia de ponta em Python, orquestração de múltiplos LLMs e estratégias de aceleração de negócios. <b>Top 1% Global no GitHub com 1.661 PRs atômicos (Pull Shark 9x Gold)</b>. Arquiteto de esteiras de automação inteligente (IA > CRM > Messaging) que reduziram o ciclo de entrega de produtos em 40% e custos operacionais de API em 80% via Prefix Caching.", body_style),
        Spacer(1, 3),

        Paragraph("HABILIDADES DE TECNOLOGIA & ESCALABILIDADE DE PRODUTO", section_style),
        Paragraph("<b>Engenharia & Back-End:</b> Python 3.12+, FastAPI, Node.js, Webhooks, Arquitetura Orientada a Eventos, DuckDB, PostgreSQL.<br/>"
                  "<b>IA & Automação Inteligente:</b> Model Context Protocol (MCP), Integração de LLMs (Gemini, Claude, GPT), RAG Híbrido, Prefix Caching (-80% custo).<br/>"
                  "<b>Growth, Analytics & DevOps:</b> Automação de CRM/Pipelines, Linux VPS, Docker, GA4 / Dashboards de Performance, CI/CD GitHub Actions.", body_style),
        Spacer(1, 3),

        Paragraph("HISTÓRICO PROFISSIONAL & IMPACTO MENSURÁVEL", section_style),
        Paragraph("<b>Lead AI Engineer & Automação de Produto</b> | TACO Assessoria Tech (ago/2024 – o momento) • Remoto / Fpolis", job_title_style),
        Paragraph("• Liderou a integração entre engenharia de software e inteligência artificial generativa do briefing técnico ao deploy em produção.<br/>"
                  "• Desenvolveu e implantou fluxos automatizados (LLM > tratamento semântico > CRM > mensageria), reduzindo ciclos operacionais em 40%.<br/>"
                  "• Concebeu e publicou plataforma institucional com SEO técnico avançado, APIs integradas e tempo de carregamento &lt; 1.2s.<br/>"
                  "• Estruturou dashboards analíticos de conversão e telemetria de chamadas de LLM, otimizando custo por transação em 80%.", bullet_style),

        Paragraph("<b>Fundador & Desenvolvedor de Soluções</b> | Q1 Digital (2024 – o momento) • Florianópolis, SC", job_title_style),
        Paragraph("• Criação de soluções customizadas de software em Python e integrações de APIs com foco em automação de tarefas corporativas.<br/>"
                  "• Implementação de servidores Model Context Protocol para consumo ágil de dados analíticos em tempo real.", bullet_style),
        Spacer(1, 3),

        Paragraph("FORMAÇÃO ACADÊMICA & RECONHECIMENTOS", section_style),
        Paragraph("• <b>Tecnólogo em Gestão de TI</b> | UniCesumar (2024 – 2026).<br/>"
                  "• <b>GitHub Oficial:</b> 1.661 Pull Requests homologados (Pull Shark 9x Gold, Galaxy Brain Tier 4, Pair Extraordinaire).<br/>"
                  "• <b>Laudo Médico PcD:</b> Dra. Alícia de Siqueira (CRM/SC 43254) — Elegibilidade plena para ações de inclusão e cota legal.", body_style)
    ]
    return build_pdf("04_CV_LEAD_AI_AUTOMATION_GROWTH_ATS100.pdf", story)

def gerar_carta_growth():
    story = [
        Paragraph("MÁRCIO KREFTA FONTELLA", name_style),
        Paragraph("Carta de Apresentação • Candidatura: Lead AI Automation & Growth Engineer", role_style),
        Paragraph("Florianópolis, SC • WhatsApp: (48) 98835-0819 • mkfgemini@gmail.com • linkedin.com/in/marciokrefta", contact_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0284C7"), spaceBefore=3, spaceAfter=8),

        Paragraph("<b>À Equipe de Liderança e Gestão de Produto / Growth,</b>", letter_body_style),
        Paragraph("Em empresas em fase de escala rápida, o maior diferencial competitivo é a capacidade de <b>conectar código robusto diretamente com os ponteiros de negócio</b>: aquisição de clientes, eficiência operacional e redução radical de custos de tecnologia.", letter_body_style),
        Paragraph("Sou Lead AI Automation Engineer com uma trajetória alicerçada em entrega contínua: acumulo mais de <b>1.661 Pull Requests mesclados no GitHub (reconhecimento oficial Pull Shark 9x Gold)</b>. Na prática, integro modelos de IA generativa com esteiras de CRM e produtos digitais, transformando processos manuais lentos em pipelines determinísticos de alta velocidade.", letter_body_style),
        Paragraph("Na TACO Assessoria Tech, liderei iniciativas que <b>reduziram o ciclo de entrega de soluções digitais em 40%</b> e cortei <b>faturas de inferência de APIs em 80%</b> através de arquiteturas pioneiras de Prefix Caching e Model Context Protocol (MCP).", letter_body_style),
        Paragraph("Sediado em Florianópolis ('Ilha do Silício'), trago uma mentalidade voltada a resolver problemas reais com simplicidade arquitetural, velocidade de prototipagem e estabilidade de produção em Linux e nuvem.", letter_body_style),
        Paragraph("Estou à disposição para uma conversa de 15 minutos para demonstrar como nossas automações podem gerar tração imediata.", letter_body_style),
        Spacer(1, 10),
        Paragraph("Atenciosamente,<br/><b>Márcio Krefta Fontella</b><br/>Lead AI Automation Engineer | WhatsApp: (48) 98835-0819", letter_body_style)
    ]
    return build_pdf("04_CARTA_LEAD_AI_AUTOMATION_GROWTH.pdf", story)

if __name__ == "__main__":
    print("Iniciando geração da Suíte de Currículos e Cartas ATS-100...")
    gerar_cv_staff_ai()
    gerar_carta_staff_ai()
    gerar_cv_python_usd()
    gerar_carta_python_usd()
    gerar_cv_pcd()
    gerar_carta_pcd()
    gerar_cv_growth()
    gerar_carta_growth()
    print("Suíte de 8 documentos gerada com sucesso no Google Drive!")
