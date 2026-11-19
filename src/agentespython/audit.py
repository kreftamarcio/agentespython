"""
agentespython.audit
===================
Auditoria soberana em tempo real de todos os MCP Servers, contas (Kaggle 4x,
ModelScope 4x, Hugging Face 3x), Perplexity Computer MCP, Scrapers (Tavily,
Firecrawl, Exa) e APIs de IA / Self-Hosts integrados ao hub.
"""

from __future__ import annotations

import asyncio
import base64
import json
import time
from pathlib import Path
from typing import Any

import httpx
from dotenv import dotenv_values

HUB_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = HUB_ROOT / ".env"
MCP_CONFIG_PATH = Path.home() / ".gemini/antigravity/mcp_config.json"


class SovereignAuditor:
    """Auditor assíncrono unificado de MCPs, contas e APIs de IA (zero vazamento de segredos)."""

    def __init__(self, env_path: Path = ENV_PATH, mcp_config_path: Path = MCP_CONFIG_PATH) -> None:
        self.env_path = env_path
        self.mcp_config_path = mcp_config_path
        self.env = dotenv_values(env_path) if env_path.exists() else {}

    def list_mcp_servers(self) -> list[dict[str, Any]]:
        """Lista os servidores MCP configurados no Antigravity sem expor tokens."""
        if not self.mcp_config_path.exists():
            return []
        data = json.loads(self.mcp_config_path.read_text(encoding="utf-8"))
        servers = data.get("mcpServers") or data.get("servers") or {}
        items: list[dict[str, Any]] = []
        for name, cfg in sorted(servers.items()):
            raw_target = str(cfg.get("serverUrl") or cfg.get("url") or cfg.get("command") or "?")
            sanitized_target = raw_target.split("?")[0]
            items.append(
                {
                    "name": name,
                    "target": sanitized_target,
                    "disabled": bool(cfg.get("disabled", False)),
                }
            )
        return items

    @staticmethod
    async def _probe(
        client: httpx.AsyncClient,
        name: str,
        category: str,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        try:
            resp = await client.request(method, url, headers=headers, json=json_body)
            ms = round((time.perf_counter() - t0) * 1000, 1)
            return {
                "name": name,
                "category": category,
                "status": resp.status_code,
                "ok": 200 <= resp.status_code < 300,
                "latency_ms": ms,
            }
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000, 1)
            return {
                "name": name,
                "category": category,
                "status": "ERR",
                "ok": False,
                "latency_ms": ms,
                "error": type(exc).__name__,
            }

    async def audit_all_async(self) -> dict[str, Any]:
        """Executa sondagem assíncrona paralela de contas, MCPs, scrapers e APIs de IA."""
        tasks = []
        async with httpx.AsyncClient(follow_redirects=True, timeout=10.0) as client:
            # Kaggle (4 slots)
            for idx, (uk, kk) in enumerate(
                [
                    ("KAGGLE_USER", "KAGGLE_KEY"),
                    ("KAGGLE_USER_1", "KAGGLE_KEY_1"),
                    ("KAGGLE_USER_2", "KAGGLE_KEY_2"),
                    ("KAGGLE_USER_3", "KAGGLE_KEY_3"),
                ]
            ):
                u, k = self.env.get(uk), self.env.get(kk)
                if u and k:
                    b64 = base64.b64encode(f"{u}:{k}".encode()).decode()
                    tasks.append(
                        self._probe(
                            client,
                            f"kaggle:{u}",
                            "kaggle",
                            "GET",
                            "https://www.kaggle.com/api/v1/competitions/list?page=1",
                            headers={"Authorization": f"Basic {b64}"},
                        )
                    )

            # ModelScope (4 tokens)
            ms_endpoint = self.env.get("MODELSCOPE_ENDPOINT", "https://api-inference.modelscope.cn/v1")
            for tk in ("MODELSCOPE_API_TOKEN", "MODELSCOPE_BACKUP_TOKEN", "MODELSCOPE_TOKEN_3", "MODELSCOPE_TOKEN_4"):
                tok = self.env.get(tk)
                if tok:
                    tasks.append(
                        self._probe(
                            client,
                            f"modelscope:{tk}",
                            "modelscope",
                            "GET",
                            f"{ms_endpoint}/models",
                            headers={"Authorization": f"Bearer {tok}"},
                        )
                    )

            # Hugging Face (3 tokens)
            for hk in ("HF_TOKEN", "HF_TOKEN_DEV12", "HF_TOKEN_FKM1989"):
                tok = self.env.get(hk)
                if tok:
                    tasks.append(
                        self._probe(
                            client,
                            f"huggingface:{hk}",
                            "huggingface",
                            "GET",
                            "https://huggingface.co/api/whoami-v2",
                            headers={"Authorization": f"Bearer {tok}"},
                        )
                    )

            # Scrapers: Tavily, Firecrawl, Exa
            if self.env.get("TAVILY_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "scraper:tavily",
                        "scraper",
                        "POST",
                        "https://api.tavily.com/search",
                        json_body={"api_key": self.env["TAVILY_API_KEY"], "query": "python", "max_results": 1},
                    )
                )
            if self.env.get("FIRECRAWL_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "scraper:firecrawl",
                        "scraper",
                        "POST",
                        "https://api.firecrawl.dev/v1/scrape",
                        headers={"Authorization": f"Bearer {self.env['FIRECRAWL_API_KEY']}"},
                        json_body={"url": "https://example.com"},
                    )
                )
            if exa_key := self.env.get("EXA_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "scraper:exa",
                        "scraper",
                        "POST",
                        "https://api.exa.ai/search",
                        headers={"x-api-key": exa_key},
                        json_body={"query": "python", "numResults": 1},
                    )
                )

            # Core AI & MCP Gateways
            tasks.append(
                self._probe(
                    client,
                    "clickup-brain:8123",
                    "ai_gateway",
                    "GET",
                    "http://127.0.0.1:8123/v1/models",
                    headers={"Authorization": "Bearer sovereign-brain-key"},
                )
            )
            if self.env.get("CLICKUP_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "clickup-mcp:hosted",
                        "mcp",
                        "POST",
                        "https://mcp.clickup.com/mcp",
                        headers={
                            "Authorization": f"Bearer {self.env['CLICKUP_API_KEY']}",
                            "Accept": "application/json, text/event-stream",
                            "x-workspace-id": self.env.get("CLICKUP_TEAM_ID") or "90182843468",
                        },
                        json_body={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                    )
                )
            if self.env.get("CLOUDFLARE_ACCOUNT_ID") and self.env.get("CLOUDFLARE_API_TOKEN"):
                tasks.append(
                    self._probe(
                        client,
                        "cloudflare:workers-ai",
                        "ai_gateway",
                        "GET",
                        f"https://api.cloudflare.com/client/v4/accounts/{self.env['CLOUDFLARE_ACCOUNT_ID']}/ai/models/search?per_page=1",
                        headers={"Authorization": f"Bearer {self.env['CLOUDFLARE_API_TOKEN']}"},
                    )
                )
            if self.env.get("GROQ_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "groq:v1/models",
                        "ai_gateway",
                        "GET",
                        "https://api.groq.com/openai/v1/models",
                        headers={"Authorization": f"Bearer {self.env['GROQ_API_KEY']}"},
                    )
                )
            if self.env.get("MISTRAL_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "mistral:v1/models",
                        "ai_gateway",
                        "GET",
                        "https://api.mistral.ai/v1/models",
                        headers={"Authorization": f"Bearer {self.env['MISTRAL_API_KEY']}"},
                    )
                )
            if self.env.get("OPENROUTER_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "openrouter:auth",
                        "ai_gateway",
                        "GET",
                        "https://openrouter.ai/api/v1/auth/key",
                        headers={"Authorization": f"Bearer {self.env['OPENROUTER_API_KEY']}"},
                    )
                )
            if self.env.get("ZENMUX_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "zenmux:v1/models",
                        "ai_gateway",
                        "GET",
                        "https://zenmux.ai/api/v1/models",
                        headers={"Authorization": f"Bearer {self.env['ZENMUX_API_KEY']}"},
                    )
                )
            if self.env.get("GITHUB_TOKEN") or self.env.get("GITHUB_PERSONAL_ACCESS_TOKEN"):
                gh = self.env.get("GITHUB_TOKEN") or self.env.get("GITHUB_PERSONAL_ACCESS_TOKEN")
                tasks.append(
                    self._probe(
                        client,
                        "github:user",
                        "ai_gateway",
                        "GET",
                        "https://api.github.com/user",
                        headers={"Authorization": f"Bearer {gh}"},
                    )
                )
            tasks.append(
                self._probe(
                    client,
                    "chinese-vault:8124",
                    "local_service",
                    "GET",
                    "http://127.0.0.1:8124/health",
                )
            )
            if self.env.get("OMNIROUTE_API_KEY"):
                tasks.append(
                    self._probe(
                        client,
                        "omniroute:20128",
                        "local_service",
                        "GET",
                        f"{self.env.get('OMNIROUTE_BASE_URL', 'http://127.0.0.1:20128/v1').rstrip('/')}/models",
                        headers={"Authorization": f"Bearer {self.env['OMNIROUTE_API_KEY']}"},
                    )
                )

            probes = await asyncio.gather(*tasks)

        mcp_servers = self.list_mcp_servers()
        ok_count = sum(1 for p in probes if p["ok"])
        return {
            "mcp_servers_count": len(mcp_servers),
            "mcp_servers": mcp_servers,
            "probes_total": len(probes),
            "probes_ok": ok_count,
            "probes": probes,
        }


def run_full_audit() -> dict[str, Any]:
    """Atalho síncrono para executar a auditoria completa via /agentespython."""
    return asyncio.run(SovereignAuditor().audit_all_async())

