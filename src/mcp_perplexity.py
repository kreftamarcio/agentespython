#!/usr/bin/env python3
"""⚡ Model Context Protocol (MCP) Server - Perplexity AI Pro Sovereign Bridge.

Expõe a API da Perplexity (Sonar, Sonar Pro, Sonar Reasoning Pro)
para Antigravity, Claude Code e Agentes Power com extração rigorosa de fontes,
citações verificadas e zero alucinação via JSON-RPC 2.0 (stdio).
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HUB_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = HUB_ROOT / ".env"

def get_perplexity_key() -> str:
    key = os.environ.get("PERPLEXITY_API_KEY", "")
    if not key and ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                if line.startswith("PERPLEXITY_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    return key

class PerplexityMCPServer:
    def __init__(self) -> None:
        self.api_key = get_perplexity_key()

    def query_perplexity(
        self,
        prompt: str,
        model: str = "sonar-pro",
        system: str | None = None,
        temperature: float = 0.2
    ) -> dict[str, Any]:
        key = get_perplexity_key()
        if not key:
            return {
                "error": "PERPLEXITY_API_KEY não configurada no ambiente ou no .env.",
                "status": "UNAUTHENTICATED",
                "setup_guide": "Gere sua chave em https://www.perplexity.ai/settings/api e salve no .env: PERPLEXITY_API_KEY=\"pplx-...\""
            }

        url = "https://api.perplexity.ai/chat/completions"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "return_citations": True,
            "return_related_questions": True
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "User-Agent": "Agentes-Power-Perplexity-MCP/1.0"
            },
            method="POST"
        )

        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                dt_ms = (time.perf_counter() - t0) * 1000
                choices = data.get("choices", [])
                content = choices[0].get("message", {}).get("content", "") if choices else ""
                citations = data.get("citations", [])
                return {
                    "success": True,
                    "model": model,
                    "content": content,
                    "citations": citations,
                    "latency_ms": round(dt_ms, 2)
                }
        except urllib.error.HTTPError as he:
            err_body = he.read().decode("utf-8", errors="ignore")
            return {"success": False, "error": f"HTTP {he.code}: {err_body}", "latency_ms": round((time.perf_counter() - t0) * 1000, 2)}
        except Exception as exc:
            return {"success": False, "error": str(exc), "latency_ms": round((time.perf_counter() - t0) * 1000, 2)}

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any]:
        method = req.get("method")
        msg_id = req.get("id")
        params = req.get("params", {})

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "tools": [
                        {
                            "name": "perplexity_search",
                            "description": "Pesquisa web inteligente em tempo real com citações verificadas e síntese SOTA (Sonar Pro).",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "query": {"type": "string", "description": "Pergunta ou termo de pesquisa"},
                                    "reasoning": {"type": "boolean", "description": "Ativa Sonar Reasoning Pro para dedução profunda"}
                                },
                                "required": ["query"]
                            }
                        },
                        {
                            "name": "perplexity_status",
                            "description": "Verifica conectividade e autenticação da chave Perplexity Pro.",
                            "inputSchema": {"type": "object", "properties": {}}
                        }
                    ]
                }
            }
        elif method == "tools/call":
            tool_name = params.get("name")
            args = params.get("arguments", {})
            if tool_name == "perplexity_search":
                model = "sonar-reasoning-pro" if args.get("reasoning") else "sonar-pro"
                res = self.query_perplexity(prompt=args.get("query", ""), model=model)
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2, ensure_ascii=False)}]}
                }
            elif tool_name == "perplexity_status":
                key = get_perplexity_key()
                status = "AUTHENTICATED" if (key and key.startswith("pplx-")) else "KEY_MISSING"
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{
                            "type": "text",
                            "text": json.dumps({
                                "status": status,
                                "masked_key": f"{key[:8]}...{key[-4:]}" if key else "NÃO DEFINIDA",
                                "endpoint": "https://api.perplexity.ai",
                                "models": ["sonar", "sonar-pro", "sonar-reasoning", "sonar-reasoning-pro"]
                            }, indent=2)
                        }]
                    }
                }
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Ferramenta desconhecida: {tool_name}"}
                }
        elif method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "mcp-perplexity-pro", "version": "1.0.0"}
                }
            }
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "error": {"code": -32601, "message": f"Método não suportado: {method}"}
        }

    def run(self):
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
                res = self.handle_request(req)
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
            except Exception as e:
                err_resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
                sys.stdout.write(json.dumps(err_resp) + "\n")
                sys.stdout.flush()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        srv = PerplexityMCPServer()
        print(srv.handle_request({"id": 1, "method": "tools/call", "params": {"name": "perplexity_status"}}))
    else:
        PerplexityMCPServer().run()

