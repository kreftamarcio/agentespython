# TANQUE DE GUERRA PYTHON (PYTHON WAR TANK)

> Stack de engenharia de elite para desenvolvimento de IA, automação, DevSecOps e microsserviços resilientes. Baseado em Python 3.12+ e gerenciado com **uv**.

---

## 1. Mapa de Batalha (Bibliotecas por Especialidade)

| Divisão | Biblioteca | Motivo Tático / Vantagem Extrema |
| :--- | :--- | :--- |
| **Orquestração de Pacotes** | `uv` | Resolução e instalação de pacotes em Rust, até **100x mais rápido** que pip. |
| **Qualidade & Linters** | `ruff` | Linter e formatter em Rust; substitui Black, Flake8, Isort e Bandit em 1 comando. |
| **Modelos de IA / LLM** | `google-genai` | SDK oficial Gemini 2025/2026 com suporte nativo a multimodalidade, áudio e tools. |
| **Saída Estruturada de IA** | `instructor` | Garante validação estrita via Pydantic com auto-healing (retentativas se o JSON falhar). |
| **Proxy & Fallback LLM** | `litellm` | Roteamento dinâmico entre 100+ provedores com métricas unificadas e fallback. |
| **Scraping com Evasão** | `curl_cffi` | Impersonação TLS/JA3/JA4. Ignora proteções da Cloudflare/Akamai sem precisar de browser. |
| **Parsing HTML Ultra-Rápido** | `selectolax` | Parser C Modest. **20x a 30x mais rápido** que BeautifulSoup com consumo mínimo de RAM. |
| **Extração de Artigos/Texto** | `trafilatura` | Remove navegação, anúncios e lixo HTML, extraindo o conteúdo principal e Markdown limpo. |
| **Browser Headless** | `playwright` | Controle completo de sessões com execução de JavaScript para SPAs complexas. |
| **Engenharia de Dados** | `polars` | Motor de DataFrames multithreaded em Rust. 10x a 50x mais rápido que Pandas. |
| **Banco Analítico OLAP** | `duckdb` | SQL analítico in-process ultrarrápido; consulta Parquet, CSV e JSON sem carregar em RAM. |
| **Banco Relacional / ORM** | `asyncpg` + `sqlalchemy[asyncio]` | O driver PostgreSQL assíncrono mais rápido do mercado com o ecossistema maduro SQLAlchemy. |
| **Resiliência & Retry** | `tenacity` | Tratamento cirúrgico de erros com exponential backoff e jitter para APIs instáveis. |
| **Parsing & Tipagem** | `pydantic` v2 | Validação estrutural compilada em Rust com `pydantic-settings` para variáveis de ambiente. |
| **Logging & Visibilidade** | `loguru` + `rich` | Logs estruturados com rotação sem setup e visualização avançada de tabelas no terminal. |

---

## 2. Comandos de Inicialização e Sincronização

```bash
cd /home/doido/05_meu_hub_privado/ai-engineer-skills-hub

# Criar virtualenv isolado ultrarrápido
uv venv

# Instalar o arsenal completo de uma vez:
uv sync --extra all

# Ou instalar apenas divisões específicas:
uv sync --extra ai          # Apenas IA
uv sync --extra scraping    # Apenas Web Scraping & Stealth
uv sync --extra data        # Apenas Engenharia de Dados & SQL
```

---

## 3. Snippets Táticos de Combate

### 3.1. IA com Schema Estrito (Instructor + Pydantic)
```python
from google import genai
import instructor
from pydantic import BaseModel, Field

client = instructor.from_gemini(
    client=genai.Client(),
    mode=instructor.Mode.GEMINI_JSON,
)

class SecurityAudit(BaseModel):
    risk_level: str = Field(description="CRITICAL, HIGH, MEDIUM, LOW")
    vulnerabilities: list[str]
    immediate_action: str

audit = client.chat.completions.create(
    model="gemini-2.5-flash",
    response_model=SecurityAudit,
    messages=[{"role": "user", "content": "Analise a chave SSH privada exposta em pasta pública."}],
)
print(audit.model_dump_json(indent=2))
```

### 3.2. Web Scraping com Evasão de TLS (curl_cffi + Selectolax)
```python
from curl_cffi import requests
from selectolax.parser import HTMLParser

# Impersona Chrome 120 para evitar detecção Cloudflare
response = requests.get(
    "https://exemplo.com",
    impersonate="chrome120",
    timeout=10
)

tree = HTMLParser(response.text)
titles = [node.text(strip=True) for node in tree.css("h1, h2, h3")]
print(titles)
```

### 3.3. Análise Ultrarrápida de Dados (Polars + DuckDB)
```python
import polars as pl
import duckdb

# Leitura e agregação multithreaded
df = pl.DataFrame({
    "service": ["auth", "payments", "auth", "api", "api"],
    "latency_ms": [12.4, 45.1, 15.2, 8.5, 9.1]
})

# Consulta analítica SQL direta sobre o DataFrame em memória
result = duckdb.query("""
    SELECT service, AVG(latency_ms) as avg_latency, COUNT(*) as calls
    FROM df
    GROUP BY service
    ORDER BY avg_latency DESC
""").pl()

print(result)
```

