#!/usr/bin/env python3
"""⚡ Model Context Protocol (MCP) Server & Client - Stack Internal Sovereign Bridge.

Workspace: marciokreftafontella (https://stackinternal.com/workspaces/marciokreftafontella)
Integração de Memória Corporativa, Conhecimento Verificado e Grounding Institucional
para Antigravity, Claude Code e Agentes Power via JSON-RPC 2.0 (stdio) e REST API.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HUB_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = HUB_ROOT / ".env"


def get_stack_config() -> dict[str, str]:
    token = os.environ.get("STACK_INTERNAL_TOKEN", "")
    workspace = os.environ.get("STACK_INTERNAL_WORKSPACE", "marciokreftafontella")
    api_url = os.environ.get("STACK_INTERNAL_API_URL", "https://api.stackoverflowteams.com/2.3")

    if not token and ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                if line.startswith("STACK_INTERNAL_TOKEN="):
                    token = line.split("=", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("STACK_INTERNAL_WORKSPACE="):
                    workspace = line.split("=", 1)[1].strip().strip('"').strip("'")

    return {
        "token": token,
        "workspace": workspace,
        "api_url": api_url,
    }


class StackInternalClient:
    """Cliente soberano para automação e indexação de conhecimento na Stack Internal."""

    def __init__(self):
        cfg = get_stack_config()
        self.token = cfg["token"]
        self.workspace = cfg["workspace"]
        self.api_url = cfg["api_url"]

    def is_configured(self) -> bool:
        return bool(self.token)

    def search_knowledge(self, query: str, tags: list[str] | None = None) -> dict[str, Any]:
        """Pesquisa conhecimento verificado, artigos e soluções na Stack Internal."""
        if not self.is_configured():
            return {
                "success": False,
                "error": "STACK_INTERNAL_TOKEN não configurado no .env.",
                "guide": f"Obtenha seu Personal Access Token em https://stackinternal.com/workspaces/{self.workspace}/control-center e salve no .env: STACK_INTERNAL_TOKEN=\"...\"",
            }

        url = f"{self.api_url}/search?site={self.workspace}&intitle={urllib.parse.quote(query)}"
        if tags:
            url += f"&tagged={';'.join(tags)}"

        headers = {
            "X-API-Access-Token": self.token,
            "User-Agent": "AgentesPower-SovereignStack/2026",
            "Accept": "application/json",
        }

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {"success": True, "results": data.get("items", []), "total": len(data.get("items", []))}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def publish_article(self, title: str, body_markdown: str, tags: list[str]) -> dict[str, Any]:
        """Publica um Artigo Institucional ou Decisão Arquitetural (ADR) na Stack Internal."""
        if not self.is_configured():
            return {
                "success": False,
                "error": "STACK_INTERNAL_TOKEN ausente. Configure o PAT no .env para permitir escrita.",
            }

        url = f"{self.api_url}/articles/add"
        headers = {
            "X-API-Access-Token": self.token,
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "AgentesPower-SovereignStack/2026",
        }
        payload = urllib.parse.urlencode({
            "site": self.workspace,
            "title": title,
            "body": body_markdown,
            "tags": ";".join(tags),
        }).encode("utf-8")

        try:
            req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {"success": True, "article": data}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def publish_solution(self, question_title: str, question_body: str, verified_answer: str, tags: list[str]) -> dict[str, Any]:
        """Cria um par canônico de Pergunta e Resposta Verificada no workspace."""
        if not self.is_configured():
            return {
                "success": False,
                "error": "STACK_INTERNAL_TOKEN ausente.",
            }

        url = f"{self.api_url}/questions/add"
        headers = {
            "X-API-Access-Token": self.token,
            "Content-Type": "application/x-www-form-urlencoded",
        }
        payload = urllib.parse.urlencode({
            "site": self.workspace,
            "title": question_title,
            "body": question_body,
            "tags": ";".join(tags),
        }).encode("utf-8")

        try:
            req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=20) as resp:
                q_data = json.loads(resp.read().decode("utf-8"))
                q_id = q_data.get("items", [{}])[0].get("question_id")

                if q_id:
                    ans_url = f"{self.api_url}/questions/{q_id}/answers/add"
                    ans_payload = urllib.parse.urlencode({
                        "site": self.workspace,
                        "body": verified_answer,
                    }).encode("utf-8")
                    ans_req = urllib.request.Request(ans_url, data=ans_payload, headers=headers, method="POST")
                    with urllib.request.urlopen(ans_req, timeout=20) as ans_resp:
                        ans_data = json.loads(ans_resp.read().decode("utf-8"))
                        return {"success": True, "question": q_data, "answer": ans_data}
                return {"success": True, "question": q_data}
        except Exception as exc:
            return {"success": False, "error": str(exc)}


# ==============================================================================
# 2. MCP JSON-RPC 2.0 Protocol Handler
# ==============================================================================
def run_mcp_server():
    """Executa o loop MCP em stdio para alimentar IDEs e agentes."""
    client = StackInternalClient()

    tools_definitions = [
        {
            "name": "stack_search_knowledge",
            "description": "Busca conhecimento técnico verificado e decisões de arquitetura no workspace Stack Internal.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Termo de busca técnica"},
                    "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags para filtro"},
                },
                "required": ["query"],
            },
        },
        {
            "name": "stack_publish_article",
            "description": "Publica um Artigo Oficial ou ADR no workspace marciokreftafontella da Stack Internal.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Título do artigo"},
                    "body_markdown": {"type": "string", "description": "Conteúdo completo em Markdown"},
                    "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags da taxonomia"},
                },
                "required": ["title", "body_markdown", "tags"],
            },
        },
    ]

    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            req = json.loads(line)
            method = req.get("method")
            msg_id = req.get("id")

            if method == "tools/list":
                resp = {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": tools_definitions}}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
            elif method == "tools/call":
                params = req.get("params", {})
                name = params.get("name")
                args = params.get("arguments", {})

                if name == "stack_search_knowledge":
                    res = client.search_knowledge(args.get("query", ""), args.get("tags"))
                    out_text = json.dumps(res, indent=2, ensure_ascii=False)
                elif name == "stack_publish_article":
                    res = client.publish_article(args.get("title", ""), args.get("body_markdown", ""), args.get("tags", []))
                    out_text = json.dumps(res, indent=2, ensure_ascii=False)
                else:
                    out_text = f"Ferramenta desconhecida: {name}"

                resp = {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {"content": [{"type": "text", "text": out_text}]},
                }
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
        except Exception as e:
            err_resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": str(e)}}
            sys.stdout.write(json.dumps(err_resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    if "--mcp" in sys.argv:
        run_mcp_server()
    else:
        cfg = get_stack_config()
        print(f"⚡ Stack Internal Sovereign Bridge — Workspace: {cfg['workspace']}")
        print(f"   Status Token: {'Ativo (Configurado)' if cfg['token'] else 'Pendente (Aguardando PAT)'}")
        print("   Para rodar como servidor MCP: python3 src/mcp_stack_internal.py --mcp")
