from __future__ import annotations

import json
import os
from collections.abc import AsyncGenerator
from typing import TypeVar

import httpx
from google import genai
from google.genai import types
from google.genai.errors import APIError, ClientError
from loguru import logger
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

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
    """Turbo 200% Accelerated Gemini Engine supporting failover and Pydantic structured output."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.config = TankConfig()
        self.api_key = api_key or self.config.gemini_api_key
        self.model = model or self.config.default_model

        if not self.api_key:
            logger.warning("[GeminiTankEngine] No GEMINI_API_KEY detected in environment.")

        self.client = genai.Client(api_key=self.api_key)
        logger.info(f"[GeminiTankEngine] Initialized with model: {self.model}")

    def _get_groq_keys(self) -> list[str]:
        keys = [os.getenv("GROQ_API_KEY"), os.getenv("GROQ_API_KEY_2"), os.getenv("GROQ_API_KEY_3")]
        return [k for k in keys if k]

    def _fallback_groq_sync(self, prompt: str, system_instruction: str | None = None) -> str:
        keys = self._get_groq_keys()
        if not keys:
            raise RuntimeError("No Groq API keys available for failover.")
        msgs = []
        if system_instruction:
            msgs.append({"role": "system", "content": system_instruction})
        msgs.append({"role": "user", "content": prompt})
        
        with httpx.Client(timeout=15.0) as client:
            for key in keys:
                try:
                    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                    resp = client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json={"model": "qwen/qwen3.8-27b", "messages": msgs, "temperature": 0.2},
                    )
                    if resp.status_code == 200:
                        return resp.json()["choices"][0]["message"]["content"]
                except Exception:
                    continue
        raise RuntimeError("All Groq keys failed during sync fallback.")

    async def _fallback_groq_async(self, prompt: str, system_instruction: str | None = None) -> str:
        keys = self._get_groq_keys()
        if not keys:
            raise RuntimeError("No Groq API keys available for failover.")
        msgs = []
        if system_instruction:
            msgs.append({"role": "system", "content": system_instruction})
        msgs.append({"role": "user", "content": prompt})
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            for key in keys:
                try:
                    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                    resp = await client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json={"model": "qwen/qwen3.8-27b", "messages": msgs, "temperature": 0.2},
                    )
                    if resp.status_code == 200:
                        return resp.json()["choices"][0]["message"]["content"]
                except Exception:
                    continue
        raise RuntimeError("All Groq keys failed during async fallback.")

    async def _fallback_groq_structured_async(
        self, prompt: str, schema: type[T], system_instruction: str | None = None
    ) -> T:
        keys = self._get_groq_keys()
        if not keys:
            raise RuntimeError("No Groq API keys available for failover.")
        schema_json = json.dumps(schema.model_json_schema())
        sys_msg = (
            (system_instruction or "You are an expert AI.")
            + "\nOutput STRICTLY valid JSON conforming to this schema:\n"
            + schema_json
        )
        msgs = [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": prompt},
        ]
        async with httpx.AsyncClient(timeout=15.0) as client:
            for key in keys:
                try:
                    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                    resp = await client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json={
                            "model": "qwen/qwen3.8-27b",
                            "messages": msgs,
                            "response_format": {"type": "json_object"},
                            "temperature": 0.1,
                        },
                    )
                    if resp.status_code == 200:
                        content = resp.json()["choices"][0]["message"]["content"]
                        return schema.model_validate_json(content)
                except Exception:
                    continue
        raise RuntimeError("All Groq keys failed during structured async fallback.")

    def ask(self, prompt: str, system_instruction: str | None = None) -> str:
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction
            or "Você é um PhD em Engenharia de Software e IA. Responda em Português Brasileiro (PT-BR) com máxima densidade técnica.",
            temperature=0.2,
        )
        try:
            resp = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=cfg,
            )
            return resp.text or ""
        except (ClientError, APIError, Exception) as exc:
            logger.warning(f"[GeminiTankEngine] Gemini ask failed ({exc}). Failing over to Groq LPU...")
            return self._fallback_groq_sync(prompt, system_instruction)

    async def ask_async(self, prompt: str, system_instruction: str | None = None) -> str:
        """Asynchronous non-blocking generation using Google GenAI 1.0 client.aio with failover."""
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction
            or "Você é um PhD em Engenharia de Software e IA. Responda em Português Brasileiro (PT-BR) com máxima densidade técnica.",
            temperature=0.2,
        )
        try:
            resp = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=cfg,
            )
            return resp.text or ""
        except (ClientError, APIError, Exception) as exc:
            logger.warning(f"[GeminiTankEngine] Gemini ask_async failed ({exc}). Failing over to Groq LPU...")
            return await self._fallback_groq_async(prompt, system_instruction)

    def ask_structured(
        self, prompt: str, schema: type[T], system_instruction: str | None = None
    ) -> T:
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.1,
        )
        try:
            resp = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=cfg,
            )
            if not resp.text:
                raise ValueError("Empty response received from Gemini model")
            return schema.model_validate_json(resp.text)
        except (ClientError, APIError, Exception) as exc:
            logger.warning(f"[GeminiTankEngine] Gemini ask_structured failed ({exc}). Failing over to Groq LPU...")
            keys = self._get_groq_keys()
            if not keys:
                raise
            schema_json = json.dumps(schema.model_json_schema())
            sys_msg = (
                (system_instruction or "You are an expert AI.")
                + "\nOutput STRICTLY valid JSON conforming to this schema:\n"
                + schema_json
            )
            with httpx.Client(timeout=15.0) as client:
                for key in keys:
                    try:
                        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                        res = client.post(
                            "https://api.groq.com/openai/v1/chat/completions",
                            headers=headers,
                            json={
                                "model": "qwen/qwen3.8-27b",
                                "messages": [
                                    {"role": "system", "content": sys_msg},
                                    {"role": "user", "content": prompt},
                                ],
                                "response_format": {"type": "json_object"},
                                "temperature": 0.1,
                            },
                        )
                        if res.status_code == 200:
                            return schema.model_validate_json(res.json()["choices"][0]["message"]["content"])
                    except Exception:
                        continue
            raise RuntimeError("All Groq keys failed during structured sync fallback.") from exc

    async def ask_structured_async(
        self, prompt: str, schema: type[T], system_instruction: str | None = None
    ) -> T:
        """Asynchronous non-blocking structured output validation with automatic failover."""
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.1,
        )
        try:
            resp = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=cfg,
            )
            if not resp.text:
                raise ValueError("Empty response received from Gemini model")
            return schema.model_validate_json(resp.text)
        except (ClientError, APIError, Exception) as exc:
            logger.warning(
                f"[GeminiTankEngine] Gemini structured call failed ({exc}). Failing over to Groq LPU..."
            )
            return await self._fallback_groq_structured_async(prompt, schema, system_instruction)

    async def ask_stream(
        self, prompt: str, system_instruction: str | None = None
    ) -> AsyncGenerator[str, None]:
        """Streaming generator yielding tokens in real-time as they are produced."""
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
        )
        try:
            async for chunk in await self.client.aio.models.generate_content_stream(
                model=self.model, contents=prompt, config=cfg
            ):
                if chunk.text:
                    yield chunk.text
        except Exception as exc:
            logger.warning(f"[GeminiTankEngine] Stream failed ({exc}), falling back to Groq...")
            res = await self._fallback_groq_async(prompt, system_instruction)
            yield res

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
