"""
agentespython.ecosystem
=======================
Catálogo programático do ecossistema global Python + IA instalado no hub
(raspado ao vivo via PyPI + GitHub + Tavily e instalado via `uv`).
"""

from __future__ import annotations

import importlib.metadata
from dataclasses import dataclass


@dataclass(frozen=True)
class PythonToolSpec:
    package: str
    category: str
    repo: str
    purpose: str


GLOBAL_PYTHON_AI_STACK: tuple[PythonToolSpec, ...] = (
    # Runtime, Packaging & Quality
    PythonToolSpec("uv", "runtime_build", "astral-sh/uv", "Gerenciador de pacotes/venv ultra-rápido em Rust"),
    PythonToolSpec("ruff", "runtime_build", "astral-sh/ruff", "Linter e formatador Python em Rust"),
    PythonToolSpec("mypy", "quality_ast", "python/mypy", "Verificador estático de tipos"),
    PythonToolSpec("pytest", "quality_ast", "pytest-dev/pytest", "Framework de testes"),
    PythonToolSpec("libcst", "quality_ast", "Instagram/LibCST", "Concrete Syntax Tree para refatoração AST segura"),
    # AI Agents & MCP
    PythonToolSpec("pydantic-ai", "ai_agents", "pydantic/pydantic-ai", "Framework de agentes type-safe"),
    PythonToolSpec("langgraph", "ai_agents", "langchain-ai/langgraph", "Orquestração de grafos multiagente"),
    PythonToolSpec("dspy", "ai_agents", "stanfordnlp/dspy", "Otimização programática de prompts e pipelines"),
    PythonToolSpec("mcp", "mcp_protocol", "modelcontextprotocol/python-sdk", "SDK oficial Model Context Protocol"),
    PythonToolSpec("fastmcp", "mcp_protocol", "jlowin/fastmcp", "Servidores e clientes MCP rápidos em Python"),
    PythonToolSpec("litellm", "llm_routing", "BerriAI/litellm", "Gateway unificado de 100+ LLMs"),
    PythonToolSpec("instructor", "structured_io", "567-labs/instructor", "Saídas estruturadas validadas com Pydantic"),
    PythonToolSpec("pydantic", "structured_io", "pydantic/pydantic", "Validação de dados e contratos v2"),
    PythonToolSpec("logfire", "observability", "pydantic/logfire", "Observabilidade OpenTelemetry para agentes"),
    # Serving, HTTP & Resilience
    PythonToolSpec("fastapi", "serving_http", "fastapi/fastapi", "API ASGI de alta performance"),
    PythonToolSpec("granian", "serving_http", "emmett-framework/granian", "Servidor HTTP/ASGI/RSGI em Rust"),
    PythonToolSpec("httpx", "serving_http", "encode/httpx", "Cliente HTTP/2 assíncrono"),
    PythonToolSpec("tenacity", "serving_http", "jd/tenacity", "Retries e backoff exponencial"),
    # Data, Vector & Scraping
    PythonToolSpec("polars", "data_vector", "pola-rs/polars", "DataFrames ultra-rápidos em Rust/Arrow"),
    PythonToolSpec("duckdb", "data_vector", "duckdb/duckdb", "SQL analítico embarcado OLAP"),
    PythonToolSpec("lancedb", "data_vector", "lancedb/lancedb", "Banco vetorial multimodal serverless"),
    PythonToolSpec("marimo", "notebooks", "marimo-team/marimo", "Notebooks Python reativos e reproduzíveis"),
    PythonToolSpec("crawl4ai", "scraping", "unclecode/crawl4ai", "Crawler/scraper assíncrono para LLMs"),
    PythonToolSpec("scrapling", "scraping", "D4Vinci/Scrapling", "Scraping adaptativo anti-bot em Python"),
    # Extreme Global Scrape Expansion (CLI, Serialization, Quality/Security, AI SDKs, Agents, RAG)
    PythonToolSpec("typer", "cli_ux", "fastapi/typer", "CLIs modernos baseados em type hints"),
    PythonToolSpec("rich", "cli_ux", "Textualize/rich", "Renderização rica e tabelas no terminal"),
    PythonToolSpec("textual", "cli_ux", "Textualize/textual", "Framework TUI reativo em Python"),
    PythonToolSpec("orjson", "serialization", "ijl/orjson", "JSON ultra-rápido em Rust"),
    PythonToolSpec("msgspec", "serialization", "jcrist/msgspec", "Serialização e validação de schemas em C"),
    PythonToolSpec("loguru", "observability", "Delgan/loguru", "Logging Python simplificado"),
    PythonToolSpec("structlog", "observability", "hynek/structlog", "Logging estruturado para produção"),
    PythonToolSpec("hypothesis", "quality_ast", "HypothesisWorks/hypothesis", "Testes baseados em propriedades (PBT)"),
    PythonToolSpec("bandit", "security", "PyCQA/bandit", "Análise estática de segurança em Python"),
    PythonToolSpec("pyright", "quality_ast", "microsoft/pyright", "Type checker estático rápido"),
    PythonToolSpec("respx", "testing", "lundberg/respx", "Mocking determinístico para httpx"),
    PythonToolSpec("coverage", "testing", "nedbat/coveragepy", "Cobertura de código para testes"),
    PythonToolSpec("anyio", "async_core", "agronholm/anyio", "Concorrência estruturada (TaskGroup)"),
    PythonToolSpec("diskcache", "caching", "grantjenks/python-diskcache", "Cache persistente rápido em disco"),
    PythonToolSpec("aiolimiter", "resilience", "mjpieters/aiolimiter", "Rate limiter leaky-bucket assíncrono"),
    PythonToolSpec("taskiq", "async_queue", "taskiq-python/taskiq", "Filas de tarefas assíncronas distribuídas"),
    PythonToolSpec("openai", "ai_sdks", "openai/openai-python", "SDK oficial OpenAI & APIs compatíveis"),
    PythonToolSpec("anthropic", "ai_sdks", "anthropics/anthropic-sdk-python", "SDK oficial Anthropic Claude"),
    PythonToolSpec("google-genai", "ai_sdks", "googleapis/python-genai", "SDK oficial Google Gemini"),
    PythonToolSpec("agno", "ai_agents", "agno-agi/agno", "Framework multiagente de alta velocidade"),
    PythonToolSpec("smolagents", "ai_agents", "huggingface/smolagents", "Agentes de código minimalistas Hugging Face"),
    PythonToolSpec("google-adk", "ai_agents", "google/adk-python", "Agent Development Kit oficial do Google"),
    PythonToolSpec("qdrant-client", "vector_db", "qdrant/qdrant-client", "Cliente vetorial Qdrant"),
    PythonToolSpec("tiktoken", "tokenizers", "openai/tiktoken", "Tokenizador BPE rápido"),
    PythonToolSpec("chonkie", "rag_chunking", "chonkie-inc/chonkie", "Chunking semântico rápido para RAG"),
    PythonToolSpec("markitdown", "doc_parsing", "microsoft/markitdown", "Conversor universal de documentos para Markdown"),
    PythonToolSpec("pymupdf", "doc_parsing", "pymupdf/PyMuPDF", "Extração ultra-rápida de PDFs e textos"),
    PythonToolSpec("mem0ai", "agent_memory", "mem0ai/mem0", "Camada de memória persistente para agentes"),
    # Deep Extraction Wave 2 (Type Checking, Profiling, Streaming, Evals, Local ONNX Embeddings)
    PythonToolSpec("ty", "quality_ast", "astral-sh/ty", "Type checker Python ultra-rápido em Rust (Astral)"),
    PythonToolSpec("litestar", "serving_http", "litestar-org/litestar", "Framework ASGI tipado de altíssima performance"),
    PythonToolSpec("faststream", "async_queue", "ag2ai/faststream", "Streaming assíncrono tipado (Kafka/RabbitMQ/Redis)"),
    PythonToolSpec("sqlmodel", "data_orm", "fastapi/sqlmodel", "ORM SQLAlchemy + Pydantic v2"),
    PythonToolSpec("openai-agents", "ai_agents", "openai/openai-agents-python", "SDK oficial de multiagentes OpenAI"),
    PythonToolSpec("deepeval", "ai_evals", "confident-ai/deepeval", "Avaliação de LLMs e detecção de alucinações"),
    PythonToolSpec("pydantic-evals", "ai_evals", "pydantic/pydantic-ai", "Framework de evals determinísticas Pydantic"),
    PythonToolSpec("fastembed", "embeddings", "qdrant/fastembed", "Embeddings vetoriais locais rápidos via ONNX"),
    PythonToolSpec("tree-sitter", "quality_ast", "tree-sitter/py-tree-sitter", "Parser AST incremental multi-linguagem"),
    PythonToolSpec("py-spy", "profiling", "benfred/py-spy", "Profiler de amostragem zero-overhead em Rust"),
    PythonToolSpec("aiofiles", "async_core", "Tinche/aiofiles", "I/O assíncrono de arquivos em Python"),
    PythonToolSpec("rank-bm25", "rag_search", "dorianbrown/rank_bm25", "Busca lexical BM25 para RAG híbrido"),
    # Cybersecurity, Supply Chain, Cryptography & AppSec Wave 3
    PythonToolSpec("pip-audit", "security", "pypa/pip-audit", "Auditoria de CVEs em dependências Python (OSV/PyPI)"),
    PythonToolSpec("detect-secrets", "security", "Yelp/detect-secrets", "Detecção de entropia e segredos em código"),
    PythonToolSpec("cryptography", "security", "pyca/cryptography", "Primitivas criptográficas modernas (AEAD, X25519)"),
    PythonToolSpec("pynacl", "security", "pyca/pynacl", "Binding Python para libsodium (Ed25519/Box)"),
    PythonToolSpec("argon2-cffi", "security", "hynek/argon2-cffi", "Hashing de senhas vencedor do PHC (Argon2id)"),
    PythonToolSpec("pyjwt", "security", "jpadilla/pyjwt", "Assinatura e verificação segura de JWT"),
    PythonToolSpec("scapy", "security", "secdev/scapy", "Manipulação, sniffing e análise de pacotes de rede"),
    PythonToolSpec("dnspython", "security", "rthalley/dnspython", "Resolução DNS, DNSSEC e inspeção de zonas"),
    PythonToolSpec("defusedxml", "security", "tiran/defusedxml", "Proteção XML contra ataques XXE/Billion Laughs"),
    PythonToolSpec("nh3", "security", "messense/nh3", "Sanitizador HTML ultra-rápido em Rust anti-XSS"),
    # News Extraction, Journalistic Clipping & Ultra-Fast Scraping Wave 4
    PythonToolSpec("trafilatura", "news_extract", "adbar/trafilatura", "Extração SOTA de artigos jornalísticos e metadados"),
    PythonToolSpec("newspaper4k", "news_extract", "AndyTheFactory/newspaper4k", "Curadoria e extração de notícias com NLP"),
    PythonToolSpec("feedparser", "rss_feeds", "kurtmckee/feedparser", "Parser universal de feeds RSS/Atom em tempo real"),
    PythonToolSpec("selectolax", "html_parser", "rushter/selectolax", "Parser HTML em C (Modest/Lexbor) ultra-rápido"),
    PythonToolSpec("curl-cffi", "stealth_http", "lexiforest/curl_cffi", "HTTP com impersonação de TLS fingerprint anti-bloqueio"),
    PythonToolSpec("lxml", "html_parser", "lxml/lxml", "Parser XML/HTML em C (libxml2/libxslt)"),
    PythonToolSpec("beautifulsoup4", "html_parser", "wention/BeautifulSoup4", "Parsing HTML/XML resiliente"),
    PythonToolSpec("gnews", "news_feeds", "ranahaani/GNews", "Clipagem em tempo real via Google News"),
    PythonToolSpec("ddgs", "news_search", "deedy5/ddgs", "Busca web/notícias em tempo real sem API key"),
    PythonToolSpec("yake", "nlp_tagging", "LIAAD/yake", "Extração não supervisionada de palavras-chave"),
    PythonToolSpec("dateparser", "date_nlp", "scrapinghub/dateparser", "Normalização de datas multilíngues em notícias"),
    # PhD Anti-Hallucination & Formal Verification Wave 5
    PythonToolSpec("z3-solver", "formal_smt", "Z3Prover/z3", "Solver SMT formal da Microsoft Research para provas matemáticas"),
    PythonToolSpec("icontract", "design_by_contract", "Parquery/icontract", "Design-by-Contract (@require/@ensure/@invariant)"),
    PythonToolSpec("deal", "formal_contract", "life4/deal", "Verificação formal estática e de contratos em Python"),
    PythonToolSpec("outlines", "constrained_gen", "dottxt-ai/outlines", "Decodificação estruturada/restrita por CFG/JSON/Regex"),
    PythonToolSpec("beartype", "runtime_types", "beartype/beartype", "Type-checking O(1) em tempo de execução"),
    PythonToolSpec("jsonschema", "schema_grounding", "python-jsonschema/jsonschema", "Validação estrita JSON Schema Draft 2020-12"),
    # Compilers, Rust Tooling, Sandboxing & Deep Python Foundations Wave 6
    PythonToolSpec("maturin", "rust_compilation", "PyO3/maturin", "Build e publicação de extensões Python escritas em Rust"),
    PythonToolSpec("cython", "compilers", "cython/cython", "Compilador otimizado C/C++ para Python"),
    PythonToolSpec("numba", "jit_compilation", "numba/numba", "Compilador JIT baseado em LLVM para código numérico Python"),
    PythonToolSpec("asttokens", "ast_meta", "gristlabs/asttokens", "Anotação de árvores AST com spans exatos de tokens de código"),
    PythonToolSpec("parso", "ast_meta", "davidhalter/parso", "Parser tolerante a erros e construtor de ASTs de Python"),
    PythonToolSpec("jedi", "code_intelligence", "davidhalter/jedi", "Autocompletion, análise estática e navegação de símbolos"),
    PythonToolSpec("rope", "refactoring", "python-rope/rope", "Biblioteca de refatoração avançada de código Python"),
    PythonToolSpec("restrictedpython", "sandboxing", "zopefoundation/RestrictedPython", "Compilação e execução segura em sandbox restrita"),
    PythonToolSpec("uvloop", "async_core", "MagicStack/uvloop", "Drop-in replacement ultra-rápido do asyncio em C/libuv"),
    PythonToolSpec("websockets", "async_net", "python-websockets/websockets", "Implementação de WebSockets assíncronos (RFC 6455)"),
    PythonToolSpec("aiohttp", "async_net", "aio-libs/aiohttp", "Cliente e servidor HTTP assíncronos"),
    PythonToolSpec("networkx", "graph_topology", "networkx/networkx", "Grafos e topologias complexas para redes multiagente"),
    PythonToolSpec("faiss-cpu", "vector_search", "facebookresearch/faiss", "Busca densa de similaridade e clusterização vetorial"),
    PythonToolSpec("scikit-learn", "ml_science", "scikit-learn/scikit-learn", "Algoritmos clássicos de machine learning em Python"),
    PythonToolSpec("scipy", "scientific", "scipy/scipy", "Algoritmos matemáticos, científicos e de otimização em C/Fortran"),
    # Memory Profiling, Advanced Grammars, Search & Resilience Wave 7
    PythonToolSpec("memray", "profiling_memory", "bloomberg/memray", "Profiler nativo de alocação de memória C/Python da Bloomberg"),
    PythonToolSpec("pympler", "profiling_memory", "jean-philippe-m/pympler", "Monitoramento detalhado de tamanho de objetos e vazamento de RAM"),
    PythonToolSpec("msgpack", "serialization", "msgpack/msgpack-python", "Serialização binária ultra-compacta e rápida"),
    PythonToolSpec("cloudpickle", "serialization", "cloudpipe/cloudpickle", "Serialização estendida para funções dinâmicas e closures de agentes"),
    PythonToolSpec("lark", "formal_grammars", "lark-parser/lark", "Parser de gramáticas livres de contexto (Earley/LALR)"),
    PythonToolSpec("pyparsing", "formal_grammars", "pyparsing/pyparsing", "Motor clássico de gramáticas e combinadores de parsers em Python"),
    PythonToolSpec("json5", "resilient_json", "dpranke/py-json5", "Parser resiliente para JSON com comentários e trailing commas de LLMs"),
    PythonToolSpec("jsonref", "schema_resolution", "gazpacho/jsonref", "Resolução e desreferenciamento de esquemas JSON/OpenAPI"),
    PythonToolSpec("bm25s", "rag_search", "xhl-1999/bm25s", "Motor BM25 ultra-rápido baseado em NumPy/SciPy para RAG"),
    PythonToolSpec("stamina", "resilience", "hynek/stamina", "Biblioteca moderna de retries com backoff e jitter para Python 3.10+"),
    PythonToolSpec("aiorun", "async_core", "cjrh/aiorun", "Runner asyncio simplificado com tratamento rigoroso de sinais POSIX"),
    PythonToolSpec("jinja2", "prompt_templating", "pallets/jinja", "Engine de templates para metaprompting e multi-turn prompting"),
    PythonToolSpec("rich-click", "cli_ux", "ewels/rich-click", "Formatação rica e interativa para interfaces CLI"),
    PythonToolSpec("watchfiles", "filesystem_events", "samuelcolvin/watchfiles", "Monitoramento de eventos no sistema de arquivos em Rust (notify)"),
    # Scientific AI, Symbolic Math, Metrics & Autonomous Engineering Wave 8
    PythonToolSpec("sympy", "symbolic_math", "sympy/sympy", "Computação algébrica simbólica e dedução matemática formal"),
    PythonToolSpec("mpmath", "symbolic_math", "fredrik-johansson/mpmath", "Aritmética de precisão arbitrária em ponto flutuante"),
    PythonToolSpec("optuna", "hyperparameter_search", "optuna/optuna", "Framework autônomo de otimização de hiperparâmetros e prompts"),
    PythonToolSpec("statsmodels", "statistical_modeling", "statsmodels/statsmodels", "Modelagem estatística rigorosa e testes de hipóteses"),
    PythonToolSpec("astor", "ast_meta", "berkerpeksag/astor", "Descompilação, geração e manipulação de AST Python para código"),
    PythonToolSpec("radon", "code_metrics_cc", "rubik/radon", "Cálculo de complexidade ciclomática e métricas de manutenibilidade"),
    PythonToolSpec("psutil", "hardware_telemetry", "giampaolo/psutil", "Telemetria de processos, CPU, memória RAM e I/O de disco"),
    PythonToolSpec("sh", "subprocess_ergonomics", "amoffat/sh", "Execução ergonômica de comandos bash/binários em Python"),
    PythonToolSpec("tblib", "traceback_serialization", "ionelmc/python-tblib", "Serialização e reconstrução de tracebacks Python entre processos"),
    # Autodidact AI Scientist & Tensor Lab Wave 9
    PythonToolSpec("numpy", "numeric_computing", "numpy/numpy", "Array multidimensional e computação numérica fundamental em C"),
    PythonToolSpec("pandas", "data_analysis", "pandas-dev/pandas", "Estruturas de dados tabulares e análise exploratória de dados"),
    PythonToolSpec("pyarrow", "data_arrow", "apache/arrow", "Formato de memória colunar em Apache Arrow e I/O de dados de alto desempenho"),
    PythonToolSpec("torch", "deep_learning", "pytorch/pytorch", "Framework de tensores e deep learning acelerado por GPU CUDA"),
    PythonToolSpec("matplotlib", "scientific_viz", "matplotlib/matplotlib", "Visualização científica e geração de gráficos 2D/3D"),
    PythonToolSpec("seaborn", "statistical_viz", "mwaskom/seaborn", "Visualização estatística de dados baseada em matplotlib e pandas"),
    PythonToolSpec("einops", "tensor_operations", "arogozhnikov/einops", "Operações tensoriais expressivas, transposição e reshaping para deep learning"),
    PythonToolSpec("joblib", "parallel_execution", "joblib/joblib", "Computação paralela leve, pipelining e memoização em disco"),
    PythonToolSpec("tqdm", "cli_ux", "tqdm/tqdm", "Barras de progresso rápidas e configuráveis para loops e iterações assíncronas"),
    # Formal Verification, SMT Proving, Safe IO & Acceleration Wave 10
    PythonToolSpec("z3-solver", "theorem_proving", "Z3Prover/z3", "SMT solver e provador automático de teoremas da Microsoft Research"),
    PythonToolSpec("tabulate", "cli_ux", "astanin/python-tabulate", "Renderização limpa de tabelas em ASCII, Unicode e Markdown"),
    PythonToolSpec("bitarray", "data_structures", "ilanschnell/bitarray", "Estrutura de dados C ultra-eficiente para manipulação de bits e máscaras booleanas"),
    PythonToolSpec("more-itertools", "iterators_functional", "more-itertools/more-itertools", "Rotinas e combinadores funcionais avançados sobre itertools"),
    PythonToolSpec("safetensors", "model_weights_io", "huggingface/safetensors", "Serialização segura e mapeamento zero-copy de pesos neurais sem pickle"),
    PythonToolSpec("accelerate", "distributed_training", "huggingface/accelerate", "Treinamento distribuído, offload de GPU/CPU e alocação de dispositivos"),
    # Knowledge Graphs, CST Parsing, Tokenization & Transformers Wave 11
    PythonToolSpec("rdflib", "knowledge_graphs", "RDFLib/rdflib", "Grafos de conhecimento semântico e triplas RDF/SPARQL W3C"),
    PythonToolSpec("fsspec", "filesystem_abstraction", "fsspec/filesystem_spec", "Interface de sistema de arquivos unificada para nuvem, local e memória"),
    PythonToolSpec("tree-sitter", "ast_cst_parsing", "tree-sitter/py-tree-sitter", "Parser de sintaxe concreta (CST) ultra-rápido e incremental em C/Rust"),
    PythonToolSpec("tiktoken", "tokenization", "openai/tiktoken", "Tokenizador BPE de altíssima velocidade em Rust da OpenAI"),
    PythonToolSpec("transformers", "neural_models", "huggingface/transformers", "Arquiteturas neurais de transformadores SOTA e modelos de linguagem"),
    PythonToolSpec("nltk", "nlp_linguistics", "nltk/nltk", "Processamento de linguagem natural clássico e corpora linguísticos"),
)


class PythonGlobalEcosystem:
    """Inspeção ao vivo do stack Python + IA instalado no ambiente ativo."""

    @staticmethod
    def inspect_installed() -> list[dict[str, str | bool | None]]:
        installed = {
            dist.metadata["Name"].lower(): dist.version
            for dist in importlib.metadata.distributions()
        }
        report: list[dict[str, str | bool | None]] = []
        for spec in GLOBAL_PYTHON_AI_STACK:
            ver = installed.get(spec.package.lower()) or installed.get(
                spec.package.lower().replace("-", "_")
            )
            report.append(
                {
                    "package": spec.package,
                    "category": spec.category,
                    "version": ver,
                    "installed": ver is not None,
                    "repo": spec.repo,
                }
            )
        return report

