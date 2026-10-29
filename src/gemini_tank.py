"""
ANTIGRAVITY GEMINI TANK CORE
============================
Orquestrador central de elite para Google Gemini Pro / Flash no Antigravity,
integrando o ecossistema Python War Tank (curl_cffi, selectolax, trafilatura, polars, duckdb).
"""

from __future__ import annotations

import os
from typing import Any, TypeVar

from dotenv import load_dotenv
from loguru import logger
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from tenacity import retry, stop_after_attempt, wait_exponential

# Carregar variáveis de ambiente locais
load_dotenv()

# ==============================================================================
# 1. Configurações & Validação Estrita (Settings)
# ==============================================================================
class TankSettings(BaseSettings):
    gemini_api_key: str = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "")
    default_model: str = Field(default_factory=lambda: os.getenv("DEFAULT_GEMINI_MODEL") or "gemini-2.5-flash")
    enable_caching: bool = Field(default_factory=lambda: os.getenv("ENABLE_CONTEXT_CACHING", "true").lower() == "true")
    log_level: str = "INFO"

    class Config:
        extra = "ignore"

settings = TankSettings()

# ==============================================================================
# 2. Ferramentas Táticas do Tanque (War Tools)
# ==============================================================================
def stealth_scrape(url: str) -> str:
    """Extrai conteúdo limpo (Markdown/Texto) de URLs com evasão de bloqueios anti-bot (Cloudflare/Akamai)."""
    try:
        import trafilatura
        from curl_cffi import requests

        logger.info(f"🛡️ [Stealth Scrape] Coletando URL com fingerprint TLS Chrome: {url}")
        res = requests.get(url, impersonate="chrome120", timeout=15)
        if res.status_code != 200:
            return f"Erro HTTP {res.status_code} ao acessar {url}"

        extracted = trafilatura.extract(
            res.text,
            include_links=True,
            include_formatting=True,
            output_format="markdown",
            favor_precision=True
        )
        return extracted or res.text[:2000]
    except Exception as e:
        logger.error(f"Falha no stealth_scrape: {e}")
        return f"Erro na extração: {str(e)}"


def sql_analyze(query: str) -> str:
    """Executa consultas analíticas SQL ultra-rápidas em memória usando DuckDB."""
    try:
        import duckdb
        logger.info(f"⚡ [DuckDB SQL] Executando query: {query}")
        rel = duckdb.query(query)
        if rel is None:
            return "Empty SQL result"
        result = rel.df()
        return result.to_markdown(index=False)
    except Exception as e:
        logger.error(f"Falha no DuckDB: {e}")
        return f"Erro SQL: {str(e)}"


def selectolax_extract(html: str, selector: str) -> list[str]:
    """Parsing C Modest ultra-veloz para extração de nós via seletores CSS."""
    try:
        from selectolax.lexbor import LexborHTMLParser
        tree = LexborHTMLParser(html)
        nodes = tree.css(selector)
        return [n.text(strip=True) for n in nodes]
    except Exception as e:
        logger.error(f"Falha no selectolax: {e}")
        return [f"Erro CSS: {str(e)}"]

# ==============================================================================
# 3. Motor Gemini Antigravity (GeminiTankEngine)
# ==============================================================================
T = TypeVar("T", bound=BaseModel)

class GeminiTankEngine:
    """Orquestrador do Gemini Pro / Flash com suporte a tools e saídas tipadas."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or settings.gemini_api_key
        self.model = model or settings.default_model
        
        if not self.api_key:
            logger.warning("⚠️ GEMINI_API_KEY / GOOGLE_API_KEY não localizada no .env.")

        from google import genai
        self.client = genai.Client(api_key=self.api_key)
        logger.success(f"🚀 GeminiTankEngine inicializado com modelo: {self.model}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def ask(self, prompt: str, system_instruction: str | None = None) -> str:
        """Gera resposta rápida com streaming e resiliência via Tenacity."""
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=system_instruction or "Você é um assistente sênior de engenharia de software e IA. Responda em Português Brasileiro (PT-BR) com alta densidade técnica.",
            temperature=0.2,
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        return response.text or ""

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def ask_structured(
        self,
        prompt: str,
        schema: type[T],
        system_instruction: str | None = None
    ) -> T:
        """Retorna saídas estruturadas garantidas via Pydantic Schema."""
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.1,
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        if not response.text:
            raise ValueError("Empty response received from Gemini model")
        return schema.model_validate_json(response.text)

    def run_with_tools(self, prompt: str) -> str:
        """Executa o Gemini com o arsenal de ferramentas Python habilitadas nativamente."""
        from google.genai import types

        tools: list[Any] = [stealth_scrape, sql_analyze]
        config = types.GenerateContentConfig(
            tools=tools,
            temperature=0.1,
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        return response.text or ""

