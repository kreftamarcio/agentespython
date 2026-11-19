#!/usr/bin/env python3
"""⚡ Agentes Tier 2: Ultra-Fast Code Generation, LPU Acceleration & Concurrency.

Modelos Integrados:
- Qwen 3.8 27B on Groq LPU Hardware (800+ tokens/segundo)
- Mistral Codestral Latest (Mistral AI oficial)
- Meta Llama 3.3 70B Fast FP8 (Cloudflare Workers AI Edge)
- Qwen 2.5 Coder 32B Instruct (OpenRouter / Chinese Vault :8124)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import time
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()


class AgentesTier2:
    """Orquestrador Tier 2 para síntese de código, refatoração e geração ultra-rápida."""

    def __init__(self):
        self.groq_keys = [
            os.environ.get("GROQ_API_KEY", ""),
            os.environ.get("GROQ_API_KEY_2", ""),
            os.environ.get("GROQ_API_KEY_3", "")
        ]
        self.groq_keys = [k for k in self.groq_keys if k.strip()]
        self.mistral_key = os.environ.get("CODESTRAL_API_KEY") or os.environ.get("MISTRAL_API_KEY", "")
        self.cf_account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
        self.cf_token = os.environ.get("CLOUDFLARE_API_TOKEN", "")

    async def call_groq_lpu(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca Qwen 3.8 no chip LPU Groq em velocidade extrema (800+ tok/s)."""
        t0 = time.perf_counter()
        for key in self.groq_keys:
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    res = await client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                        json={
                            "model": "qwen/qwen3.8-27b",
                            "messages": [
                                {"role": "system", "content": system or "You are an expert SOTA Python engineer. Output pure, clean, tested code."},
                                {"role": "user", "content": prompt}
                            ],
                            "temperature": 0.2,
                            "max_tokens": 8192
                        }
                    )
                    if res.status_code == 200:
                        data = res.json()
                        content = data["choices"][0]["message"].get("content", "")
                        dt = (time.perf_counter() - t0) * 1000
                        return {"model": "groq-lpu-qwen-3.8-27b", "content": content, "latency_ms": round(dt, 1), "ok": True}
            except Exception:
                continue

        # Fallback para Codestral
        return await self.call_codestral(prompt, system)

    async def call_codestral(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca Mistral Codestral para geração e refatoração de código de missão crítica."""
        t0 = time.perf_counter()
        if self.mistral_key:
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    res = await client.post(
                        "https://api.mistral.ai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {self.mistral_key}", "Content-Type": "application/json"},
                        json={
                            "model": "codestral-latest",
                            "messages": [
                                {"role": "system", "content": system or "You are Codestral, state-of-the-art code generation AI."},
                                {"role": "user", "content": prompt}
                            ],
                            "temperature": 0.1
                        }
                    )
                    if res.status_code == 200:
                        data = res.json()
                        content = data["choices"][0]["message"].get("content", "")
                        dt = (time.perf_counter() - t0) * 1000
                        return {"model": "mistral-codestral-latest", "content": content, "latency_ms": round(dt, 1), "ok": True}
            except Exception:
                pass

        # Fallback para Cloudflare Llama 3.3 70B
        return await self.call_llama_fast(prompt, system)

    async def call_llama_fast(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca Llama 3.3 70B Fast FP8 na Edge da Cloudflare."""
        t0 = time.perf_counter()
        if self.cf_account and self.cf_token:
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    url = f"https://api.cloudflare.com/client/v4/accounts/{self.cf_account}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast"
                    res = await client.post(
                        url,
                        headers={"Authorization": f"Bearer {self.cf_token}"},
                        json={
                            "prompt": f"<system>{system or 'You are an expert systems programmer.'}</system>\n<user>{prompt}</user>",
                            "max_tokens": 8192
                        }
                    )
                    if res.status_code == 200:
                        data = res.json()
                        content = data.get("result", {}).get("response", "")
                        dt = (time.perf_counter() - t0) * 1000
                        return {"model": "cloudflare-llama-3.3-70b-fast", "content": content, "latency_ms": round(dt, 1), "ok": True}
            except Exception as e:
                return {"model": "llama-fast", "error": str(e), "ok": False}

        return {"model": "tier2-code", "error": "Provedores Tier 2 indisponíveis", "ok": False}

    async def run(self, query: str, engine: str = "auto") -> dict[str, Any]:
        """Despacha a query para o motor selecionado do Tier 2."""
        engine_lower = engine.lower()
        if "codestral" in engine_lower or "mistral" in engine_lower:
            return await self.call_codestral(query)
        elif "llama" in engine_lower:
            return await self.call_llama_fast(query)
        else:
            return await self.call_groq_lpu(query)


def main():
    parser = argparse.ArgumentParser(description="⚡ Agentes Tier 2: Engenharia de Código e Aceleração LPU Ultra-Rápida")
    parser.add_argument("query", nargs="?", default="Escreva uma classe FastAPI assíncrona com connection pool e zero memory leak.")
    parser.add_argument("--engine", choices=["auto", "groq", "codestral", "llama"], default="auto", help="Motor específico")
    parser.add_argument("--json", action="store_true", help="Saída em formato JSON")
    args = parser.parse_args()

    tier2 = AgentesTier2()
    res = asyncio.run(tier2.run(args.query, engine=args.engine))

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"\n⚡ [AGENTES TIER 2] Motor: {res.get('model')} | Latência: {res.get('latency_ms')}ms")
        print(f"--- [Código Gerado] ---\n{res.get('content') or res.get('error')}\n")


if __name__ == "__main__":
    main()
