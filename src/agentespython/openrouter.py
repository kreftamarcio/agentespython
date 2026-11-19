"""
agentespython.openrouter
========================
⚡ CLIENTE SOBERANO COM POOL MULTI-CHAVE PARA OPENROUTER (ROTAÇÃO & 12 FREE MODELS)
Gerencia rotação inteligente em pool de 3 chaves (tolerância zero a 429/402)
e roteamento automático entre os 12 modelos SOTA 100% gratuitos ($0.00).
"""

from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

logger = logging.getLogger("agentespython.openrouter")

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

OPENROUTER_FREE_MODELS = [
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "cohere/north-mini-code:free",
    "google/gemma-4-31b-it:free",
    "xingchen-agi/xing4.0-29b-a4b:free",
    "recursive/flint-v1.0:free",
    "liquid/lfm-3-1.7b:free",
    "liquid/lfm-2.5-2.6b:free",
    "dots-studio/dots-3-note-preview:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
]


@dataclass
class OpenRouterResult:
    model: str
    key_index: int
    content: str
    latency_ms: float
    success: bool
    is_free: bool
    error: str | None = None


class OpenRouterPoolClient:
    """Cliente soberano para consumo resiliente da API OpenRouter com pool rotativo."""

    def __init__(self, keys_pool: list[str] | None = None, timeout: float = 30.0):
        if keys_pool:
            self.keys = keys_pool
        else:
            raw = os.environ.get("OPENROUTER_API_KEYS", "")
            self.keys = [k.strip() for k in raw.split(",") if k.strip()]
            if not self.keys:
                single = os.environ.get("OPENROUTER_API_KEY", "")
                if single:
                    self.keys = [single]
        if not self.keys:
            self.keys = [
                k for k in (
                    os.environ.get("OPENROUTER_API_KEY_1", ""),
                    os.environ.get("OPENROUTER_API_KEY_2", ""),
                    os.environ.get("OPENROUTER_API_KEY_3", ""),
                )
                if k
            ]
        self.timeout = timeout
        self.base_url = OPENROUTER_BASE_URL

    def ask(
        self,
        prompt: str,
        model: str = "google/gemma-4-26b-a4b-it:free",
        system: str | None = None,
        max_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> OpenRouterResult:
        """Executa inferência com rotação automática em caso de erro 429 ou 402."""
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
        data_bytes = json.dumps(payload).encode("utf-8")
        is_free = ":free" in model

        last_error = ""
        for idx, key in enumerate(self.keys):
            headers = {
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://agentes-python.internal",
                "X-Title": "Agentes Python Sovereign Hub",
            }
            req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    dt = (time.perf_counter() - t0) * 1000.0
                    choices = data.get("choices", [])
                    if choices:
                        content = choices[0].get("message", {}).get("content", "")
                        return OpenRouterResult(
                            model=model,
                            key_index=idx,
                            content=content,
                            latency_ms=dt,
                            success=True,
                            is_free=is_free,
                        )
                    last_error = "Choices vazio retornado"
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")[:150]
                last_error = f"Chave #{idx+1} falhou com HTTP {e.code}: {err_body}"
                if e.code in (402, 429):
                    logger.warning("OpenRouter key #%d esgotada (%d). Tentando próxima...", idx + 1, e.code)
                    continue
                else:
                    break
            except Exception as exc:
                last_error = f"Chave #{idx+1} exceção: {exc}"
                continue

        dt = (time.perf_counter() - t0) * 1000.0
        return OpenRouterResult(
            model=model,
            key_index=-1,
            content="",
            latency_ms=dt,
            success=False,
            is_free=is_free,
            error=last_error,
        )

    def ask_free(
        self,
        prompt: str,
        system: str | None = None,
        preferred_model: str | None = None,
    ) -> OpenRouterResult:
        """Roteamento prioritário entre os modelos gratuitos da malha OpenRouter."""
        models_to_try = list(OPENROUTER_FREE_MODELS)
        if preferred_model and preferred_model in models_to_try:
            models_to_try.remove(preferred_model)
            models_to_try.insert(0, preferred_model)

        last_error = ""
        for m in models_to_try[:4]:  # Tenta até 4 modelos gratuitos
            res = self.ask(prompt=prompt, model=m, system=system)
            if res.success and res.content.strip():
                return res
            last_error = res.error or "Erro desconhecido"

        return OpenRouterResult(
            model="openrouter-free-mesh",
            key_index=-1,
            content="",
            latency_ms=0.0,
            success=False,
            is_free=True,
            error=f"Falha na malha free OpenRouter: {last_error}",
        )

    def list_free_models(self) -> list[str]:
        """Retorna lista de modelos gratuitos ativos."""
        return list(OPENROUTER_FREE_MODELS)

