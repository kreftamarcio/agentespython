#!/usr/bin/env python3
"""⚡ Agentes Tier 1: SOTA Deep Reasoning, Formal Proofs, CoT & Verification.

Modelos Integrados:
- Claude 3 Opus / Claude 3.5 Sonnet / Claude 3.7 (ClickUp Brain Proxy :8123)
- DeepSeek-R1 Distill 32B CoT (Cloudflare Workers AI / Chinese Vault :8124)
- OpenAI o1 & o3-mini (ClickUp Brain Proxy :8123)
- xAI Grok 4.5 / 4.7 (OpenRouter Universal Gateway / Vault :8124)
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


class AgentesTier1:
    """Orquestrador Tier 1 para deduções formais, provas de complexidade e raciocínio L9."""

    def __init__(self):
        self.clickup_url = "http://127.0.0.1:8123/v1/chat/completions"
        self.vault_url = "http://127.0.0.1:8124/v1/chat/completions"
        self.cf_account = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
        self.cf_token = os.environ.get("CLOUDFLARE_API_TOKEN")

    async def call_deepseek_r1(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca DeepSeek-R1 Distill 32B com Chain-of-Thought formal."""
        t0 = time.perf_counter()
        # 1. Tentar via Chinese Vault Local (:8124)
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                res = await client.post(
                    self.vault_url,
                    json={
                        "model": "deepseek-r1-distill-qwen-32b",
                        "messages": [
                            {"role": "system", "content": system or "You are DeepSeek-R1. Reason deeply before answering."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.6
                    }
                )
                if res.status_code == 200:
                    data = res.json()
                    content = data["choices"][0]["message"].get("content", "")
                    reasoning = data["choices"][0]["message"].get("reasoning", "")
                    dt = (time.perf_counter() - t0) * 1000
                    return {"model": "deepseek-r1-distill-32b", "content": content, "reasoning": reasoning, "latency_ms": round(dt, 1), "ok": True}
        except Exception:
            pass

        # 2. Fallback direto Cloudflare Workers AI Edge
        if self.cf_account and self.cf_token:
            try:
                async with httpx.AsyncClient(timeout=45.0) as client:
                    url = f"https://api.cloudflare.com/client/v4/accounts/{self.cf_account}/ai/run/@cf/deepseek-ai/deepseek-r1-distill-qwen-32b"
                    res = await client.post(
                        url,
                        headers={"Authorization": f"Bearer {self.cf_token}"},
                        json={"prompt": f"<system>{system or 'Think step by step.'}</system>\n<user>{prompt}</user>"},
                    )
                    if res.status_code == 200:
                        data = res.json()
                        resp_text = data.get("result", {}).get("response", "")
                        dt = (time.perf_counter() - t0) * 1000
                        return {"model": "deepseek-r1-cf-edge", "content": resp_text, "latency_ms": round(dt, 1), "ok": True}
            except Exception as e:
                return {"model": "deepseek-r1", "error": str(e), "ok": False}

        return {"model": "deepseek-r1", "error": "Endpoints indisponíveis", "ok": False}

    async def call_claude_opus(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca Claude 3 Opus via ClickUp Brain Sovereign Proxy (:8123)."""
        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                res = await client.post(
                    self.clickup_url,
                    json={
                        "model": "claude-3-opus-20240229",
                        "messages": [
                            {"role": "system", "content": system or "You are Claude 3 Opus, Principal AI Architect."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.2
                    }
                )
                if res.status_code == 200:
                    data = res.json()
                    content = data["choices"][0]["message"].get("content", "")
                    dt = (time.perf_counter() - t0) * 1000
                    return {"model": "claude-3-opus", "content": content, "latency_ms": round(dt, 1), "ok": True}
        except Exception:
            pass

        # Fallback para DeepSeek-R1 se ClickUp der timeout
        return await self.call_deepseek_r1(prompt, system)

    async def call_grok(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca xAI Grok 4.5 via Vault (:8124)."""
        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                res = await client.post(
                    self.vault_url,
                    json={
                        "model": "x-ai/grok-4.5",
                        "messages": [
                            {"role": "system", "content": system or "You are Grok 4.5 by xAI. Provide sharp, rigorous analysis."},
                            {"role": "user", "content": prompt}
                        ]
                    }
                )
                if res.status_code == 200:
                    data = res.json()
                    content = data["choices"][0]["message"].get("content", "")
                    dt = (time.perf_counter() - t0) * 1000
                    return {"model": "x-ai/grok-4.5", "content": content, "latency_ms": round(dt, 1), "ok": True}
        except Exception:
            return await self.call_deepseek_r1(prompt, system)

    async def run(self, query: str, engine: str = "auto") -> dict[str, Any]:
        """Despacha a query para o motor selecionado do Tier 1."""
        engine_lower = engine.lower()
        if "opus" in engine_lower or "claude" in engine_lower:
            return await self.call_claude_opus(query)
        elif "grok" in engine_lower:
            return await self.call_grok(query)
        else:
            return await self.call_deepseek_r1(query)


def main():
    parser = argparse.ArgumentParser(description="⚡ Agentes Tier 1: Raciocínio Profundo, Deduções Formais e CoT")
    parser.add_argument("query", nargs="?", default="Explique a invariante matemática de atenção Radix com prova formal.")
    parser.add_argument("--engine", choices=["auto", "r1", "opus", "grok"], default="auto", help="Motor específico")
    parser.add_argument("--json", action="store_true", help="Saída em formato JSON")
    args = parser.parse_args()

    tier1 = AgentesTier1()
    res = asyncio.run(tier1.run(args.query, engine=args.engine))

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"\n🧠 [AGENTES TIER 1] Motor: {res.get('model')} | Latência: {res.get('latency_ms')}ms")
        if res.get("reasoning"):
            print(f"\n--- [Cadeia de Raciocínio (CoT)] ---\n{res['reasoning']}\n")
        print(f"--- [Resposta Final] ---\n{res.get('content') or res.get('error')}\n")


if __name__ == "__main__":
    main()
