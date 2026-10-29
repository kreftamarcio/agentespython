from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from typing import TypeVar

from google import genai
from google.genai import types
from loguru import logger
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from tenacity import retry, stop_after_attempt, wait_exponential

from .tools import DuckDBAnalyticsTool, StealthScrapeTool


def sanitize_gemini_model(model_name: str | None) -> str:
    legacy_or_invalid = {
        "gemini-flash-latest",
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
        "gemini-pro-latest",
        "gemini-1.5-pro",
    }
    raw = (model_name or "").strip()
    if not raw or raw in legacy_or_invalid:
        return "models/gemini-3-flash-preview"
    if not raw.startswith("models/"):
        return f"models/{raw}"
    return raw


class TankConfig(BaseSettings):
    gemini_api_key: str = Field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    )
    default_model: str = Field(
        default_factory=lambda: sanitize_gemini_model(os.getenv("DEFAULT_GEMINI_MODEL"))
    )
    enable_caching: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_CONTEXT_CACHING", "true").lower() == "true"
    )

    model_config = SettingsConfigDict(extra="ignore")


T = TypeVar("T", bound=BaseModel)


class GeminiTankEngine:
    """Turbo 200% Accelerated Gemini Engine supporting both synchronous and ultra-low latency async/streaming."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.config = TankConfig()
        self.api_key = api_key or self.config.gemini_api_key
        self.model = model or self.config.default_model

        if not self.api_key:
            logger.warning("[GeminiTankEngine] No GEMINI_API_KEY detected in environment.")

        self.client = genai.Client(api_key=self.api_key)
        logger.info(f"[GeminiTankEngine] Initialized with model: {self.model}")

    @retry(
        stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True
    )
    def ask(self, prompt: str, system_instruction: str | None = None) -> str:
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction
            or "Você é um PhD em Engenharia de Software e IA. Responda em Português Brasileiro (PT-BR) com máxima densidade técnica.",
            temperature=0.2,
        )
        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=cfg,
        )
        return resp.text or ""

    async def ask_async(self, prompt: str, system_instruction: str | None = None) -> str:
        """Asynchronous non-blocking generation using Google GenAI 1.0 client.aio."""
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction
            or "Você é um PhD em Engenharia de Software e IA. Responda em Português Brasileiro (PT-BR) com máxima densidade técnica.",
            temperature=0.2,
        )
        resp = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=cfg,
        )
        return resp.text or ""

    @retry(
        stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True
    )
    def ask_structured(
        self, prompt: str, schema: type[T], system_instruction: str | None = None
    ) -> T:
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.1,
        )
        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=cfg,
        )
        return schema.model_validate_json(resp.text)

    async def ask_structured_async(
        self, prompt: str, schema: type[T], system_instruction: str | None = None
    ) -> T:
        """Asynchronous non-blocking structured output validation with Pydantic v2."""
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.1,
        )
        resp = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=cfg,
        )
        return schema.model_validate_json(resp.text)

    async def ask_stream(
        self, prompt: str, system_instruction: str | None = None
    ) -> AsyncGenerator[str, None]:
        """Streaming generator yielding tokens in real-time as they are produced."""
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
        )
        async for chunk in await self.client.aio.models.generate_content_stream(
            model=self.model, contents=prompt, config=cfg
        ):
            if chunk.text:
                yield chunk.text

    def analyze_with_tools(self, prompt: str) -> str:
        """Execute with built-in scraping and DuckDB tools."""

        def tool_sql(query: str) -> str:
            """Execute analytical SQL query using DuckDB."""
            return DuckDBAnalyticsTool.query(query)

        def tool_scrape(url: str) -> str:
            """Scrape clean markdown from URL bypassing bot protections."""
            return StealthScrapeTool.scrape(url)

        cfg = types.GenerateContentConfig(tools=[tool_sql, tool_scrape], temperature=0.1)
        resp = self.client.models.generate_content(model=self.model, contents=prompt, config=cfg)
        return resp.text or ""
