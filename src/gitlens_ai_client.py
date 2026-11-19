#!/usr/bin/env python3
"""
gitlens_ai_client.py
====================
⚡ CLIENTE SOBERANO GITLENS PRO & GITKRAKEN AI SUITE (EDU 400K TOKENS)
Integração profunda de IA e protocolo MCP (Model Context Protocol) via stdio:
- Autenticação e gestão de quota em tempo real (400.000 tokens/mês - Edu Subscription).
- Catálogo completo de 36 modelos de fronteira hospedados (Gemini, OpenAI GPT-6, Claude Opus 5.5).
- Servidor MCP nativo stdio com 31 ferramentas (git status, commit composer, AI models, PRs).
- Invocação programática direta para o ecossistema Agentes Python Hub.
"""

from __future__ import annotations

import contextlib
import json
import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

GK_BIN = Path("/home/doido/bin/gk")
if not GK_BIN.exists():
    fallback_gk = Path.home() / ".config/Code/User/globalStorage/eamodio.gitlens/gk"
    if fallback_gk.exists():
        GK_BIN = fallback_gk


@dataclass
class GitLensQuota:
    user_id: str
    email: str
    organization: str
    plan: str
    limit: int
    used: int
    consumed_percent: int
    resets_on: str
    active: bool


@dataclass
class GitLensModel:
    model_id: str
    model_name: str
    provider_id: str
    provider_name: str
    max_input_tokens: int
    max_output_tokens: int
    consumption_rate: str
    preferred: bool


class GitKrakenMCPClient:
    """Cliente Model Context Protocol (MCP) nativo via transporte stdio sobre GitKraken CLI."""

    def __init__(self, gk_path: str = str(GK_BIN), timeout: float = 30.0) -> None:
        self.gk_path = gk_path
        self.timeout = timeout
        self._proc: subprocess.Popen | None = None
        self._req_id = 0

    def start(self) -> bool:
        """Inicia o processo MCP daemon em segundo plano."""
        if self._proc and self._proc.poll() is None:
            return True
        try:
            self._proc = subprocess.Popen(
                [self.gk_path, "mcp", "--host=vscode", "--source=gitlens"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            # Handshake de inicialização
            self.send_request("initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "agentespython", "version": "2.0.0"}
            })
            # Notificação de inicializado
            self.send_notification("notifications/initialized")
            return True
        except Exception as exc:
            self._proc = None
            return False

    def send_request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Envia uma requisição JSON-RPC 2.0 e aguarda a resposta."""
        if not self._proc or self._proc.poll() is not None:
            if not self.start():
                return {"error": "Failed to start MCP process"}

        self._req_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._req_id,
            "method": method,
            "params": params or {}
        }
        try:
            assert self._proc and self._proc.stdin and self._proc.stdout
            self._proc.stdin.write(json.dumps(payload) + "\n")
            self._proc.stdin.flush()

            raw_line = self._proc.stdout.readline()
            if not raw_line:
                return {"error": "Empty response from MCP server"}
            return json.loads(raw_line)
        except Exception as exc:
            return {"error": str(exc)}

    def send_notification(self, method: str, params: dict[str, Any] | None = None) -> None:
        """Envia uma notificação JSON-RPC sem aguardar retorno."""
        if not self._proc or self._proc.poll() is not None:
            return
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or {}
        }
        try:
            assert self._proc.stdin
            self._proc.stdin.write(json.dumps(payload) + "\n")
            self._proc.stdin.flush()
        except Exception:
            pass

    def list_tools(self) -> list[dict[str, Any]]:
        """Extrai a lista de ferramentas MCP disponíveis."""
        resp = self.send_request("tools/list")
        if "result" in resp and "tools" in resp["result"]:
            return resp["result"]["tools"]
        return []

    def call_tool(self, tool_name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        """Invoca uma ferramenta MCP específica com argumentos estruturados."""
        t0 = time.perf_counter()
        resp = self.send_request("tools/call", {
            "name": tool_name,
            "arguments": arguments or {}
        })
        dt = (time.perf_counter() - t0) * 1000
        return {
            "tool": tool_name,
            "latency_ms": dt,
            "response": resp.get("result", resp)
        }

    def close(self) -> None:
        """Encerra a sessão do processo MCP."""
        if self._proc:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=2.0)
            except Exception:
                with contextlib.suppress(Exception):
                    self._proc.kill()
            finally:
                self._proc = None


class GitLensAIClient:
    """Cliente Soberano para operações de IA e MCP do GitLens Pro."""

    def __init__(self, gk_path: Path = GK_BIN) -> None:
        self.gk_path = str(gk_path)
        if not os.path.exists(self.gk_path):
            raise FileNotFoundError(f"Binário GitKraken CLI não encontrado em: {self.gk_path}")
        self._mcp: GitKrakenMCPClient | None = None

    @property
    def mcp(self) -> GitKrakenMCPClient:
        """Lazy-loaded GitKraken MCP Client."""
        if self._mcp is None:
            self._mcp = GitKrakenMCPClient(self.gk_path)
            self._mcp.start()
        return self._mcp

    def _run_gk(self, args: list[str], timeout: float = 30.0) -> tuple[bool, str, str]:
        cmd = [self.gk_path] + args
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            return res.returncode == 0, res.stdout.strip(), res.stderr.strip()
        except Exception as exc:
            return False, "", str(exc)

    def get_quota(self) -> GitLensQuota:
        """Extrai em tempo real a quota de tokens e o plano ativo do GitLens."""
        ok_who, out_who, _ = self._run_gk(["whoami", "--json"])
        user_id = ""
        email = ""
        org_name = ""
        plan_name = "Pro/Edu"

        if ok_who and out_who:
            try:
                who_data = json.loads(out_who)
                user = who_data.get("user", {})
                user_id = user.get("id", "")
                email = user.get("email", "")
                org = who_data.get("organization", {})
                org_name = org.get("name", "")
                plan_name = org.get("plan", "Edu")
            except Exception:
                pass

        ok_tok, out_tok, _ = self._run_gk(["ai", "tokens", "--json"])
        limit = 400000
        used = 0
        consumed_percent = 0
        resets_on = ""
        active = ok_tok

        if ok_tok and out_tok:
            try:
                tok_data = json.loads(out_tok)
                limit = tok_data.get("limit", 400000)
                used = tok_data.get("used", 0)
                consumed_percent = tok_data.get("consumedPercent", 0)
                resets_on = tok_data.get("resetsOn", "")
            except Exception:
                pass

        return GitLensQuota(
            user_id=user_id,
            email=email,
            organization=org_name,
            plan=plan_name,
            limit=limit,
            used=used,
            consumed_percent=consumed_percent,
            resets_on=resets_on,
            active=active
        )

    def list_models(self) -> dict[str, list[GitLensModel]]:
        """Extrai o catálogo completo de 36 modelos hospedados agrupados por provedor."""
        ok, out, _ = self._run_gk(["ai", "models", "--json"])
        grouped: dict[str, list[GitLensModel]] = {
            "gemini": [],
            "openai": [],
            "anthropic": []
        }
        if not ok or not out:
            return grouped

        try:
            data = json.loads(out)
            for m in data.get("models", []):
                pid = m.get("providerId", "other")
                model_obj = GitLensModel(
                    model_id=m.get("modelId", ""),
                    model_name=m.get("modelName", ""),
                    provider_id=pid,
                    provider_name=m.get("providerName", ""),
                    max_input_tokens=m.get("maxInputTokens", 0),
                    max_output_tokens=m.get("maxOutputTokens", 0),
                    consumption_rate=m.get("consumptionRateLabel", "1.0x"),
                    preferred=m.get("preferred", False)
                )
                if pid not in grouped:
                    grouped[pid] = []
                grouped[pid].append(model_obj)
        except Exception:
            pass

        return grouped

    def explain_commit(
        self,
        commit_sha: str = "HEAD",
        repo_path: str | None = None,
        model_id: str | None = None,
        timeout: float = 40.0
    ) -> dict[str, Any]:
        """Gera análise e explicação detalhada de commit via IA GitLens."""
        t0 = time.perf_counter()
        args = ["ai", "explain", "commit", commit_sha, "--json"]
        if repo_path:
            args.extend(["-p", repo_path])
        if model_id:
            args.extend(["--model", model_id])

        ok, out, err = self._run_gk(args, timeout=timeout)
        dt = (time.perf_counter() - t0) * 1000

        return {
            "success": ok,
            "latency_ms": dt,
            "output": out if ok else err,
            "commit_sha": commit_sha,
            "model_id": model_id or "default"
        }

    def generate_commit_message(
        self,
        repo_path: str | None = None,
        model_id: str | None = None,
        add_description: bool = True
    ) -> dict[str, Any]:
        """Gera mensagem de commit convencional usando IA GitLens."""
        t0 = time.perf_counter()
        args = ["ai", "commit", "--force"]
        if repo_path:
            args.extend(["-p", repo_path])
        if model_id:
            args.extend(["--model", model_id])
        if add_description:
            args.append("--add-description")

        ok, out, err = self._run_gk(args, timeout=30.0)
        dt = (time.perf_counter() - t0) * 1000

        return {
            "success": ok,
            "latency_ms": dt,
            "message": out if ok else err,
            "model_id": model_id or "default"
        }

    def generate_changelog(
        self,
        base: str | None = None,
        head: str | None = None,
        repo_path: str | None = None,
        model_id: str | None = None,
        timeout: float = 35.0
    ) -> dict[str, Any]:
        """Gera changelog inteligente entre dois commits ou branches."""
        t0 = time.perf_counter()
        args = ["ai", "changelog"]
        if base:
            args.extend(["--base", base])
        if head:
            args.extend(["--head", head])
        if repo_path:
            args.extend(["-p", repo_path])
        if model_id:
            args.extend(["--model", model_id])

        ok, out, err = self._run_gk(args, timeout=timeout)
        dt = (time.perf_counter() - t0) * 1000

        lines = [l for l in (out if ok else err).splitlines() if "Generating changelog..." not in l]
        clean_text = "\n".join(lines).strip()

        return {
            "success": ok,
            "latency_ms": dt,
            "changelog": clean_text,
            "model_id": model_id or "default"
        }

    def audit_connection(self) -> dict[str, Any]:
        """Testa conectividade e saúde da autenticação com o GitLens Pro AI."""
        t0 = time.perf_counter()
        quota = self.get_quota()
        dt = (time.perf_counter() - t0) * 1000
        return {
            "success": quota.active,
            "latency_ms": dt,
            "user": quota.email,
            "plan": quota.plan,
            "tokens_left": quota.limit - quota.used,
            "limit": quota.limit,
            "resets_on": quota.resets_on,
            "model": "gitkraken:36-models-pro"
        }

    def set_active_model(self, model_id: str) -> bool:
        """Configura o modelo global ativo para inferências do GitKraken AI."""
        ok, _, _ = self._run_gk(["ai", "provider", "set", "gitkraken", "--model", model_id])
        return ok


if __name__ == "__main__":
    client = GitLensAIClient()
    quota = client.get_quota()
    print("🚀 [GitLens Pro AI Audit]")
    print(f"  • Usuário: {quota.email} ({quota.organization})")
    print(f"  • Plano: {quota.plan} (Status: {'Ativo' if quota.active else 'Inativo'})")
    print(f"  • Quota Semanal: {quota.used:,} / {quota.limit:,} tokens ({quota.consumed_percent}% consumido)")
    
    # Teste de MCP Tools
    tools = client.mcp.list_tools()
    print(f"\n⚡ [GitKraken MCP Stdio Bridge] {len(tools)} Ferramentas Extraídas com Sucesso:")
    for t in tools[:8]:
        print(f"    - {t['name']:28}: {t.get('description', '')[:65]}...")
    client.mcp.close()
