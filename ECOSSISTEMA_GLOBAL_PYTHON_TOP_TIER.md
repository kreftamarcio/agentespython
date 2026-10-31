# ==============================================================================
# ECOSSISTEMA GLOBAL PYTHON: PADRÕES DA INDÚSTRIA & FERRAMENTAL MODERNO (2026)
# ==============================================================================

[1] CORE TOOLING & RUNTIMES ULTRARRÁPIDOS
- uv (Astral)          : Gerenciador de pacotes e resolver em Rust (substituto de pip/poetry)
- ruff (Astral)        : Linter e code formatter ultrarrápido em Rust (substituto de flake8/black)
- pydantic             : Validação de tipos e parsing de dados estruturados
- orjson / ujson       : Serializadores JSON de altíssima performance em C/Rust
- tenacity             : Resiliência, decorators de retry e fallback para integrações

[2] APIS, SERVIDORES ASSÍNCRONOS & WEB
- fastapi              : Framework async de alta performance para APIs REST e OpenAPI
- httpx / aiohttp      : Clientes HTTP modernos com suporte full async/await e HTTP/2
- litestar             : Framework web assíncrono escalável e focado em tipagem estrita
- starlette / uvicorn  : Engine ASGI base e servidor de produção
- celery / dramatiq    : Fila distribuída de tarefas em background

[3] IA AGÊNTICA, ORQUESTRAÇÃO & LLM STACK
- langgraph / langchain: Grafos de agentes de IA stateful com loops e MCP
- llama-index          : Orquestração e pipeline de RAG avançado com vector stores
- transformers (HF)    : Biblioteca universal de modelos de NLP, visão e multimodais
- vllm                 : Engine de inferência e throughput extremo para modelos locais
- instructor           : Extração determinística de saídas tipadas de LLMs com Pydantic
- chromadb / qdrant-cl : Motores de armazenamento e busca vetorial

[4] SCRAPING AVANÇADO, CRAWLING & EXTRAÇÃO
- playwright (python)  : Automação e scraping de navegadores headless resistentes a blockers
- crawl4ai             : Crawler de código aberto especializado em preparar páginas para LLMs
- parsel / beautifulsoup4: Parsers eficientes de seletores CSS e XPath
- scrapy               : Framework robusto para crawling massivo e pipelines de dados
- selectolax           : Parser HTML em C (Modest engine) até 20x mais rápido que BS4

[5] BIG DATA, DATA SCIENCE & BANCOS VETORIAIS / ANALÍTICOS
- polars               : DataFrames multi-threaded e query engine em Rust (10x-100x vs pandas)
- duckdb               : Banco analítico OLAP colunar in-process embutido
- numpy / scipy        : Fundamentos matemáticos e vetoriais de baixo nível
- sqlalchemy (v2 async): ORM e toolkit SQL assíncrono padrão enterprise
