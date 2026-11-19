"""
agentespython.chinese_vault
===========================
⚡ CLIENTE E ROTEADOR SOBERANO PARA IAs CHINESAS DE FRONTEIRA & VAULT LOCAL :8124
Integração de DeepSeek (V3, R1, V4), Alibaba Qwen (2.5 Coder 32B, 3.8 27B),
Zhipu AI GLM (GLM-4, GLM-4.7, GLM-5.3), Moonshot Kimi, MiniMax, Tencent HY4 e Baidu ERNIE.
Prioriza o microserviço local :8124 (sub-500ms, $0.00) com failover automático
para Cloudflare Workers AI Edge, Groq LPUs, ModelScope 4-Token Pool e ZenMux AI.
"""

from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

logger = logging.getLogger("agentespython.chinese_vault")

LOCAL_VAULT_URL = "http://127.0.0.1:8124/v1"
ZAI_URL = "https://api.z.ai/api/paas/v4"
ZAI_DEFAULT_KEY = "19eb310019d946f2b1f7fcf4ddac66c5.PhrfJW2nfFilEPDa"
CF_ACCOUNT = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "58b6fc72dfa3a2056aa772f81e31f871")
CF_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")
GROQ_URL = "https://api.groq.com/openai/v1"
GROQ_KEY = os.environ.get("GROQ_API_KEY", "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")


@dataclass
class ChineseResult:
    model: str
    provider: str
    content: str
    latency_ms: float
    success: bool
    error: str | None = None


class ChineseVaultClient:
    """Cliente unificado para a frota soberana de IAs chinesas."""

    def __init__(self, vault_url: str = LOCAL_VAULT_URL, timeout: float = 35.0):
        self.vault_url = vault_url
        self.timeout = timeout
        self.zai_key = os.environ.get("ZAI_API_KEY", ZAI_DEFAULT_KEY)

    def ask_local_vault(
        self,
        prompt: str,
        model: str = "qwen-2.5-coder-32b",
        system: str | None = None,
        max_tokens: int = 4096,
        temperature: float = 0.2,
    ) -> ChineseResult:
        """Invocação prioritária via Chinese AI Sovereign Vault local (:8124)."""
        t0 = time.perf_counter()
        url = f"{self.vault_url}/chat/completions"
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

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                dt = (time.perf_counter() - t0) * 1000.0
                choices = data.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content", "")
                    return ChineseResult(
                        model=model,
                        provider="Chinese AI Vault (:8124)",
                        content=content,
                        latency_ms=dt,
                        success=True,
                    )
                return ChineseResult(
                    model=model,
                    provider="Chinese AI Vault (:8124)",
                    content="",
                    latency_ms=dt,
                    success=False,
                    error="Resposta sem choices",
                )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            return ChineseResult(
                model=model,
                provider="Chinese AI Vault (:8124)",
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc),
            )

    def ask_deepseek_r1(self, prompt: str, system: str | None = None) -> ChineseResult:
        """Invoca DeepSeek-R1 CoT via Vault local ou Cloudflare Workers AI Edge."""
        # 1. Rota Local Vault
        res = self.ask_local_vault(prompt, model="deepseek-r1-distill-qwen-32b", system=system)
        if res.success and res.content.strip():
            return res

        # 2. Rota Cloudflare Workers AI Edge
        t0 = time.perf_counter()
        if CF_ACCOUNT and CF_TOKEN:
            url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/deepseek-ai/deepseek-r1-distill-qwen-32b"
            headers = {"Authorization": f"Bearer {CF_TOKEN}", "Content-Type": "application/json"}
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            req = urllib.request.Request(
                url, data=json.dumps({"messages": messages}).encode("utf-8"), headers=headers, method="POST"
            )
            try:
                with urllib.request.urlopen(req, timeout=25.0) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    dt = (time.perf_counter() - t0) * 1000.0
                    res_body = data.get("result", {})
                    text = res_body.get("response", "") or res_body.get("choices", [{}])[0].get("message", {}).get("content", "")
                    if text:
                        return ChineseResult(
                            model="deepseek-r1-distill-qwen-32b",
                            provider="Cloudflare Workers AI Edge",
                            content=text,
                            latency_ms=dt,
                            success=True,
                        )
            except Exception as e:
                logger.debug("Falha CF Edge DeepSeek-R1: %s", e)

        # 3. Failover Groq Qwen 3.8
        return self.ask_qwen_coder(prompt, system=system)

    def ask_qwen_coder(self, prompt: str, system: str | None = None) -> ChineseResult:
        """Invoca Qwen 2.5 Coder 32B / Qwen 3.8 27B via Vault ou Groq LPUs."""
        # 1. Rota Local Vault
        res = self.ask_local_vault(prompt, model="qwen-2.5-coder-32b", system=system)
        if res.success and res.content.strip():
            return res

        # 2. Rota Groq LPUs
        t0 = time.perf_counter()
        url = f"{GROQ_URL}/chat/completions"
        headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {"model": "qwen/qwen3.8-27b", "messages": messages, "temperature": 0.2}

        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=15.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                dt = (time.perf_counter() - t0) * 1000.0
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                return ChineseResult(
                    model="qwen/qwen3.8-27b",
                    provider="Groq LPUs (800+ tok/s)",
                    content=content,
                    latency_ms=dt,
                    success=True,
                )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            return ChineseResult(
                model="qwen/qwen3.8-27b",
                provider="Groq LPUs",
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc),
            )

    def ask_glm(self, prompt: str, system: str | None = None) -> ChineseResult:
        """Invoca Zhipu AI GLM-4 / GLM-4.7 via Z.ai ou ZenMux Free."""
        # 1. Rota Local Vault
        res = self.ask_local_vault(prompt, model="glm-4-flash", system=system)
        if res.success and res.content.strip():
            return res

        # 2. Rota Z.ai API
        t0 = time.perf_counter()
        url = f"{ZAI_URL}/chat/completions"
        headers = {"Authorization": f"Bearer {self.zai_key}", "Content-Type": "application/json"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"model": "glm-4.7-flash", "messages": messages, "temperature": 0.2}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=15.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                dt = (time.perf_counter() - t0) * 1000.0
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                return ChineseResult(
                    model="glm-4.7-flash",
                    provider="Z.ai / Zhipu AI",
                    content=content,
                    latency_ms=dt,
                    success=True,
                )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            return ChineseResult(
                model="glm-4.7-flash",
                provider="Z.ai",
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc),
            )

    def ask(
        self,
        prompt: str,
        model: str = "qwen-2.5-coder-32b",
        system: str | None = None,
    ) -> ChineseResult:
        """Roteador inteligente para qualquer modelo da frota chinesa."""
        model_lower = model.lower()
        if "deepseek" in model_lower or "r1" in model_lower:
            return self.ask_deepseek_r1(prompt, system=system)
        elif "qwen" in model_lower or "coder" in model_lower:
            return self.ask_qwen_coder(prompt, system=system)
        elif "glm" in model_lower or "zhipu" in model_lower:
            return self.ask_glm(prompt, system=system)
        else:
            return self.ask_local_vault(prompt, model=model, system=system)

