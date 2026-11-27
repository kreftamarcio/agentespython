#!/usr/bin/env python3
"""⚡ Universal Free AI Bridge MCP Server (Stdio JSON-RPC 2.0).

Ponte MCP soberana unificando provedores AI Free-Tier ($0.00):
Groq LPU, Mistral Codestral, OpenRouter Free, SambaNova, SiliconFlow,
Cloudflare Workers AI, Google Gemini, Zhipu Z.AI e Proxies Locais (:8123 / :8124).

Expõe 3 ferramentas nativas:
  1. free_ai_chat
  2. free_ai_providers_catalog
  3. free_ai_health_check
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

HUB_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(HUB_ROOT / ".env", override=False)
load_dotenv(Path.home() / ".env", override=False)

PROVIDERS: dict[str, dict[str, str]] = {
    "groq": {
        "name": "Groq Cloud LPU",
        "base_url": "https://api.groq.com/openai/v1",
        "default_model": "qwen/qwen3.8-27b",
        "env_var": "GROQ_API_KEY",
    },
    "mistral": {
        "name": "Mistral Codestral AI",
        "base_url": "https://codestral.mistral.ai/v1",
        "default_model": "codestral-latest",
        "env_var": "MISTRAL_API_KEY",
    },
    "openrouter": {
        "name": "OpenRouter Free Mesh",
        "base_url": "https://openrouter.ai/api/v1",
        "default_model": "nvidia/nemotron-3.5-lightning:free",
        "env_var": "OPENROUTER_API_KEY",
    },
    "sambanova": {
        "name": "SambaNova Cloud",
        "base_url": os.getenv("SAMBANOVA_BASE_URL", "https://api.sambanova.ai/v1"),
        "default_model": "Meta-Llama-3.1-405B-Instruct",
        "env_var": "SAMBANOVA_API_KEY",
    },
    "siliconflow": {
        "name": "SiliconFlow CN",
        "base_url": os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1"),
        "default_model": "deepseek-ai/DeepSeek-V3",
        "env_var": "SILICONFLOW_API_KEY",
    },
    "gemini": {
        "name": "Google AI Studio (OpenAI Compat)",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "default_model": "gemini-3-flash-preview",
        "env_var": "GEMINI_API_KEY",
    },
    "brain-proxy": {
        "name": "ClickUp Brain Sovereign Proxy (:8123)",
        "base_url": "http://127.0.0.1:8123/v1",
        "default_model": "clickup-brain-sonnet",
        "env_var": "LOCAL_LLM_API_KEY",
    },
    "chinese-vault": {
        "name": "Chinese Sovereign Vault (:8124)",
        "base_url": "http://127.0.0.1:8124/v1",
        "default_model": "qwen-2.5-coder-32b-instruct",
        "env_var": "LOCAL_LLM_API_KEY",
    },
    "huggingface-free": {
        "name": "Hugging Face Inference Router",
        "base_url": "https://router.huggingface.co/v1",
        "default_model": "Qwen/Qwen3.8-27B",
        "env_var": "HF_TOKEN",
    },
    "openrouter-hf-hub": {
        "name": "OpenRouter + HF Free Unified Gateway (:8126)",
        "base_url": "http://127.0.0.1:8126/v1",
        "default_model": "hub-free-auto",
        "env_var": "LOCAL_LLM_API_KEY",
    },
    "zai": {
        "name": "Zhipu / Z.ai GLM-4.5 Flash PaaS",
        "base_url": "https://api.z.ai/api/paas/v4",
        "default_model": "glm-4.5-flash",
        "env_var": "ZAI_API_KEY",
    },
    "zenmux": {
        "name": "ZenMux Free Whitelist",
        "base_url": "https://zenmux.ai/api/v1",
        "default_model": "z-ai/glm-4.6v-flash-free",
        "env_var": "ZENMUX_API_KEY",
    },
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "free_ai_chat",
        "description": (
            "Executa inferência gratuita ($0.00) roteando para Gateway :8126 (hub-free-auto), "
            "Groq, OpenRouter, Gemini, Z.ai, ZenMux, Brain Proxy (:8123) ou Vault (:8124)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "provider": {
                    "type": "string",
                    "description": "Nome do provedor (openrouter-hf-hub, groq, openrouter, gemini, zai, zenmux, brain-proxy, chinese-vault)",
                    "default": "openrouter-hf-hub",
                },
                "prompt": {
                    "type": "string",
                    "description": "Prompt do usuário ou tarefa de engenharia",
                },
                "model": {
                    "type": "string",
                    "description": "ID opcional do modelo alvo",
                },
                "system_prompt": {
                    "type": "string",
                    "description": "Instrução opcional de sistema",
                    "default": "Você é um engenheiro Ph.D. de IA SOTA. Seja direto e preciso.",
                },
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "free_ai_providers_catalog",
        "description": "Lista o catálogo dos provedores Free Tier ($0.00), modelos padrão e status das credenciais (sem expor segredos).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "free_ai_health_check",
        "description": "Executa ping HTTP em provedores configurados e reporta latência em milissegundos.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _resolve_api_key(env_var: str) -> str:
    val = os.getenv(env_var, "").strip()
    if val:
        return val
    if env_var == "GEMINI_API_KEY":
        return os.getenv("GOOGLE_API_KEY", "").strip()
    if env_var == "LOCAL_LLM_API_KEY":
        return "sovereign-local-key"
    return ""


def handle_free_ai_chat(
    provider: str,
    prompt: str,
    model: str | None = None,
    system_prompt: str = "Você é um engenheiro Ph.D. de IA SOTA.",
) -> str:
    cfg = PROVIDERS.get(provider.lower())
    if not cfg:
        return json.dumps({"error": f"Provedor desconhecido: {provider}", "disponiveis": list(PROVIDERS.keys())})

    api_key = _resolve_api_key(cfg["env_var"])
    if not api_key and not cfg["base_url"].startswith(("http://127.0.0.1", "http://localhost")):
        return json.dumps({"error": f"Variável {cfg['env_var']} não configurada para {provider}."})

    target_model = model or cfg["default_model"]
    url = f"{cfg['base_url'].rstrip('/')}/chat/completions"
    payload = {
        "model": target_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    t0 = time.perf_counter()
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            msg = data.get("choices", [{}])[0].get("message", {})
            content = str(
                msg.get("content") or msg.get("reasoning") or msg.get("reasoning_content") or ""
            ).strip()
            return json.dumps(
                {
                    "provider": provider,
                    "model": target_model,
                    "latency_ms": latency_ms,
                    "content": content,
                },
                ensure_ascii=False,
            )
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")[:300]
        return json.dumps({"provider": provider, "http_status": e.code, "error": err_body}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"provider": provider, "error": str(e)}, ensure_ascii=False)


def handle_providers_catalog() -> str:
    catalog: list[dict[str, Any]] = []
    for key, cfg in PROVIDERS.items():
        has_key = bool(_resolve_api_key(cfg["env_var"]))
        catalog.append(
            {
                "id": key,
                "name": cfg["name"],
                "base_url": cfg["base_url"],
                "default_model": cfg["default_model"],
                "credential_env": cfg["env_var"],
                "configured": has_key,
                "cost": "$0.00",
            }
        )
    return json.dumps({"total": len(catalog), "providers": catalog}, indent=2, ensure_ascii=False)


def handle_health_check() -> str:
    results: list[dict[str, Any]] = []
    for key, cfg in PROVIDERS.items():
        api_key = _resolve_api_key(cfg["env_var"])
        if not api_key:
            results.append({"provider": key, "status": "UNCONFIGURED", "latency_ms": 0.0})
            continue
        probe_url = f"{cfg['base_url'].rstrip('/')}/models"
        req = urllib.request.Request(
            probe_url,
            headers={"Authorization": f"Bearer {api_key}"},
            method="GET",
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                results.append({"provider": key, "status": f"HTTP {resp.status}", "latency_ms": dt_ms})
        except urllib.error.HTTPError as e:
            dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            results.append({"provider": key, "status": f"HTTP {e.code}", "latency_ms": dt_ms})
        except Exception as e:
            dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            results.append({"provider": key, "status": f"ERR: {str(e)[:40]}", "latency_ms": dt_ms})
    return json.dumps({"health": results}, indent=2, ensure_ascii=False)


def _send_response(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload) + "\n")
    sys.stdout.flush()


def main() -> None:
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        try:
            req = json.loads(line)
        except Exception:
            continue

        req_id = req.get("id")
        method = req.get("method")

        if method == "initialize":
            _send_response(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": "free-ai-bridge", "version": "1.0.0"},
                    },
                }
            )
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            _send_response({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            params = req.get("params", {})
            name = params.get("name")
            args = params.get("arguments", {})
            if name == "free_ai_chat":
                out = handle_free_ai_chat(
                    provider=args.get("provider", "groq"),
                    prompt=args.get("prompt", ""),
                    model=args.get("model"),
                    system_prompt=args.get("system_prompt", "Você é um engenheiro Ph.D. de IA SOTA."),
                )
                _send_response({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": out}]}})
            elif name == "free_ai_providers_catalog":
                out = handle_providers_catalog()
                _send_response({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": out}]}})
            elif name == "free_ai_health_check":
                out = handle_health_check()
                _send_response({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": out}]}})
            else:
                _send_response(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": f"Tool '{name}' not found"},
                    }
                )
        elif req_id is not None:
            _send_response(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method '{method}' not implemented"},
                }
            )


if __name__ == "__main__":
    main()
