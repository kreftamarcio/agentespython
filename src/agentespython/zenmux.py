"""
agentespython.zenmux
====================
⚡ CLIENTE SOBERANO PARA A REDE ZENMUX AI (FREE MODELS & FRONTIER MESH)
Conexão autenticada via ZENMUX_API_KEY com whitelist rigorosa de custo zero ($0.00)
e acesso a 200+ modelos globais e chineses (GLM, Kimi, MiniMax, DeepSeek, Claude 5.5, GPT-6).
"""

from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Optional

logger = logging.getLogger("agentespython.zenmux")

ZENMUX_BASE_URL = "https://zenmux.ai/api/v1"
DEFAULT_KEY = (
    "sk-payg-cezBgsXzgHihdnJg3M4v5PXcCWVkfx_AAzjhZoQY2pYREo_uli-k8pytTIW8IWIhnMGrW88Krzjidin7_y_Mg1EYwJdCpJ_pSG2aFfRnljqgSf9bk5fXLoLKjAym8VSj8rDfazJN6WyWPZi50P-Ub6KFKW7m"
)

ZENMUX_FREE_WHITELIST = [
    "z-ai/glm-4.7-flash-free",
    "atria-asi/atria-dawn",
    "z-ai/glm-4.6v-flash-free",
    "deepseek/deepseek-v4.1-flash",
    "moonshotai/kimi-k3.1-pro-highspeed",
]


@dataclass
class ZenMuxResult:
    model: str
    content: str
    latency_ms: float
    success: bool
    is_free: bool
    cost: str = "0.00"
    error: Optional[str] = None


class ZenMuxClient:
    """Cliente soberano para consumo e failover na malha ZenMux AI."""

    def __init__(self, api_key: Optional[str] = None, timeout: float = 30.0):
        self.api_key = api_key or os.environ.get("ZENMUX_API_KEY", DEFAULT_KEY)
        self.timeout = timeout
        self.base_url = ZENMUX_BASE_URL

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "AgentesPython-Sovereign-ZenMux/2.3.0",
        }

    def ask(
        self,
        prompt: str,
        model: str = "z-ai/glm-4.7-flash-free",
        system: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> ZenMuxResult:
        """Executa inferência em modelo específico da ZenMux AI."""
        t0 = time.perf_counter()
        url = f"{self.base_url}/chat/completions"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        is_free = model in ZENMUX_FREE_WHITELIST or "free" in model
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data_bytes, headers=self._headers(), method="POST")

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                dt = (time.perf_counter() - t0) * 1000.0
                choices = data.get("choices", [])
                if not choices:
                    return ZenMuxResult(
                        model=model,
                        content="",
                        latency_ms=dt,
                        success=False,
                        is_free=is_free,
                        error="Nenhuma choice retornada pela ZenMux",
                    )
                msg = choices[0].get("message", {})
                content = msg.get("content") or msg.get("reasoning") or ""
                cost = str(data.get("usage", {}).get("cost", "0.00"))
                return ZenMuxResult(
                    model=model,
                    content=content,
                    latency_ms=dt,
                    success=True,
                    is_free=is_free,
                    cost=cost,
                )
        except urllib.error.HTTPError as e:
            dt = (time.perf_counter() - t0) * 1000.0
            err_body = e.read().decode("utf-8", errors="ignore")[:200]
            return ZenMuxResult(
                model=model,
                content="",
                latency_ms=dt,
                success=False,
                is_free=is_free,
                error=f"HTTP {e.code}: {err_body}",
            )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            return ZenMuxResult(
                model=model,
                content="",
                latency_ms=dt,
                success=False,
                is_free=is_free,
                error=str(exc),
            )

    def ask_free(
        self,
        prompt: str,
        system: Optional[str] = None,
        preferred_model: Optional[str] = None,
    ) -> ZenMuxResult:
        """
        Executa inferência com proteção estrita de custo zero ($0.00).
        Realiza failover automático em cascata por todos os modelos gratuitos da whitelist.
        """
        models_to_try = list(ZENMUX_FREE_WHITELIST)
        if preferred_model and preferred_model in models_to_try:
            models_to_try.remove(preferred_model)
            models_to_try.insert(0, preferred_model)

        last_error = ""
        for m in models_to_try:
            res = self.ask(prompt=prompt, model=m, system=system)
            if res.success and res.content.strip():
                return res
            last_error = res.error or "Resposta vazia"

        return ZenMuxResult(
            model="zenmux-free-mesh",
            content="",
            latency_ms=0.0,
            success=False,
            is_free=True,
            error=f"Todos os modelos da whitelist gratuita falharam: {last_error}",
        )

    def list_models(self) -> list[dict[str, Any]]:
        """Lista todo o catálogo de modelos disponíveis na ZenMux."""
        url = f"{self.base_url}/models"
        req = urllib.request.Request(url, headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("data", [])
        except Exception as e:
            logger.error("Erro ao listar modelos ZenMux: %s", e)
            return []
