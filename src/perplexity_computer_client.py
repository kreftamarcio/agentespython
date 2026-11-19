#!/usr/bin/env python3
"""
perplexity_computer_client.py
=============================
Cliente Python SOTA de Alto Desempenho para Perplexity Computer MCP.
- Autenticação 100% via OAuth 2.0 PKCE (Bearer Token).
- Protocolo: JSON-RPC 2.0 sobre Streamable HTTP / SSE.
- Gerenciamento automático de sessão (mcp-session-id) e keep-alive.
- Economia Máxima de Tokens: Roteamento inteligente por modos (light/GLM 5.3, standard/Opus 5.5, high/Astra, ultra/Fable).
- Ferramentas nativas: call_perplexity_computer, models_list, projects_list, read_thread.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MCP_ENDPOINT = "https://www.perplexity.ai/rest/computer/mcp"
TOKEN_FILE = Path.home() / ".config" / "perplexity" / "mcp_tokens.json"


@dataclass
class PerplexityTaskResult:
    success: bool
    text: str
    thread_id: str | None = None
    mode: str | None = None
    model: str | None = None
    task_status: str = "completed"
    latency_ms: float = 0.0
    error: str | None = None
    structured_content: dict[str, Any] = field(default_factory=dict)


class PerplexityComputerClient:
    """Cliente robusto para integração do Perplexity Computer MCP no ecossistema Python."""

    def __init__(
        self,
        access_token: str | None = None,
        endpoint: str = MCP_ENDPOINT,
        timeout: float = 60.0
    ) -> None:
        self.endpoint = endpoint
        self.timeout = timeout
        self.access_token = access_token or self._load_token()
        self.session_id: str | None = None
        self._models_cache: dict[str, Any] | None = None

    def _load_token(self) -> str:
        """Carrega o token de acesso persistido do OAuth oficial."""
        env_token = os.environ.get("PERPLEXITY_OAUTH_TOKEN")
        if env_token:
            return env_token.strip()

        if TOKEN_FILE.exists():
            try:
                data = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
                tok = data.get("access_token")
                if tok:
                    return tok.strip()
            except Exception as exc:
                print(f"⚠️ Aviso: Falha ao ler {TOKEN_FILE}: {exc}")

        env_api_key = os.environ.get("PERPLEXITY_API_KEY")
        if env_api_key:
            return env_api_key.strip()

        raise RuntimeError(
            "Nenhum token do Perplexity Computer encontrado. "
            "Execute a autenticação OAuth ou defina PERPLEXITY_OAUTH_TOKEN."
        )

    def _make_request(
        self,
        payload: dict[str, Any],
        require_session: bool = True
    ) -> tuple[dict[str, Any], str | None]:
        """Executa requisição HTTP Streamable MCP com tratamento de sessão."""
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"
        }
        if require_session and self.session_id:
            headers["mcp-session-id"] = self.session_id

        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.endpoint, data=data_bytes, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                new_session = resp.headers.get("mcp-session-id")
                if new_session:
                    self.session_id = new_session

                content_type = resp.headers.get("Content-Type", "")
                raw_body = resp.read().decode("utf-8")

                # Se for SSE (text/event-stream), extrai a linha 'data: '
                if "text/event-stream" in content_type:
                    for line in raw_body.splitlines():
                        if line.startswith("data: "):
                            parsed = json.loads(line[6:])
                            return parsed, self.session_id
                    # Fallback
                    for line in raw_body.splitlines():
                        if line.startswith("{") and line.endswith("}"):
                            return json.loads(line), self.session_id

                return json.loads(raw_body), self.session_id

        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8", errors="ignore")
            # Se a sessão foi invalidada ou ausente, reseta e re-inicializa
            if err.code in (400, 404) and "session" in err_body.lower():
                self.session_id = None
                return {"error": f"HTTP {err.code}: {err_body}", "session_expired": True}, None
            raise RuntimeError(f"Erro HTTP {err.code} ao chamar Perplexity MCP: {err_body}")

    def ensure_initialized(self) -> str:
        """Garante que a sessão MCP está ativa com handshake oficial."""
        if self.session_id:
            return self.session_id

        init_payload = {
            "jsonrpc": "2.0",
            "id": int(time.time()),
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {"listChanged": True}
                },
                "clientInfo": {
                    "name": "agentes-python-hub",
                    "version": "2.0.0"
                }
            }
        }
        res, sid = self._make_request(init_payload, require_session=False)
        if sid:
            self.session_id = sid
            return sid
        raise RuntimeError(f"Falha ao obter mcp-session-id durante initialize: {res}")

    def list_models(self, force_refresh: bool = False) -> dict[str, Any]:
        """Descobre os modelos e modos disponíveis sem consumir créditos (read-only)."""
        if self._models_cache and not force_refresh:
            return self._models_cache

        self.ensure_initialized()
        payload = {
            "jsonrpc": "2.0",
            "id": int(time.time()),
            "method": "tools/call",
            "params": {
                "name": "models_list",
                "arguments": {}
            }
        }
        resp, _ = self._make_request(payload)
        content_items = resp.get("result", {}).get("content", [])
        if content_items and "text" in content_items[0]:
            try:
                models_data = json.loads(content_items[0]["text"])
                self._models_cache = models_data
                return models_data
            except Exception:
                pass
        return resp

    def list_projects(self) -> dict[str, Any]:
        """Lista os projetos associados à conta Perplexity."""
        self.ensure_initialized()
        payload = {
            "jsonrpc": "2.0",
            "id": int(time.time()),
            "method": "tools/call",
            "params": {
                "name": "projects_list",
                "arguments": {}
            }
        }
        resp, _ = self._make_request(payload)
        content_items = resp.get("result", {}).get("content", [])
        if content_items and "text" in content_items[0]:
            try:
                return json.loads(content_items[0]["text"])
            except Exception:
                pass
        return resp

    def read_thread(self, thread_id: str) -> dict[str, Any]:
        """Lê o histórico e status de uma thread existente sem consumir créditos."""
        self.ensure_initialized()
        payload = {
            "jsonrpc": "2.0",
            "id": int(time.time()),
            "method": "tools/call",
            "params": {
                "name": "read_thread",
                "arguments": {"thread_id": thread_id}
            }
        }
        resp, _ = self._make_request(payload)
        return resp

    def execute_task(
        self,
        prompt: str,
        mode: str = "light",
        model: str | None = None,
        effort: str | None = None,
        thread_id: str | None = None
    ) -> PerplexityTaskResult:
        """
        Executa uma tarefa no Perplexity Computer com roteamento de tokens.
        - mode='light': GLM 5.3 (Economia máxima de tokens / mais rápido)
        - mode='standard': Claude Opus 5.5
        - mode='high': GPT-6 Astra
        - mode='ultra': Claude Fable 5.1
        """
        t0 = time.perf_counter()
        try:
            self.ensure_initialized()
            args: dict[str, Any] = {"message": prompt}
            
            if model:
                args["model"] = model
                if effort:
                    args["effort"] = effort
            else:
                args["mode"] = mode

            if thread_id:
                args["thread_id"] = thread_id

            payload = {
                "jsonrpc": "2.0",
                "id": int(time.time()),
                "method": "tools/call",
                "params": {
                    "name": "call_perplexity_computer",
                    "arguments": args
                }
            }

            resp, _ = self._make_request(payload)
            dt = (time.perf_counter() - t0) * 1000

            if "error" in resp:
                err_msg = str(resp["error"])
                return PerplexityTaskResult(
                    success=False,
                    text="",
                    latency_ms=dt,
                    error=err_msg
                )

            res = resp.get("result", {})
            structured = res.get("structuredContent", {})
            content_list = res.get("content", [])

            # Extração de texto e metadados
            out_text = ""
            ret_thread = thread_id
            task_status = "completed"

            if structured:
                out_text = structured.get("text", "")
                ret_thread = structured.get("thread_id", ret_thread)
                task_status = structured.get("task_status", "completed")
            elif content_list:
                first_text = content_list[0].get("text", "")
                try:
                    inner_json = json.loads(first_text)
                    out_text = inner_json.get("text", first_text)
                    ret_thread = inner_json.get("thread_id", ret_thread)
                    task_status = inner_json.get("task_status", "completed")
                except Exception:
                    out_text = first_text

            return PerplexityTaskResult(
                success=True,
                text=out_text,
                thread_id=ret_thread,
                mode=mode,
                model=model,
                task_status=task_status,
                latency_ms=dt,
                structured_content=structured
            )

        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return PerplexityTaskResult(
                success=False,
                text="",
                latency_ms=dt,
                error=str(exc)
            )

    def compress_context(self, context_text: str, max_words: int = 150) -> str:
        """Utiliza o modo 'light' (GLM 5.3) para resumir e extrair fatos atômicos, economizando tokens."""
        prompt = (
            f"Extraia estritamente os fatos atômicos, requisitos e restrições do texto abaixo em "
            f"no máximo {max_words} palavras. Remova todo preâmbulo e introdução:\n\n{context_text}"
        )
        res = self.execute_task(prompt, mode="light")
        if res.success and res.text:
            return res.text.strip()
        return context_text[:1000]


# Teste rápido se executado diretamente
if __name__ == "__main__":
    client = PerplexityComputerClient()
    print("🚀 Testando Perplexity Computer Client...")
    print(f"📡 Sessão MCP: {client.ensure_initialized()}")
    models = client.list_models()
    modes = [m["mode"] for m in models.get("modes", [])]
    print(f"✅ Modos suportados: {modes}")
    
    print("⚡ Executando tarefa de verificação em modo 'light'...")
    t_res = client.execute_task("Qual a versão do Python mais recente em 2026? Responda em 1 frase.", mode="light")
    print(f"Resultado ({t_res.latency_ms:.1f}ms): {t_res.text}")
    print(f"Thread ID: {t_res.thread_id}")

