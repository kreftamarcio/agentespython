#!/usr/bin/env python3
"""
global_masterclasses_vault.py
================================================================================
🎓 COFRE GLOBAL DE MASTERCLASSES DE PYTHON COM IA — HUB CIENTÍFICO SOBERANO
Curadoria Definitiva das Maiores Masterclasses, Maratonas e Hackathons do Mundo:
  - Andrej Karpathy (Zero to Hero, nanoGPT, minbpe, GPT-2 Reproduction, LLM 101n)
  - Harvard University (CS50P 16h com David Malan & CS50 AI com Brian Yu)
  - Stanford University (CS25 Transformers, CS229 ML, CS224N NLP, CS231N Vision)
  - MIT (6.S191 Deep Learning com Alexander Amini & Ava Soleimany)
  - Fast.ai (Practical Deep Learning for Coders com Jeremy Howard)
  - NASA Open Science 101 (TOPS) & Space Apps Challenge Hackathon
  - Global AI Hackathons (Hack-Nation AI, Binance Agentic AI, Kiroween, Codegeist)
  - Mestres do Python (David Beazley, Raymond Hettinger, Łukasz Langa)
Formatado com Ergonomia Cognitiva para Cientistas Neurodivergentes e Autodidatas.
================================================================================
"""

from __future__ import annotations

import json
from dataclasses import asdict
from enum import StrEnum
from pathlib import Path
from typing import Any

import duckdb
from pydantic import BaseModel, ConfigDict, Field

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DB_PATH = HUB_ROOT / "telemetry" / "scientific_masterclasses.duckdb"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. ESQUEMAS ESTRITOS PYDANTIC V2 (SPEC-DRIVEN)
# ==============================================================================
class TrackCategory(StrEnum):
    FOUNDATIONS_LLM = "Foundations & LLMs from Scratch"
    HARVARD_STANFORD_MIT = "Ivy League Academic Masters"
    AGENTIC_AI_HACKATHONS = "Agentic AI & Global Hackathons"
    NASA_OPEN_SCIENCE = "NASA Open Science & Space Astrophysics"
    PYTHON_INTERNAL_MASTERY = "Python Systems, AST & Concurrency"


class MasterclassCourse(BaseModel):
    """Especificação formal de um curso ou masterclass de elite."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    course_id: str
    title: str
    instructor: str
    institution: str
    category: TrackCategory
    duration_hours: float
    youtube_url: str
    repo_url: str | None = None
    level: str = "Intermediário/Avançado"
    neurodivergent_focus: str
    core_algorithms: list[str]
    code_pattern_summary: str


class GlobalHackathon(BaseModel):
    """Especificação formal de maratona ou hackathon global de IA."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    hackathon_id: str
    name: str
    organizer: str
    theme: str
    dates: str
    official_url: str
    prize_pool_usd: str
    datasets_provided: list[str]
    starter_tech_stack: list[str]
    recommended_strategy: str


# ==============================================================================
# 2. CATÁLOGO GLOBAL SOBERANO DE MASTERCLASSES
# ==============================================================================
MASTERCLASSES_REGISTRY: list[MasterclassCourse] = [
    # --- Trilha Andrej Karpathy ---
    MasterclassCourse(
        course_id="karpathy-zero-to-hero",
        title="Neural Networks: Zero to Hero (Coleção Completa)",
        instructor="Andrej Karpathy",
        institution="Eureka Labs / Ex-Tesla AI / Ex-OpenAI",
        category=TrackCategory.FOUNDATIONS_LLM,
        duration_hours=24.5,
        youtube_url="https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ",
        repo_url="https://github.com/karpathy/micrograd",
        level="Avançado (Primeiros Princípios)",
        neurodivergent_focus="Didática hiperfocada em código puro: constrói o autograd do zero (micrograd) antes de qualquer framework.",
        core_algorithms=["Autograd Engine", "Backpropagation por Cálculo Simbólico", "Bigram/Trigram Language Models", "Multi-Layer Perceptron (MLP)", "BatchNorm Internals"],
        code_pattern_summary="Implementação de autograd escalar com DAG reversa: `loss.backward()` construído via topological sort em Python puro.",
    ),
    MasterclassCourse(
        course_id="karpathy-nanogpt",
        title="Let's build GPT: from scratch, in code, spelled out",
        instructor="Andrej Karpathy",
        institution="Ex-OpenAI / Tesla",
        category=TrackCategory.FOUNDATIONS_LLM,
        duration_hours=2.2,
        youtube_url="https://www.youtube.com/watch?v=kCc8FmEb1nY",
        repo_url="https://github.com/karpathy/nanoGPT",
        level="Avançado",
        neurodivergent_focus="Do token ao texto gerado em 2 horas: causal self-attention desmistificado em uma única tela.",
        core_algorithms=["Causal Self-Attention", "Multi-Head Attention", "LayerNorm", "Residual Connections", "Cross-Entropy Loss Autoregressivo"],
        code_pattern_summary="Equação Q, K, V implementada com matriz de máscara triangular `tril` e softmax causal em PyTorch puro.",
    ),
    MasterclassCourse(
        course_id="karpathy-minbpe",
        title="Let's build the GPT Tokenizer (minbpe)",
        instructor="Andrej Karpathy",
        institution="Eureka Labs",
        category=TrackCategory.FOUNDATIONS_LLM,
        duration_hours=2.5,
        youtube_url="https://www.youtube.com/watch?v=zduSFxRajkE",
        repo_url="https://github.com/karpathy/minbpe",
        level="Intermediário/Avançado",
        neurodivergent_focus="Elimina todo mistério de tokenizers: mostra byte-level BPE com dicionários Python e contagem de pares de bytes.",
        core_algorithms=["Byte Pair Encoding (BPE)", "Regex Pre-tokenization (GPT-4 / tiktoken)", "Vocab Merges", "Special Tokens Handling"],
        code_pattern_summary="Contagem de frequência de pares adjacentes em tuplas de inteiros e merge recursivo com substituição de ID.",
    ),
    MasterclassCourse(
        course_id="karpathy-gpt2-124m",
        title="Let's reproduce GPT-2 (124M): In One File of PyTorch",
        instructor="Andrej Karpathy",
        institution="Eureka Labs",
        category=TrackCategory.FOUNDATIONS_LLM,
        duration_hours=4.2,
        youtube_url="https://www.youtube.com/watch?v=l8pRSuU81PU",
        repo_url="https://github.com/karpathy/build-nanogpt",
        level="Master / PhD",
        neurodivergent_focus="Otimização de ponta a ponta: FlashAttention, DDP distribuído, Cosine Annealing e profiling de GPUs.",
        core_algorithms=["FlashAttention-2", "torch.compile Triton Kernels", "Gradient Accumulation", "Cosine Decay Schedule", "Weight Tying"],
        code_pattern_summary="Script único reproduzindo o GPT-2 124M com perdas idênticas ao paper oficial da OpenAI em H100s/A100s.",
    ),

    # --- Trilha Harvard & MIT ---
    MasterclassCourse(
        course_id="harvard-cs50p",
        title="CS50's Introduction to Programming with Python (Masterclass 16h)",
        instructor="David J. Malan",
        institution="Harvard University",
        category=TrackCategory.HARVARD_STANFORD_MIT,
        duration_hours=15.9,
        youtube_url="https://www.youtube.com/watch?v=nLRL_NcnK-4",
        repo_url="https://cs50.harvard.edu/python/2022/",
        level="Fundamental a Intermediário",
        neurodivergent_focus="Didática de alto impacto visual e ritmo calibrado: conceitos divididos em blocos atômicos com exemplos práticos.",
        core_algorithms=["Recursão", "File I/O Assíncrono", "Regex Determinístico", "OOP Avançado com Properties", "Decorators & Pytest"],
        code_pattern_summary="Fundamentos rigorosos de engenharia de software em Python com ênfase em testes automatizados e clean code.",
    ),
    MasterclassCourse(
        course_id="harvard-cs50-ai",
        title="CS50's Introduction to Artificial Intelligence with Python",
        instructor="Brian Yu & David J. Malan",
        institution="Harvard University",
        category=TrackCategory.HARVARD_STANFORD_MIT,
        duration_hours=12.0,
        youtube_url="https://www.youtube.com/watch?v=5NgNicANyqM",
        repo_url="https://cs50.harvard.edu/ai/2024/",
        level="Intermediário/Avançado",
        neurodivergent_focus="Mapeia IA clássica e moderna em grafos lógicos: busca em espaço de estados, inferência proposicional e redes neurais.",
        core_algorithms=["A* Search", "Minimax com Alpha-Beta Pruning", "Model Checking Proposicional", "Markov Decision Processes", "Q-Learning"],
        code_pattern_summary="Resolução de labirintos, jogos competitivos e deduções lógicas puras expressas em classes concisas Python.",
    ),
    MasterclassCourse(
        course_id="mit-6s191-deep-learning",
        title="MIT 6.S191: Introduction to Deep Learning",
        instructor="Alexander Amini & Ava Soleimany",
        institution="Massachusetts Institute of Technology (MIT)",
        category=TrackCategory.HARVARD_STANFORD_MIT,
        duration_hours=14.0,
        youtube_url="https://www.youtube.com/playlist?list=PLtBw6njkv4S_48N5b_e6kydp4vA4f3Y0G",
        repo_url="http://introtodeeplearning.com/",
        level="Intermediário/Avançado",
        neurodivergent_focus="Slides de densidade altíssima com animações geométricas da álgebra linear por trás de transformers e redes generativas.",
        core_algorithms=["Deep Sequence Modeling", "Convolutional Neural Networks", "Diffusion Models", "Transformers", "Reinforcement Learning"],
        code_pattern_summary="Laboratórios práticos em PyTorch/TensorFlow cobrindo desde geração de música até diagnóstico médico por imagem.",
    ),
    MasterclassCourse(
        course_id="stanford-cs25-transformers",
        title="Stanford CS25: Transformers United (V1, V2 & V3)",
        instructor="Ashish Vaswani, Andrej Karpathy, Aidan Gomez, Stanford Faculty",
        institution="Stanford University",
        category=TrackCategory.HARVARD_STANFORD_MIT,
        duration_hours=18.0,
        youtube_url="https://www.youtube.com/playlist?list=PLoROMvodv4rNiJRchCzutFw5ItR_ZNTCM",
        repo_url="https://web.stanford.edu/class/cs25/",
        level="PhD / Pesquisa de Fronteira",
        neurodivergent_focus="Discussões diretas com os inventores do Transformer sobre o porquê de cada decisão arquitetural.",
        core_algorithms=["Attention Is All You Need", "Vision Transformers (ViT)", "Retrieval Augmented Generation", "Mixture of Experts (MoE)", "Linear Attention"],
        code_pattern_summary="Análise das fronteiras de eficiência quadrática para linear em mecanismos de atenção e scaling laws.",
    ),

    # --- Trilha Fast.ai ---
    MasterclassCourse(
        course_id="fastai-practical-dl",
        title="Practical Deep Learning for Coders",
        instructor="Jeremy Howard",
        institution="Fast.ai / University of Queensland",
        category=TrackCategory.FOUNDATIONS_LLM,
        duration_hours=20.0,
        youtube_url="https://www.youtube.com/playlist?list=PLfYUBJiXbwPwpAgP_vC_vCsqX0Vw6eH8M",
        repo_url="https://github.com/fastai/course22",
        level="Todos os Níveis (Abordagem Top-Down)",
        neurodivergent_focus="Top-down pragmatic learning: primeiro coloca o modelo para rodar e treinar, depois estuda os tensores matemáticos.",
        core_algorithms=["Transfer Learning", "Stochastic Gradient Descent com Momentum", "Discriminative Layer Training", "1cycle Policy", "Diffusion"],
        code_pattern_summary="Criação de classificadores de visão e LLMs fine-tuned com 5 linhas de código utilizando a biblioteca fastai e PyTorch.",
    ),

    # --- Trilha NASA & Astrofísica ---
    MasterclassCourse(
        course_id="nasa-open-science-101",
        title="NASA Open Science 101 (TOPS - Transform to Open Science)",
        instructor="NASA Science Mission Directorate Scientists",
        institution="NASA HQ / Open Science Directorate",
        category=TrackCategory.NASA_OPEN_SCIENCE,
        duration_hours=10.0,
        youtube_url="https://www.youtube.com/c/NASASPACEAPPS",
        repo_url="https://github.com/nasa/Transform-to-Open-Science",
        level="Cientistas Autodidatas",
        neurodivergent_focus="Princípios FAIR (Findable, Accessible, Interoperable, Reusable): dados científicos abertos estruturados sem burocracia.",
        core_algorithms=["FAIR Data Workflows", "HDF5/NetCDF4 Cloud-Optimized Access", "Astrophysics Coordinates", "Satellite Photometry"],
        code_pattern_summary="Acesso programático a petabytes de dados de observação da Terra, exoplanetas e telescópios espaciais via APIs REST e Python.",
    ),

    # --- Trilha Python Internals & Masters ---
    MasterclassCourse(
        course_id="beazley-python-concurrency",
        title="Python Concurrency from the Ground Up & Generators: The Final Frontier",
        instructor="David Beazley",
        institution="PyCon Global / Dabeaz LLC",
        category=TrackCategory.PYTHON_INTERNAL_MASTERY,
        duration_hours=6.5,
        youtube_url="https://www.youtube.com/watch?v=MCs5OvhV9S4",
        repo_url="https://github.com/dabeaz",
        level="Master / C-Python Internals",
        neurodivergent_focus="Constrói um loop assíncrono e sistema operacional multitarefa cooperativo usando apenas `yield` em 45 minutos.",
        core_algorithms=["Corrotinas PEP 342", "Async/Await State Machines", "GIL Bypass Patterns", "Event Loop em Python Puro"],
        code_pattern_summary="Demonstração prática de que async/await é apenas uma máquina de estados sobre geradores e frames do interpretador CPython.",
    ),
    MasterclassCourse(
        course_id="hettinger-modern-python",
        title="Modern Python Dictionaries: A confluence of a dozen great ideas",
        instructor="Raymond Hettinger",
        institution="Python Core Developer / PyCon US",
        category=TrackCategory.PYTHON_INTERNAL_MASTERY,
        duration_hours=4.0,
        youtube_url="https://www.youtube.com/watch?v=npw4s1QTmPg",
        repo_url="https://github.com/raymondh",
        level="Avançado / Arquitetura",
        neurodivergent_focus="Visualização mental da tabela hash compacta: por que dicts em Python 3.6+ são 30% mais rápidos e ordenados.",
        core_algorithms=["Compact Hash Tables", "Open Addressing com Perturbação", "Sparsity Elimination", "Object Layout Optimization"],
        code_pattern_summary="Engenharia de baixo nível do tipo de dado mais importante do Python, essencial para otimização de KV-cache de LLMs.",
    ),
]


# ==============================================================================
# 3. HACKATHONS GLOBAIS DE IA & CIÊNCIA
# ==============================================================================
GLOBAL_HACKATHONS_REGISTRY: list[GlobalHackathon] = [
    GlobalHackathon(
        hackathon_id="nasa-space-apps-2026",
        name="NASA Space Apps Challenge Global",
        organizer="NASA Earth Science Division & International Space Partners",
        theme="Ciência Aberta, Exploração Espacial, Clima e IA Planetária",
        dates="Anual (Outubro/Novembro) - Submissões Globais",
        official_url="https://www.spaceappschallenge.org/",
        prize_pool_usd="Reconhecimento Global pela NASA + Convite VIP a Lançamento de Foguete",
        datasets_provided=["NASA Earthdata Search", "Exoplanet Archive Caltech", "James Webb Space Telescope FITS", "Mars Rover Imaging API"],
        starter_tech_stack=["Python 3.12", "Astropy", "DuckDB", "FastAPI", "Gemini 1.5/2.0 Vision API", "Leaflet/GeoPandas"],
        recommended_strategy="Construir aplicações web interativas que combinem visualização espacial com modelos generativos multimodais (Gemini Vision) para análise preditiva.",
    ),
    GlobalHackathon(
        hackathon_id="hack-nation-ai-8",
        name="Hack-Nation — Global AI Hackathon #8",
        organizer="Hack-Nation Global & Venture Lab",
        theme="Sistemas Agênticos Autônomos, Micro-SaaS de IA e Ferramentas Developer First",
        dates="27 e 28 de Fevereiro de 2027 (Inscrições Abertas)",
        official_url="https://hack-nation.ai/",
        prize_pool_usd="Aceleração Venture Lab + Rodadas de Anjo até US$ 250.000",
        datasets_provided=["Open Source Code Repositories", "Synthetic AI Benchmark Logs", "Real-Time Web Scraping APIs"],
        starter_tech_stack=["Python 3.12", "NetworkX StateGraph", "Groq LPUs", "ClickUp Brain Proxy :8123", "Tailwind + React/HTML"],
        recommended_strategy="Implementar workflows com grafos acíclicos dirigidos (DAGs) e loops de autocorreção que resolvem um problema específico de engenharia sem alucinação.",
    ),
    GlobalHackathon(
        hackathon_id="binance-agentic-ai",
        name="Beyond the Benchmark: The Binance Agentic AI Challenge",
        organizer="Binance Labs & AI Guild",
        theme="Agentes Autônomos de Inteligência Artificial para FinOps, Web3 e Governança",
        dates="Novembro/Dezembro 2026",
        official_url="https://hack-nation.ai/binance-agentic",
        prize_pool_usd="US$ 150.000 em Grants e Bounties",
        datasets_provided=["On-chain Streaming Events", "Market Telemetry Tick Data", "Smart Contract ABI Schemas"],
        starter_tech_stack=["Python 3.12", "uvloop", "DuckDB PyArrow", "Pydantic v2", "DeepSeek-R1 CoT"],
        recommended_strategy="Circuit breakers rigorosos com Pydantic v2 garantindo zero perda em execuções concorrentes com throughput superior a 500 tx/s.",
    ),
    GlobalHackathon(
        hackathon_id="kiroween-ai-2026",
        name="Kiroween AI 2026 Global Challenge",
        organizer="Dev.events & Global Developer Network",
        theme="Desenvolvimento de Software de Fronteira e Aplicações Completas com IA",
        dates="Aberto até 04 de Dezembro de 2026",
        official_url="https://dev.events/hackathons/kiroween-2026",
        prize_pool_usd="US$ 100.000 em Prêmios em Dinheiro",
        datasets_provided=["Multimodal Developer Telemetry", "User Experience Video Sessions", "Public API Sandboxes"],
        starter_tech_stack=["Python 3.12", "FastAPI", "E2B Sandboxes", "Trafilatura/Scrapling", "Claude 3.5 Sonnet / Groq"],
        recommended_strategy="Apresentar arquitetura híbrida de inferência ultrarrápida combinada com execução sandboxed segura para desenvolvedores.",
    ),
    GlobalHackathon(
        hackathon_id="codegeist-atlassian-2026",
        name="Codegeist 2026: Build with Context",
        organizer="Atlassian",
        theme="Aplicações Corporativas e Agentes com Contexto Profundo para Jira e Confluence",
        dates="Aberto até 22 de Dezembro de 2026",
        official_url="https://codegeist.devpost.com/",
        prize_pool_usd="US$ 125.000 em Premiações",
        datasets_provided=["Atlassian Teamwork Graph API", "Work Management Task Schemas", "Enterprise Knowledge Bases"],
        starter_tech_stack=["Python 3.12", "MCP Protocol", "ClickUp/Atlassian Graph Connectors", "DuckDB Semantic Index"],
        recommended_strategy="Utilizar o modelo Spec-Driven para orquestrar agentes que automatizam tarefas complexas sem sobrecarregar o usuário.",
    ),
]


# ==============================================================================
# 4. GESTOR E BANCO DE DADOS DUCKDB DO COFRE
# ==============================================================================
class GlobalMasterclassesVault:
    """Gerenciador e indexador de masterclasses e maratonas em DuckDB."""

    def __init__(self) -> None:
        self._init_duckdb()

    def _init_duckdb(self) -> None:
        """Sincroniza os registros formais com o banco colunar DuckDB."""
        with duckdb.connect(str(DB_PATH)) as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS masterclasses (
                    course_id VARCHAR PRIMARY KEY,
                    title VARCHAR,
                    instructor VARCHAR,
                    institution VARCHAR,
                    category VARCHAR,
                    duration_hours DOUBLE,
                    youtube_url VARCHAR,
                    repo_url VARCHAR,
                    level VARCHAR,
                    neurodivergent_focus VARCHAR,
                    core_algorithms VARCHAR,
                    code_pattern_summary VARCHAR
                );
                CREATE TABLE IF NOT EXISTS global_hackathons (
                    hackathon_id VARCHAR PRIMARY KEY,
                    name VARCHAR,
                    organizer VARCHAR,
                    theme VARCHAR,
                    dates VARCHAR,
                    official_url VARCHAR,
                    prize_pool_usd VARCHAR,
                    datasets_provided VARCHAR,
                    starter_tech_stack VARCHAR,
                    recommended_strategy VARCHAR
                );
                """
            )
            # Sincroniza masterclasses
            for c in MASTERCLASSES_REGISTRY:
                con.execute(
                    """
                    INSERT INTO masterclasses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (course_id) DO UPDATE SET
                        title = excluded.title,
                        duration_hours = excluded.duration_hours,
                        youtube_url = excluded.youtube_url;
                    """,
                    [
                        c.course_id,
                        c.title,
                        c.instructor,
                        c.institution,
                        c.category.value,
                        c.duration_hours,
                        c.youtube_url,
                        c.repo_url or "",
                        c.level,
                        c.neurodivergent_focus,
                        json.dumps(c.core_algorithms, ensure_ascii=False),
                        c.code_pattern_summary,
                    ],
                )

            # Sincroniza hackathons
            for h in GLOBAL_HACKATHONS_REGISTRY:
                con.execute(
                    """
                    INSERT INTO global_hackathons VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (hackathon_id) DO UPDATE SET
                        name = excluded.name,
                        dates = excluded.dates,
                        prize_pool_usd = excluded.prize_pool_usd;
                    """,
                    [
                        h.hackathon_id,
                        h.name,
                        h.organizer,
                        h.theme,
                        h.dates,
                        h.official_url,
                        h.prize_pool_usd,
                        json.dumps(h.datasets_provided, ensure_ascii=False),
                        json.dumps(h.starter_tech_stack, ensure_ascii=False),
                        h.recommended_strategy,
                    ],
                )

    def list_all_masterclasses(self, category: TrackCategory | None = None) -> list[MasterclassCourse]:
        """Lista masterclasses com filtro opcional por categoria."""
        if category:
            return [c for c in MASTERCLASSES_REGISTRY if c.category == category]
        return list(MASTERCLASSES_REGISTRY)

    def list_all_hackathons(self) -> list[GlobalHackathon]:
        """Lista todos os hackathons e maratonas registradas."""
        return list(GLOBAL_HACKATHONS_REGISTRY)

    def generate_neurodivergent_roadmap_mermaid(self) -> str:
        """Gera um mapa mental e roadmap de aprendizado em Mermaid para neurodivergentes."""
        mermaid = """graph TD
    classDef foundation fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f8fafc;
    classDef academic fill:#0f172a,stroke:#a855f7,stroke-width:2px,color:#f8fafc;
    classDef nasa fill:#022c22,stroke:#10b981,stroke-width:2px,color:#f8fafc;
    classDef hackathon fill:#3b0764,stroke:#ec4899,stroke-width:2px,color:#f8fafc;
    classDef core fill:#431407,stroke:#f97316,stroke-width:2px,color:#f8fafc;

    subgraph TRILHA_1["🧠 1. FUNDAMENTOS DE IA & LLMS DO ZERO"]
        K1["Andrej Karpathy: Zero to Hero (micrograd)"]:::foundation
        K2["Andrej Karpathy: nanoGPT (Attention from Scratch)"]:::foundation
        K3["Andrej Karpathy: minbpe (Tokenizers Desmistificados)"]:::foundation
        K4["Andrej Karpathy: Reproduzindo GPT-2 124M"]:::foundation
        K1 --> K2 --> K3 --> K4
    end

    subgraph TRILHA_2["🏛️ 2. MESTRADOS ACADÊMICOS GLOBAIS (IVY LEAGUE)"]
        H1["Harvard CS50P (16h Python David Malan)"]:::academic
        H2["Harvard CS50 AI (Search, Logic, Neural Nets)"]:::academic
        M1["MIT 6.S191 (Deep Learning Amini & Soleimany)"]:::academic
        S1["Stanford CS25 (Transformers United)"]:::academic
        H1 --> H2 --> M1 --> S1
    end

    subgraph TRILHA_3["🛰️ 3. NASA OPEN SCIENCE & ASTROFÍSICA"]
        N1["NASA Open Science 101 (TOPS FAIR Data)"]:::nasa
        N2["Astropy & NASA REST APIs (APOD, NeoWs, Exoplanets)"]:::nasa
        N3["NASA Space Apps Challenge Hackathon"]:::nasa
        N1 --> N2 --> N3
    end

    subgraph TRILHA_4["🏆 4. MARATONAS & HACKATHONS GLOBAIS"]
        HA1["Hack-Nation Global AI Hackathon (Venture Lab)"]:::hackathon
        HA2["Binance Agentic AI Challenge (Beyond Benchmark)"]:::hackathon
        HA3["Kiroween AI 2026 ($100k Prize)"]:::hackathon
        HA4["Codegeist 2026 (Atlassian Build with Context)"]:::hackathon
        HA1 --- HA2 --- HA3 --- HA4
    end

    subgraph TRILHA_5["⚡ 5. MASTERY DE PYTHON INTERNO & CONCORRÊNCIA"]
        D1["David Beazley: Concurrency from the Ground Up"]:::core
        R1["Raymond Hettinger: Modern Python Dictionaries"]:::core
        D1 --> R1
    end

    K4 -.-> HA1
    S1 -.-> HA2
    N3 -.-> HA3
    R1 -.-> TRILHA_1
"""
        return mermaid


def demo_vault() -> None:
    vault = GlobalMasterclassesVault()
    courses = vault.list_all_masterclasses()
    hacks = vault.list_all_hackathons()

    print("=" * 82)
    print(f"🎓 [COFRE DE MASTERCLASSES GLOBAIS] {len(courses)} Cursos de Elite | {len(hacks)} Hackathons")
    print("=" * 82)
    for c in courses[:4]:
        print(f"\n🎥 {c.title} ({c.duration_hours}h)")
        print(f"   Instrutor: {c.instructor} ({c.institution})")
        print(f"   YouTube:   {c.youtube_url}")
        print(f"   Foco Neurodivergente: {c.neurodivergent_focus}")
        print(f"   Algoritmos: {', '.join(c.core_algorithms[:3])}...")

    print("\n" + "=" * 82)
    print("🏆 [HACKATHONS GLOBAIS SELECIONADOS]")
    print("=" * 82)
    for h in hacks[:3]:
        print(f"\n🚀 {h.name} — {h.prize_pool_usd}")
        print(f"   Datas:     {h.dates} | URL: {h.official_url}")
        print(f"   Estratégia: {h.recommended_strategy}")
    print("=" * 82)


if __name__ == "__main__":
    demo_vault()

