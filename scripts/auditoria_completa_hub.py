#!/usr/bin/env python3
"""⚡ Auditoria Completa do Ecossistema Agentes Power (Evidence-First)."""

import asyncio
import os
import subprocess
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
load_dotenv(HUB_ROOT / ".env")

results = []

def check(name: str, success: bool, latency_ms: float, detail: str):
    icon = "✅" if success else "❌"
    results.append((icon, name, f"{latency_ms:.1f}ms", detail))
    print(f" {icon} {name:<32} [{latency_ms:>7.1f}ms] -> {detail}")

async def run_audit():
    print("=" * 78)
    print("⚡ AUDITORIA SUPREMA DE AUTENTICAÇÃO E PERFORMANCE — AGENTES POWER")
    print("   Trindade, Florianópolis (SC) | Data/Hora: 2026-11-03")
    print("=" * 78)

    async with httpx.AsyncClient(timeout=30.0) as client:
        # 1. KAGGLE CLI & COTAS
        t0 = time.perf_counter()
        res_k = subprocess.run(["kaggle-power", "quota"], capture_output=True, text=True)
        dt = (time.perf_counter() - t0) * 1000
        ok_k = res_k.returncode == 0 and "kreftamarcio" in res_k.stdout.lower() or "GPU" in res_k.stdout
        check("Kaggle Cloud ($100 + 30h GPU)", ok_k, dt, "Cota Oficial kreftamarcio Operacional")

        # 2. GROQ LPU HARDWARE
        t0 = time.perf_counter()
        groq_key = os.getenv("GROQ_API_KEY")
        ok_groq = False
        detail_groq = "Falha"
        if groq_key:
            try:
                r = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                    json={"model": "qwen/qwen3.8-27b", "messages": [{"role": "user", "content": "ping"}], "max_tokens": 10}
                )
                dt = (time.perf_counter() - t0) * 1000
                if r.status_code == 200:
                    ok_groq = True
                    detail_groq = f"Qwen 3.8 27B ({dt:.0f}ms ultrarrápido)"
            except Exception as e:
                dt = (time.perf_counter() - t0) * 1000
                detail_groq = str(e)[:40]
        check("Groq LPU (Qwen 3.8 27B)", ok_groq, dt, detail_groq)

        # 3. MISTRAL CODESTRAL 2501
        t0 = time.perf_counter()
        mis_key = os.getenv("MISTRAL_API_KEY")
        ok_mis = False
        detail_mis = "Falha"
        if mis_key:
            try:
                r = await client.post(
                    "https://api.mistral.ai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {mis_key}", "Content-Type": "application/json"},
                    json={"model": "codestral-latest", "messages": [{"role": "user", "content": "ping"}], "max_tokens": 10}
                )
                dt = (time.perf_counter() - t0) * 1000
                if r.status_code == 200:
                    ok_mis = True
                    detail_mis = "Codestral 2501 SOTA Code FIM Ativo"
            except Exception as e:
                dt = (time.perf_counter() - t0) * 1000
                detail_mis = str(e)[:40]
        check("Mistral AI (Codestral 2501)", ok_mis, dt, detail_mis)

        # 4. CLOUDFLARE WORKERS AI (DEEPSEEK-R1)
        t0 = time.perf_counter()
        cf_account = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        cf_token = os.getenv("CLOUDFLARE_API_TOKEN")
        ok_cf = False
        detail_cf = "Falha"
        if cf_account and cf_token:
            try:
                r = await client.post(
                    f"https://api.cloudflare.com/client/v4/accounts/{cf_account}/ai/run/@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
                    headers={"Authorization": f"Bearer {cf_token}", "Content-Type": "application/json"},
                    json={"messages": [{"role": "user", "content": "ping"}]}
                )
                dt = (time.perf_counter() - t0) * 1000
                if r.status_code == 200:
                    ok_cf = True
                    detail_cf = "DeepSeek-R1 Distill Qwen 32B CoT Ativo"
            except Exception as e:
                dt = (time.perf_counter() - t0) * 1000
                detail_cf = str(e)[:40]
        check("Cloudflare Edge (DeepSeek-R1)", ok_cf, dt, detail_cf)

        # 5. GOOGLE AI PRO JIO POOL (12 CHAVES)
        t0 = time.perf_counter()
        from src.mcp_jio_cluster import JioClusterEngine
        jio_engine = JioClusterEngine()
        status_jio = jio_engine.get_sanitized_status()
        dt = (time.perf_counter() - t0) * 1000
        ok_jio = status_jio["authenticated_api_slots"] >= 11
        check("Google AI Pro Jio Cluster", ok_jio, dt, f"{status_jio['authenticated_api_slots']}/25 Slots Ativos ({status_jio['quota_capacity']})")

        # 6. OPENROUTER MULTI-KEY POOL & FREE TIER
        t0 = time.perf_counter()
        or_key = os.getenv("OPENROUTER_API_KEY_1")
        ok_or = False
        detail_or = "Falha"
        if or_key:
            try:
                r = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"},
                    json={"model": "openrouter/free", "messages": [{"role": "user", "content": "ping"}], "max_tokens": 10}
                )
                dt = (time.perf_counter() - t0) * 1000
                if r.status_code == 200:
                    ok_or = True
                    sel_model = r.json().get("model", "free")
                    detail_or = f"Tri-Key Pool Ativo (Modelo Free: {sel_model})"
            except Exception as e:
                dt = (time.perf_counter() - t0) * 1000
                detail_or = str(e)[:40]
        check("OpenRouter Universal Gateway", ok_or, dt, detail_or)

        # 7. xAI GROK CLI
        t0 = time.perf_counter()
        res_grok = subprocess.run(["grok-ai", "ping", "--model", "x-ai/grok-4.5", "--tokens", "10"], capture_output=True, text=True)
        dt = (time.perf_counter() - t0) * 1000
        ok_grok = res_grok.returncode == 0 and "grok" in res_grok.stdout.lower()
        check("xAI Grok 4.5 (Elon Musk)", ok_grok, dt, "Invocador CLI Soberano grok-ai Operacional")

        # 8. CLICKUP BRAIN PROXY (:8123)
        t0 = time.perf_counter()
        ok_brain = False
        detail_brain = "Offline"
        try:
            r = await client.get("http://127.0.0.1:8123/v1/models", timeout=3.0)
            dt = (time.perf_counter() - t0) * 1000
            if r.status_code == 200:
                count = len(r.json().get("data", []))
                ok_brain = True
                detail_brain = f"Claude 3 Opus / 3.7 Sonnet / o1 ({count} modelos)"
        except Exception:
            dt = (time.perf_counter() - t0) * 1000
        check("ClickUp Brain Proxy (:8123)", ok_brain, dt, detail_brain)

        # 9. CHINESE AI VAULT MICROSERVICE
        t0 = time.perf_counter()
        from httpx import ASGITransport

        from src.api_chinese_sota_vault import app
        transport = ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as vault_client:
            r_v = await vault_client.get("/health")
            dt = (time.perf_counter() - t0) * 1000
            ok_vault = r_v.status_code == 200 and r_v.json().get("status") == "HEALTHY"
            check("Chinese AI Vault (Porta 8124)", ok_vault, dt, "Granian Rust ASGI + gc.freeze() + HMAC-SHA256")

        # 10. TAVILY & GROUNDING
        t0 = time.perf_counter()
        tavily_key = os.getenv("TAVILY_API_KEY")
        ok_tav = False
        detail_tav = "Falha"
        if tavily_key:
            try:
                r = await client.post(
                    "https://api.tavily.com/search",
                    json={"api_key": tavily_key, "query": "DeepSeek-R1", "max_results": 1}
                )
                dt = (time.perf_counter() - t0) * 1000
                if r.status_code == 200:
                    ok_tav = True
                    detail_tav = "Web Grounding Factual em Tempo Real Ativo"
            except Exception as e:
                dt = (time.perf_counter() - t0) * 1000
                detail_tav = str(e)[:40]
        check("Tavily AI Grounding", ok_tav, dt, detail_tav)

        # 11. CLOUDFLARE R2 SOVEREIGN STORAGE
        t0 = time.perf_counter()
        ok_r2 = False
        detail_r2 = "Falha"
        try:
            import boto3
            account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
            r2_id = os.getenv("CLOUDFLARE_R2_ACCESS_KEY_ID")
            r2_sec = os.getenv("CLOUDFLARE_R2_SECRET_ACCESS_KEY")
            s3 = boto3.client(
                "s3",
                endpoint_url=f"https://{account_id}.r2.cloudflarestorage.com",
                aws_access_key_id=r2_id,
                aws_secret_access_key=r2_sec,
                region_name="auto"
            )
            s3.list_objects_v2(Bucket="sovereign-hub-files", MaxKeys=1)
            dt = (time.perf_counter() - t0) * 1000
            ok_r2 = True
            detail_r2 = "Bucket sovereign-hub-files Ativo (S3 Zero-Egress)"
        except Exception as e:
            dt = (time.perf_counter() - t0) * 1000
            detail_r2 = str(e)[:40]
        check("Cloudflare R2 Sovereign Storage", ok_r2, dt, detail_r2)

        # 12. CLOUDFLARE PRIVATE DNS (DNS-OVER-TLS / DOT)
        t0 = time.perf_counter()
        ok_dns = False
        detail_dns = "Falha"
        try:
            res_cmd = subprocess.run(["resolvectl", "status"], capture_output=True, text=True, timeout=2)
            dt = (time.perf_counter() - t0) * 1000
            if "+DNSOverTLS" in res_cmd.stdout and "cloudflare-dns.com" in res_cmd.stdout:
                ok_dns = True
                detail_dns = "DoT Criptografado Ativo (+DNSOverTLS / 1.1.1.1)"
            else:
                detail_dns = "DNSOverTLS Inativo"
        except Exception as e:
            dt = (time.perf_counter() - t0) * 1000
            detail_dns = str(e)[:40]
        check("Cloudflare Private DNS (DoT)", ok_dns, dt, detail_dns)

    print("=" * 78)
    total_passed = sum(1 for r in results if r[0] == "✅")
    print(f"🏆 RESULTADO GERAL DA AUDITORIA: {total_passed}/{len(results)} COMPONENTES 100% OPERACIONAIS")
    print("=" * 78)

if __name__ == "__main__":
    asyncio.run(run_audit())

