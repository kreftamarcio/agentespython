#!/usr/bin/env python3
"""Sovereign Global & Chinese Open-Source AI Hub with Anti-Phishing & Anti-Hallucination Gates."""

from __future__ import annotations

import ast
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
from dotenv import load_dotenv

HUB_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(HUB_ROOT / ".env")

TRUSTED_API_HOSTS = frozenset({
    "api-inference.modelscope.ai",
    "openrouter.ai",
    "zenmux.ai",
    "api.groq.com",
    "api.cloudflare.com",
    "api-inference.huggingface.co",
    "router.huggingface.co",
    "open.bigmodel.cn",
    "api.deepseek.com",
    "dashscope.aliyuncs.com",
    "127.0.0.1",
    "localhost",
})


def verify_safe_endpoint(url: str) -> tuple[bool, str]:
    """Anti-Phishing guard: enforces HTTPS (except loopback) and strict official domain allowlist."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host in ("127.0.0.1", "localhost"):
        return True, "OK (loopback)"
    if parsed.scheme != "https":
        return False, f"BLOCKED_INSECURE_SCHEME: {parsed.scheme}"
    if host not in TRUSTED_API_HOSTS:
        return False, f"BLOCKED_UNTRUSTED_HOST_PHISHING_RISK: {host}"
    return True, f"VERIFIED_OFFICIAL_HOST: {host}"


def validate_python_ast(code: str) -> tuple[bool, str]:
    """Anti-Hallucination gate: verifies Python code parses cleanly with ast.parse."""
    cleaned = code.strip()
    if "```python" in cleaned:
        cleaned = cleaned.split("```python", 1)[1].split("```", 1)[0].strip()
    elif "```" in cleaned:
        cleaned = cleaned.split("```", 1)[1].split("```", 1)[0].strip()
    try:
        ast.parse(cleaned)
        return True, "AST_VALID"
    except SyntaxError as exc:
        return False, f"AST_SYNTAX_ERROR: line {exc.lineno}: {exc.msg}"


def get_modelscope_tokens() -> list[str]:
    raw = os.getenv("MODELSCOPE_TOKENS", "")
    tokens = [t.strip() for t in raw.split(",") if t.strip()]
    primary = os.getenv("MODELSCOPE_API_TOKEN", "").strip()
    if primary and primary not in tokens:
        tokens.insert(0, primary)
    return tokens


def get_openrouter_keys() -> list[str]:
    raw = os.getenv("OPENROUTER_API_KEYS", "")
    keys = [k.strip() for k in raw.split(",") if k.strip()]
    primary = os.getenv("OPENROUTER_API_KEY", "").strip()
    if primary and primary not in keys:
        keys.insert(0, primary)
    return keys


async def call_openai_compatible(
    url: str,
    api_key: str,
    model: str,
    prompt: str,
    timeout: float = 25.0,  # noqa: ASYNC109
) -> dict[str, Any]:
    """Executes an anti-phishing-verified, low-temperature completion call."""
    safe, reason = verify_safe_endpoint(url)
    if not safe:
        return {"ok": False, "model": model, "error": reason}

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a precise software engineer. Never invent APIs or facts. Be concise.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 128,
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code != 200:
                return {"ok": False, "model": model, "status": resp.status_code, "error": resp.text[:200]}
            data = resp.json()
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            return {"ok": True, "model": model, "status": 200, "response": text}
    except Exception as exc:
        return {"ok": False, "model": model, "error": str(exc)}

