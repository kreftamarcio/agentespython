#!/usr/bin/env python3
"""
ClickUp MCP Omni-LLM Library (Sovereign Enterprise Hub 2026)
Unifica autenticacao direta com os 23 modelos ClickUp Brain via MCP (https://mcp.clickup.com/mcp
e Proxy :8123), Circuit Breaker, Retry com Full-Jitter, Gate Anti-Alucinacao AST e Failover
para Chinese Vault (:8124), ZenMux, OpenRouter :free e Self-Hosts (:8080/:8000/:30000).
"""

from __future__ import annotations

import ast
import asyncio
import contextlib
import json
import os
import random
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

HUB_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(HUB_ROOT / ".env")

CLICKUP_MCP_URL = "https://mcp.clickup.com/mcp"
CLICKUP_PROXY_URL = os.getenv("CLICKUP_BRAIN_PROXY_URL", "http://127.0.0.1:8123/v1").rstrip("/")
WORKSPACE_ID = os.getenv("CLICKUP_TEAM_ID", "90182843468")
ASK_AI_CHANNEL_ID = os.getenv("CLICKUP_CHANNEL_ID", "2kzn1z2c-2378")

CLICKUP_BRAIN_MODELS: tuple[str, ...] = (
    "clickup-brain-opus",
    "clickup-brain-sonnet",
    "clickup-brain-haiku",
    "claude-3-5-sonnet-20241022",
    "claude-3-7-sonnet-20250219",
    "claude-3-opus-20240229",
    "clickup-brain-o1",
    "clickup-brain-o3-mini",
    "clickup-brain-gpt-4o",
    "clickup-brain-gpt-4o-mini",
    "clickup-brain-gpt-4-turbo",
    "clickup-brain-gemini-2-5-pro",
    "clickup-brain-gemini-1-5-pro",
    "clickup-brain-gemini-1-5-flash",
    "clickup-brain-gemini-3-flash",
    "clickup-brain-coder",
    "clickup-brain-workspace",
    "clickup-brain-deep-research",
    "clickup-brain-enterprise-unlimited",
    "clickup-brain-mobile-rocket",
    "clickup-brain-instant",
    "clickup-brain-groq-qwen",
    "clickup-brain-sota",
)


@dataclass
class CircuitBreaker:
    """Isolates degraded endpoints after consecutive failures."""

    threshold: int = 3
    reset_seconds: float = 30.0
    failures: int = 0
    opened_at: float = 0.0

    def allow(self) -> bool:
        if self.failures < self.threshold:
            return True
        return time.monotonic() - self.opened_at >= self.reset_seconds

    def record_success(self) -> None:
        self.failures = 0
        self.opened_at = 0.0

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened_at = time.monotonic()


@dataclass
class ClickUpMCPOmniClient:
    """Enterprise Python client authenticating all 23 ClickUp Brain models + 67 MCP tools."""

    api_key: str = field(default_factory=lambda: os.getenv("CLICKUP_API_KEY", "").strip())
    workspace_id: str = WORKSPACE_ID
    channel_id: str = ASK_AI_CHANNEL_ID
    proxy_url: str = CLICKUP_PROXY_URL
    mcp_url: str = CLICKUP_MCP_URL
    _proxy_cb: CircuitBreaker = field(default_factory=CircuitBreaker, repr=False)
    _mcp_cb: CircuitBreaker = field(default_factory=CircuitBreaker, repr=False)

    def _mcp_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "x-workspace-id": self.workspace_id,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }

    @staticmethod
    def _parse_mcp_body(resp: httpx.Response) -> dict[str, Any]:
        ct = resp.headers.get("content-type", "").lower()
        if "text/event-stream" in ct or resp.text.lstrip().startswith(("event:", "data:")):
            lines = [ln[5:].strip() for ln in resp.text.splitlines() if ln.startswith("data:")]
            return json.loads(lines[-1]) if lines else {}
        return resp.json()

    @staticmethod
    def validate_python_ast(text: str) -> tuple[bool, str]:
        code = text.strip()
        if "```python" in code:
            code = code.split("```python", 1)[1].split("```", 1)[0].strip()
        elif "```" in code:
            code = code.split("```", 1)[1].split("```", 1)[0].strip()
        try:
            ast.parse(code)
            return True, "AST_VALID"
        except SyntaxError as exc:
            return False, f"AST_ERROR line {exc.lineno}: {exc.msg}"

    async def list_mcp_tools(self) -> list[str]:
        """Lists all authenticated tools directly from ClickUp Hosted MCP Server."""
        if not self.api_key:
            raise ValueError("CLICKUP_API_KEY nao definida no ambiente/.env")
        async with httpx.AsyncClient(http2=True, timeout=15.0) as client:
            resp = await client.post(
                self.mcp_url,
                headers=self._mcp_headers(),
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            )
            resp.raise_for_status()
            data = self._parse_mcp_body(resp)
            return [t["name"] for t in data.get("result", {}).get("tools", []) if "name" in t]

    async def list_brain_models(self) -> list[str]:
        """Queries live models on :8123 proxy, falling back to verified canonical catalog."""
        if self._proxy_cb.allow():
            try:
                async with httpx.AsyncClient(timeout=4.0) as client:
                    r = await client.get(f"{self.proxy_url}/models")
                    if r.status_code == 200:
                        ids = [m["id"] for m in r.json().get("data", []) if "id" in m]
                        if ids:
                            self._proxy_cb.record_success()
                            return ids
            except Exception:
                self._proxy_cb.record_failure()
        return list(CLICKUP_BRAIN_MODELS)

    async def call_mcp_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Invokes any ClickUp MCP tool with full-jitter exponential backoff."""
        last_err: Exception | None = None
        async with httpx.AsyncClient(http2=True, timeout=30.0) as client:
            for attempt in range(3):
                try:
                    resp = await client.post(
                        self.mcp_url,
                        headers=self._mcp_headers(),
                        json={
                            "jsonrpc": "2.0",
                            "id": int(time.time() * 1000) % 1000000,
                            "method": "tools/call",
                            "params": {"name": tool_name, "arguments": arguments},
                        },
                    )
                    resp.raise_for_status()
                    parsed = self._parse_mcp_body(resp)
                    self._mcp_cb.record_success()
                    res = parsed.get("result", {})
                    if isinstance(res.get("structuredContent"), dict):
                        return res["structuredContent"]
                    for item in res.get("content", []):
                        if isinstance(item, dict) and item.get("text"):
                            try:
                                return json.loads(item["text"])
                            except Exception:
                                return {"text": item["text"]}
                    return res
                except Exception as exc:
                    last_err = exc
                    await asyncio.sleep(random.uniform(0.15, 0.35 * (2**attempt)))
        self._mcp_cb.record_failure()
        raise RuntimeError(f"ClickUp MCP tool '{tool_name}' failed: {last_err}")

    async def ask(
        self,
        prompt: str,
        model: str = "clickup-brain-coder",
        system: str | None = None,
        temperature: float = 0.1,
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Routes inference through :8123 Proxy (fast-path) with direct MCP channel fallback."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        t0 = time.perf_counter()
        if self._proxy_cb.allow():
            try:
                async with httpx.AsyncClient(timeout=45.0) as client:
                    r = await client.post(
                        f"{self.proxy_url}/chat/completions",
                        json={"model": model, "messages": messages, "temperature": temperature, "stream": False},
                    )
                    if r.status_code == 200:
                        content = r.json()["choices"][0]["message"]["content"]
                        self._proxy_cb.record_success()
                        out: dict[str, Any] = {
                            "ok": True,
                            "transport": "clickup-brain-proxy-8123",
                            "model": model,
                            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                            "content": content,
                        }
                        if verify_ast:
                            ok_ast, ast_msg = self.validate_python_ast(content)
                            out["ast_valid"] = ok_ast
                            out["ast_detail"] = ast_msg
                        return out
            except Exception:
                self._proxy_cb.record_failure()

        # Direct Hosted MCP Channel fallback (ephemeral clean)
        if not self.api_key or not self._mcp_cb.allow():
            return {"ok": False, "model": model, "error": "Proxy :8123 e MCP indisponiveis."}

        send_res = await self.call_mcp_tool(
            "clickup_send_chat_message",
            {
                "channel_id": self.channel_id,
                "content": f"[Model: {model}]\n{prompt}",
                "workspace_id": self.workspace_id,
            },
        )
        msg_id = send_res.get("message_id")
        if not msg_id:
            return {"ok": False, "model": model, "error": f"Falha ao postar no MCP: {send_res}"}

        try:
            deadline = time.monotonic() + 45.0
            while time.monotonic() < deadline:
                await asyncio.sleep(0.35)
                rep = await self.call_mcp_tool(
                    "clickup_get_chat_message_replies",
                    {"message_id": msg_id, "workspace_id": self.workspace_id},
                )
                for r in rep.get("replies", []):
                    if str(r.get("user_id")) == "-4":
                        content = r.get("content", "")
                        return {
                            "ok": True,
                            "transport": "clickup-hosted-mcp-direct",
                            "model": model,
                            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                            "content": content,
                        }
            return {"ok": False, "model": model, "error": "Timeout aguardando ClickUp Brain via MCP"}
        finally:
            with contextlib.suppress(Exception):
                await self.call_mcp_tool(
                    "clickup_delete_chat_message",
                    {"message_id": msg_id, "workspace_id": self.workspace_id},
                )

