#!/usr/bin/env python3
"""
⚡ Model Context Protocol (MCP) Server for ClickUp Brain AI
Provides direct MCP tools:
- brain_ask_claude_opus
- brain_ask_gpt
- brain_search
Communicates via standard JSON-RPC 2.0 over stdio.
"""

import contextlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests

HUB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ID = "90182843468"
ASK_AI_CHANNEL_ID = "2kzn1z2c-2378"
CLICKUP_MCP_URL = "https://mcp.clickup.com/mcp"
LOCAL_PROXY_URL = os.getenv("CLICKUP_BRAIN_PROXY_URL", "http://127.0.0.1:8123/v1/chat/completions")
CLICKUP_BRAIN_BOT_ID = "-4"
EPHEMERAL_ENABLED = os.getenv("CLICKUP_BRAIN_EPHEMERAL", "1").strip().lower() not in ("0", "false", "no")


def _resolve_clickup_api_key() -> str:
    key = os.getenv("CLICKUP_API_KEY", "").strip()
    if key:
        return key
    env_file = HUB_ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("CLICKUP_API_KEY="):
                val = line.split("=", 1)[1].strip().strip("\"'")
                if val:
                    return val
    mcp_cfg = Path.home() / ".gemini/antigravity/mcp_config.json"
    if mcp_cfg.is_file():
        try:
            data = json.loads(mcp_cfg.read_text(encoding="utf-8"))
            auth = data.get("mcpServers", {}).get("clickup", {}).get("headers", {}).get("Authorization", "")
            if auth.startswith("Bearer "):
                return auth[7:].strip()
        except Exception:
            pass
    return ""


CLICKUP_API_KEY = _resolve_clickup_api_key()
_HTTP_SESSION: requests.Session | None = None


def _get_session() -> requests.Session:
    global _HTTP_SESSION
    if _HTTP_SESSION is None:
        sess = requests.Session()
        adapter = requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=8)
        sess.mount("https://", adapter)
        sess.mount("http://", adapter)
        sess.headers.update(
            {
                "Authorization": f"Bearer {CLICKUP_API_KEY}",
                "x-workspace-id": WORKSPACE_ID,
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
            }
        )
        _HTTP_SESSION = sess
    return _HTTP_SESSION


def _parse_mcp_response(resp: requests.Response) -> dict[str, Any]:
    raw = resp.text.strip()
    if "text/event-stream" in resp.headers.get("content-type", "") or raw.startswith("event:") or raw.startswith("data:"):
        for line in reversed(raw.splitlines()):
            if line.startswith("data:"):
                payload = json.loads(line[5:].strip())
                break
        else:
            payload = {}
    else:
        payload = resp.json()
    res = payload.get("result", {})
    if res.get("structuredContent") is not None:
        return res["structuredContent"]
    content_list = res.get("content", [])
    if content_list and isinstance(content_list[0], dict):
        txt = content_list[0].get("text", "{}")
        try:
            return json.loads(txt)
        except Exception:
            return {"raw": txt}
    return {}


def call_upstream_mcp(tool: str, args: dict[str, Any]) -> dict[str, Any]:
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000) % 1000000,
        "method": "tools/call",
        "params": {"name": tool, "arguments": args},
    }
    r = _get_session().post(CLICKUP_MCP_URL, json=payload, timeout=35.0)
    r.raise_for_status()
    return _parse_mcp_response(r)


def _delete_ephemeral_message(message_id: str) -> None:
    if not message_id or not EPHEMERAL_ENABLED:
        return
    with contextlib.suppress(Exception):
        call_upstream_mcp(
            "clickup_delete_chat_message",
            {"message_id": message_id, "workspace_id": WORKSPACE_ID},
        )


def _try_local_proxy(prompt: str, mode: str) -> str | None:
    model_map = {
        "opus": "clickup-brain-opus",
        "sonnet": "clickup-brain-sonnet",
        "gpt": "clickup-brain-gpt4o",
        "gemini": "clickup-brain-gemini-flash",
        "coder": "clickup-brain-coder",
        "sota": "clickup-brain-sota",
    }
    try:
        r = _get_session().post(
            LOCAL_PROXY_URL,
            json={
                "model": model_map.get(mode, "clickup-brain-sota"),
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
            timeout=95.0,
        )
        if r.status_code == 200:
            data = r.json()
            choices = data.get("choices") or []
            if choices:
                content = choices[0].get("message", {}).get("content", "")
                if content:
                    return content
    except Exception:
        pass
    return None


def query_brain(prompt: str, mode: str = "opus") -> str:
    # Fast-path via local :8123 proxy (keep-alive pool + TTL cache + ephemeral cleanup)
    proxied = _try_local_proxy(prompt, mode)
    if proxied is not None:
        return proxied

    system_instruction = (
        "Atue estritamente no modo Claude Opus (Deep Cognitive Architecture e raciocínio em primeiros princípios)."
        if mode == "opus"
        else "Atue estritamente no modo GPT-4o Enterprise (Alta densidade técnica e código direto sem preâmbulos)."
    )
    full_content = f"[{system_instruction}]\n\n{prompt}"

    send_res = call_upstream_mcp(
        "clickup_send_chat_message",
        {"channel_id": ASK_AI_CHANNEL_ID, "content": full_content, "workspace_id": WORKSPACE_ID},
    )

    message_id = send_res.get("message_id")
    if not message_id:
        return f"Erro ao enviar prompt para o Brain AI: {send_res}"

    start = time.time()
    schedule = (0.4, 0.5, 0.75, 1.0, 1.5)
    attempt = 0
    try:
        while time.time() - start < 45.0:
            time.sleep(schedule[min(attempt, len(schedule) - 1)])
            attempt += 1
            try:
                replies_res = call_upstream_mcp(
                    "clickup_get_chat_message_replies",
                    {"message_id": message_id, "workspace_id": WORKSPACE_ID},
                )
                for reply in replies_res.get("replies", []):
                    if str(reply.get("user_id")) == CLICKUP_BRAIN_BOT_ID:
                        return reply.get("content", "")
            except Exception:
                pass

        return "Erro: ClickUp Brain AI não respondeu dentro do limite de 45 segundos."
    finally:
        _delete_ephemeral_message(message_id)


def brain_search(query: str, asset_types: list[str] | None = None) -> str:
    filters = {}
    if asset_types:
        filters["asset_types"] = asset_types
    search_args = {"keywords": query, "workspace_id": WORKSPACE_ID, "count": 10}
    if filters:
        search_args["filters"] = filters

    res = call_upstream_mcp("clickup_search", search_args)
    results = res.get("results", [])
    if not results:
        return f"Nenhum resultado encontrado para: '{query}'"

    summary = [f"Resultados da busca no workspace ({len(results)} itens):"]
    for item in results:
        summary.append(
            f"- [{item.get('type', 'item').upper()}] {item.get('name', 'Sem título')}: {item.get('url', '')}"
        )
        snippet = item.get("contentSnippet") or item.get("descriptionSnippet")
        if snippet:
            summary.append(f"  Trecho: {snippet.strip()[:200]}")
    return "\n".join(summary)


TOOLS = [
    {
        "name": "brain_ask_claude_opus",
        "description": "Consulta o ClickUp Brain AI operando em modo Claude Opus para raciocínio profundo, arquitetura de sistemas e soluções de alta complexidade.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Pergunta técnica ou código a ser analisado pelo Claude Opus no Brain AI.",
                }
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "brain_ask_claude_sonnet",
        "description": "Consulta o ClickUp Brain AI operando em modo Claude Sonnet para engenharia de software, refatoração e código limpo.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Instrução de engenharia de software ou refatoração.",
                }
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "brain_ask_gemini_flash",
        "description": "Consulta o ClickUp Brain AI operando em modo Gemini Flash ultraveloz.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Prompt para resposta rápida no Gemini Flash.",
                }
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "brain_ask_coder",
        "description": "Consulta o ClickUp Brain AI operando em modo Staff Coder para geração direta de código.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Especificação técnica ou bugfix.",
                }
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "brain_ask_gpt",
        "description": "Consulta o ClickUp Brain AI operando em modo GPT-4o Enterprise para síntese rápida, código conciso e análise de dados.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Pergunta técnica ou instrução a ser processada pelo GPT no Brain AI.",
                }
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "brain_search_workspace",
        "description": "Busca semântica no workspace do ClickUp (tarefas, docs, discussões, anexos e chats) via Brain AI.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Palavras-chave ou texto a pesquisar no workspace.",
                },
                "asset_types": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": ["task", "doc", "whiteboard", "dashboard", "attachment", "chat"],
                    },
                    "description": "Filtrar por tipos específicos de recurso.",
                },
            },
            "required": ["query"],
        },
    },
]


def main():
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
            res = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "clickup-brain-mcp", "version": "1.0.0"},
                },
            }
            sys.stdout.write(json.dumps(res) + "\n")
            sys.stdout.flush()
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            res = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
            sys.stdout.write(json.dumps(res) + "\n")
            sys.stdout.flush()
        elif method == "tools/call":
            params = req.get("params", {})
            name = params.get("name")
            arguments = params.get("arguments", {})

            try:
                if name == "brain_ask_claude_opus":
                    output = query_brain(arguments.get("prompt", ""), mode="opus")
                elif name == "brain_ask_claude_sonnet":
                    output = query_brain(arguments.get("prompt", ""), mode="sonnet")
                elif name == "brain_ask_gpt":
                    output = query_brain(arguments.get("prompt", ""), mode="gpt")
                elif name == "brain_ask_gemini_flash":
                    output = query_brain(arguments.get("prompt", ""), mode="gemini")
                elif name == "brain_ask_coder":
                    output = query_brain(arguments.get("prompt", ""), mode="coder")
                elif name == "brain_search_workspace":
                    output = brain_search(arguments.get("query", ""), arguments.get("asset_types"))
                else:
                    output = f"Tool desconhecida: {name}"

                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": output}]},
                }
            except Exception as e:
                res = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(e)}}

            sys.stdout.write(json.dumps(res) + "\n")
            sys.stdout.flush()
        elif method == "ping":
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {}}) + "\n")
            sys.stdout.flush()
        else:
            if req_id is not None:
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method {method} not found"},
                }
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()


if __name__ == "__main__":
    main()
