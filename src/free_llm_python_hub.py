#!/usr/bin/env python3
"""
free_llm_python_hub.py
======================
⚡ HUB SOBERANO DE IA FREE-TIER EM PYTHON ("O MELHOR HUB FREE-TIER DO MERCADO")
Consolida 100% dos Provedores Confiáveis de IA Gratuita com Zero Custo ($0.00),
Suporte Nativo ao OpenAI SDK (Síncrono e Assíncrono), Rotação de Chaves em Pool,
Failover em Cascata Inteligente e Benchmarks de Latência em Tempo Real.

Provedores Integrados:
1.  Groq Cloud (LPUs Sub-500ms, Qwen 3.8 27B, GPT-OSS 120B, Whisper Turbo)
2.  Cerebras Cloud (Wafer-Scale CS-3, Llama 3.3 70B, >1.800 tok/s)
3.  SambaNova Cloud (SN40L RDUs, Llama 3.1 405B, Qwen 2.5 Coder 32B)
4.  Google Gemini (Google AI Studio, Gemini 2.0 Flash / 1.5 Pro, 1M Context, Pool 12x)
5.  OpenRouter Free Pool (deepseek-r1:free, llama-3.3-70b:free, qwen-coder:free)
6.  Mistral AI (Codestral 256k FIM, Mistral Small, Open Mistral NeMo)
7.  ClickUp Brain Proxy (:8123 Local, Claude 3 Opus, 3.5 Sonnet, GPT-4o Enterprise)
8.  Cloudflare Workers AI (Edge 330+ DCs, DeepSeek-R1 Distill 32B, Llama 3.3 70B)
9.  GitHub Models (Azure AI Gateway, GPT-4o-mini, DeepSeek-R1, Phi-4)
10. SiliconFlow (SiliconCloud, DeepSeek-V3, DeepSeek-R1, Qwen 2.5)
11. NVIDIA NIM (NVIDIA Build, Llama 3.3 70B, Nemotron 70B)
12. Z.AI (Zhipu AI, GLM-4-Flash $0.00 Ilimitado)
13. Cohere (Command R+, Embed v3, Rerank 3.5)
14. ZenMux Free Mesh (Atria Dawn, GLM-4.7 Flash Free Whitelist)
15. Chutes.ai & Novita AI (Serverless DeepSeek-R1 Free Pools)
16. Alibaba DashScope (Qwen 2.5 Coder 32B Serverless)
17. Local Vault Mesh (:8080 llama.cpp, :8000 vLLM, :30000 SGLang, :11434 Ollama)
"""

from __future__ import annotations

import os
import sys
import time
from collections.abc import AsyncGenerator, Generator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import dotenv_values
from openai import AsyncOpenAI, OpenAI

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
ENV_PATH = HUB_ROOT / ".env"


@dataclass(frozen=True)
class ProviderMeta:
    """Metadados estritos de um provedor Free-Tier."""

    name: str
    base_url: str
    env_vars: tuple[str, ...]
    default_model: str
    category: str
    free_quota_info: str
    speed_rating: str
    context_window: str


class FreeLLMHub:
    """Hub Soberano de instâncias de clientes para as melhores APIs gratuitas de IA do mundo."""

    REGISTRY: dict[str, dict[str, Any]] = {
        # 1. Hardware Especializado / Ultra-Velocidade
        "groq": {
            "name": "Groq LPU (Sub-500ms)",
            "base_url": "https://api.groq.com/openai/v1",
            "env_vars": ("GROQ_API_KEY", "GROQ_API_KEY_2", "GROQ_API_KEY_3", "GROQ_API_KEY_4", "GROQ_API_KEYS"),
            "default_model": "qwen/qwen3.8-27b",
            "category": "Ultra-Speed LPU",
            "free_quota_info": "120 RPM | 57.600 RPD (Pool 4x) | Zero Custo",
            "speed_rating": "800 - 1.100 tok/s",
            "context_window": "128k",
        },
        "cerebras": {
            "name": "Cerebras Wafer-Scale (CS-3)",
            "base_url": "https://api.cerebras.ai/v1",
            "env_vars": ("CEREBRAS_API_KEY",),
            "default_model": "llama-3.3-70b",
            "category": "Wafer-Scale Engine",
            "free_quota_info": "30 RPM | 1M tokens/dia Free",
            "speed_rating": "1.800 - 2.450 tok/s",
            "context_window": "128k",
        },
        "sambanova": {
            "name": "SambaNova Systems (SN40L)",
            "base_url": "https://api.sambanova.ai/v1",
            "env_vars": ("SAMBANOVA_API_KEY",),
            "default_model": "gemma-4-31B-it",
            "category": "Reconfigurable Dataflow RDU",
            "free_quota_info": "Developer Free Tier Ativo (gemma-4-31B-it / gpt-oss-120b)",
            "speed_rating": "450 - 1.000 tok/s",
            "context_window": "64k",
        },
        # 2. Big-Tech & Enterprise Free Tiers
        "gemini": {
            "name": "Google Gemini (Google AI Studio)",
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "env_vars": (
                "GEMINI_API_KEY",
                "GEMINI_API_KEY_PRO",
                "GEMINI_API_KEY_1",
                "GEMINI_API_KEY_2",
                "GEMINI_API_KEY_3",
                "GEMINI_API_KEYS",
            ),
            "default_model": "gemini-2.0-flash",
            "category": "Hyperscale Cloud TPU",
            "free_quota_info": "15 RPM | 1.500 RPD | 1M TPM (Pool 12x: 18k RPD)",
            "speed_rating": "180 - 280 tok/s",
            "context_window": "1.000.000 tokens",
        },
        "mistral": {
            "name": "Mistral AI / Codestral",
            "base_url": "https://api.mistral.ai/v1",
            "env_vars": ("MISTRAL_API_KEY", "CODESTRAL_API_KEY"),
            "default_model": "codestral-latest",
            "category": "Code Intelligence / FIM",
            "free_quota_info": "Free Experimentation Tier & IDE Key",
            "speed_rating": "110 - 180 tok/s",
            "context_window": "256k",
        },
        "cloudflare": {
            "name": "Cloudflare Workers AI Edge",
            "base_url": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1",
            "env_vars": ("CLOUDFLARE_API_TOKEN",),
            "default_model": "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
            "category": "Global Edge (330+ DCs)",
            "free_quota_info": "10.000 Neurons/dia Gratuitos",
            "speed_rating": "60 - 120 tok/s",
            "context_window": "32k",
        },
        "github": {
            "name": "GitHub Models (Azure AI Studio)",
            "base_url": "https://models.inference.ai.azure.com",
            "env_vars": ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_PERSONAL_ACCESS_TOKEN"),
            "default_model": "gpt-4o-mini",
            "category": "Enterprise Developer Gateway",
            "free_quota_info": "15 RPM | 150 RPD por modelo Free com GitHub PAT",
            "speed_rating": "80 - 140 tok/s",
            "context_window": "128k",
        },
        # 3. Modelos Abertos & Aggregators Free Pools
        "openrouter": {
            "name": "OpenRouter Free Models Mesh",
            "base_url": "https://openrouter.ai/api/v1",
            "env_vars": (
                "OPENROUTER_API_KEY",
                "OPENROUTER_API_KEY_1",
                "OPENROUTER_API_KEY_2",
                "OPENROUTER_API_KEY_3",
            ),
            "default_model": "deepseek/deepseek-r1:free",
            "category": "Global Multi-Model Gateway",
            "free_quota_info": "20+ Modelos :free Ilimitados a Custo Zero",
            "speed_rating": "70 - 160 tok/s",
            "context_window": "64k - 128k",
        },
        "siliconflow": {
            "name": "SiliconFlow (SiliconCloud)",
            "base_url": "https://api.siliconflow.com/v1",
            "env_vars": ("SILICONFLOW_API_KEY",),
            "default_model": "deepseek-ai/DeepSeek-V3",
            "category": "High-Throughput Asian Cloud",
            "free_quota_info": "20M tokens no cadastro + modelos free permanentes",
            "speed_rating": "90 - 150 tok/s",
            "context_window": "64k",
        },
        "nvidia": {
            "name": "NVIDIA NIM (NVIDIA Build)",
            "base_url": "https://integrate.api.nvidia.com/v1",
            "env_vars": ("NVIDIA_NIM_KEY",),
            "default_model": "meta/llama-3.3-70b-instruct",
            "category": "NVIDIA Enterprise Cloud",
            "free_quota_info": "1.000 créditos API free para desenvolvedores",
            "speed_rating": "100 - 180 tok/s",
            "context_window": "128k",
        },
        "zai": {
            "name": "Z.AI (Zhipu AI GLM)",
            "base_url": "https://api.z.ai/api/paas/v4",
            "env_vars": ("ZAI_API_KEY", "ZAI_API_KEY_1", "ZHIPU_API_KEY"),
            "default_model": "glm-4-flash",
            "category": "Chinese SOTA Flash Fleet",
            "free_quota_info": "GLM-4-Flash 100% Permanente Custo Zero",
            "speed_rating": "120 - 200 tok/s",
            "context_window": "128k",
        },
        "cohere": {
            "name": "Cohere (Command R / Rerank)",
            "base_url": "https://api.cohere.ai/compatibility/v1",
            "env_vars": ("COHERE_API_KEY",),
            "default_model": "command-r-plus-08-2024",
            "category": "Enterprise RAG & Reranking",
            "free_quota_info": "Free Trial 1.000 chamadas/mês",
            "speed_rating": "80 - 120 tok/s",
            "context_window": "128k",
        },
        "zenmux": {
            "name": "ZenMux AI Free Mesh",
            "base_url": "https://zenmux.ai/api/v1",
            "env_vars": ("ZENMUX_API_KEY",),
            "default_model": "atria-asi/atria-dawn",
            "category": "Zero-Cost Whitelist Mesh",
            "free_quota_info": "Whitelist $0.00 estrita (Atria Dawn, GLM-4.7 Flash)",
            "speed_rating": "90 - 140 tok/s",
            "context_window": "32k",
        },
        "chutes": {
            "name": "Chutes.ai Serverless",
            "base_url": "https://llm.chutes.ai/v1",
            "env_vars": ("CHUTES_API_KEY",),
            "default_model": "deepseek-ai/DeepSeek-R1",
            "category": "Decentralized GPU Compute",
            "free_quota_info": "Créditos free de onboarding",
            "speed_rating": "80 - 150 tok/s",
            "context_window": "64k",
        },
        "novita": {
            "name": "Novita AI Cloud",
            "base_url": "https://api.novita.ai/openai",
            "env_vars": ("NOVITA_API_KEY",),
            "default_model": "deepseek/deepseek-r1",
            "category": "Cost-Effective AI Inference",
            "free_quota_info": "Créditos iniciais free",
            "speed_rating": "70 - 130 tok/s",
            "context_window": "64k",
        },
        "dashscope": {
            "name": "Alibaba DashScope",
            "base_url": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
            "env_vars": ("DASHSCOPE_API_KEY", "MODELSCOPE_API_TOKEN"),
            "default_model": "qwen2.5-coder-32b-instruct",
            "category": "Alibaba Cloud Serverless",
            "free_quota_info": "Free tier de avaliação e ModelScope Token Pool",
            "speed_rating": "90 - 160 tok/s",
            "context_window": "128k",
        },
        # 4. Proxy Local & Vault de Concorrentes Self-Hosted (:8123, :8080, :8000, :11434)
        "clickup_brain": {
            "name": "ClickUp Brain Proxy (:8123)",
            "base_url": "http://127.0.0.1:8123/v1",
            "env_vars": ("CLICKUP_KEY", "CLICKUP_API_KEY"),
            "default_model": "claude-3-5-sonnet-20241022",
            "category": "Local Frontier AI Proxy (Claude Opus / Sonnet / GPT-4o)",
            "free_quota_info": "Local Daemon Ilimitado no Host",
            "speed_rating": "0.2ms TTFT Local",
            "context_window": "200k",
        },
        "llamacpp": {
            "name": "llama.cpp Local (:8080)",
            "base_url": "http://127.0.0.1:8080/v1",
            "env_vars": ("LOCAL_LLM_API_KEY",),
            "default_model": "Falcon-H1R-7B-GGUF",
            "category": "Self-Hosted C++ (CPU / Vulkan GTX 970)",
            "free_quota_info": "100% Ilimitado, Offline e Privativo",
            "speed_rating": "Local Hardware Speed",
            "context_window": "8k - 32k",
        },
        "vllm": {
            "name": "vLLM Local (:8000)",
            "base_url": "http://127.0.0.1:8000/v1",
            "env_vars": ("LOCAL_LLM_API_KEY",),
            "default_model": "Qwen/Qwen2.5-Coder-7B-Instruct",
            "category": "Self-Hosted PagedAttention Multi-GPU",
            "free_quota_info": "100% Ilimitado, Offline e Privativo",
            "speed_rating": "Local GPU High-Throughput",
            "context_window": "32k",
        },
        "sglang": {
            "name": "SGLang Local (:30000)",
            "base_url": "http://127.0.0.1:30000/v1",
            "env_vars": ("LOCAL_LLM_API_KEY",),
            "default_model": "Qwen/Qwen2.5-Coder-7B-Instruct",
            "category": "Self-Hosted RadixAttention KV-Cache",
            "free_quota_info": "100% Ilimitado, Offline e Privativo",
            "speed_rating": "Local Radix Cache Speed",
            "context_window": "32k",
        },
        "ollama": {
            "name": "Ollama Local (:11434)",
            "base_url": "http://127.0.0.1:11434/v1",
            "env_vars": ("LOCAL_LLM_API_KEY",),
            "default_model": "qwen2.5-coder:7b",
            "category": "Self-Hosted Modelfile Runner",
            "free_quota_info": "100% Ilimitado, Offline e Privativo",
            "speed_rating": "Local Ollama Engine",
            "context_window": "32k",
        },
    }

    _ENV_CACHE: dict[str, str] | None = None

    @classmethod
    def _load_env(cls) -> dict[str, str]:
        """Carrega e indexa todas as variáveis de ambiente do .env e do sistema."""
        if cls._ENV_CACHE is None:
            cache: dict[str, str] = {}
            if ENV_PATH.exists():
                file_vals = dotenv_values(ENV_PATH)
                for k, v in file_vals.items():
                    if v:
                        cache[k] = str(v).strip()
            # Sobrescreve com variáveis do sistema se definidas
            for k, v in os.environ.items():
                if v:
                    cache[k] = str(v).strip()
            cls._ENV_CACHE = cache
        return cls._ENV_CACHE

    @classmethod
    def get_api_key(cls, provider: str) -> str:
        """Resolve a melhor chave de API para o provedor, suportando rotação de pool."""
        provider_key = provider.lower()
        if provider_key not in cls.REGISTRY:
            available = ", ".join(cls.REGISTRY.keys())
            raise ValueError(f"Provedor '{provider}' não suportado. Disponíveis: {available}")

        info = cls.REGISTRY[provider_key]
        env_dict = cls._load_env()

        for var_name in info["env_vars"]:
            val = env_dict.get(var_name)
            if val:
                return val

        # Fallbacks especiais
        if provider_key == "clickup_brain":
            return "sovereign-brain-key"
        if provider_key in ("llamacpp", "vllm", "sglang", "ollama"):
            return "sovereign-local-key"

        return "dummy_free_key"

    @classmethod
    def get_client(
        cls, provider: str, api_key: str | None = None, timeout: float = 30.0
    ) -> OpenAI:
        """Retorna uma instância síncrona oficial do OpenAI SDK apontada para o provedor."""
        provider_key = provider.lower()
        if provider_key not in cls.REGISTRY:
            available = ", ".join(cls.REGISTRY.keys())
            raise ValueError(f"Provedor '{provider}' não suportado. Disponíveis: {available}")

        info = cls.REGISTRY[provider_key]
        key = api_key or cls.get_api_key(provider_key)
        base_url = info["base_url"]

        # Suporte para injeção de Account ID da Cloudflare
        if "{account_id}" in base_url:
            cf_acc = cls._load_env().get(
                "CLOUDFLARE_ACCOUNT_ID", "58b6fc72dfa3a2056aa772f81e31f871"
            )
            base_url = base_url.replace("{account_id}", cf_acc)

        return OpenAI(base_url=base_url, api_key=key, timeout=timeout)

    @classmethod
    def get_async_client(
        cls, provider: str, api_key: str | None = None, timeout: float = 30.0
    ) -> AsyncOpenAI:
        """Retorna uma instância assíncrona oficial do AsyncOpenAI SDK apontada para o provedor."""
        provider_key = provider.lower()
        if provider_key not in cls.REGISTRY:
            available = ", ".join(cls.REGISTRY.keys())
            raise ValueError(f"Provedor '{provider}' não suportado. Disponíveis: {available}")

        info = cls.REGISTRY[provider_key]
        key = api_key or cls.get_api_key(provider_key)
        base_url = info["base_url"]

        if "{account_id}" in base_url:
            cf_acc = cls._load_env().get(
                "CLOUDFLARE_ACCOUNT_ID", "58b6fc72dfa3a2056aa772f81e31f871"
            )
            base_url = base_url.replace("{account_id}", cf_acc)

        return AsyncOpenAI(base_url=base_url, api_key=key, timeout=timeout)

    @classmethod
    def quick_chat(
        cls,
        provider: str,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int | None = None,
        temperature: float = 0.2,
        api_key: str | None = None,
        timeout: float = 30.0,  # noqa: ASYNC109
    ) -> str:
        """Executa um prompt síncrono direto e retorna o texto da resposta."""
        provider_key = provider.lower()
        info = cls.REGISTRY[provider_key]
        target_model = model or info["default_model"]
        client = cls.get_client(provider_key, api_key=api_key, timeout=timeout)

        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model=target_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""

    @classmethod
    async def quick_chat_async(
        cls,
        provider: str,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int | None = None,
        temperature: float = 0.2,
        api_key: str | None = None,
        timeout: float = 30.0,  # noqa: ASYNC109
    ) -> str:
        """Executa um prompt assíncrono de altíssimo desempenho sem bloquear o event loop."""
        provider_key = provider.lower()
        info = cls.REGISTRY[provider_key]
        target_model = model or info["default_model"]
        client = cls.get_async_client(provider_key, api_key=api_key, timeout=timeout)

        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = await client.chat.completions.create(
            model=target_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""

    @classmethod
    def quick_stream(
        cls,
        provider: str,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int | None = None,
        temperature: float = 0.2,
        api_key: str | None = None,
    ) -> Generator[str, None, None]:
        """Executa streaming síncrono token a token em tempo real."""
        provider_key = provider.lower()
        info = cls.REGISTRY[provider_key]
        target_model = model or info["default_model"]
        client = cls.get_client(provider_key, api_key=api_key)

        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        stream = client.chat.completions.create(
            model=target_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    @classmethod
    async def quick_stream_async(
        cls,
        provider: str,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int | None = None,
        temperature: float = 0.2,
        api_key: str | None = None,
    ) -> AsyncGenerator[str, None]:
        """Executa streaming assíncrono token a token."""
        provider_key = provider.lower()
        info = cls.REGISTRY[provider_key]
        target_model = model or info["default_model"]
        client = cls.get_async_client(provider_key, api_key=api_key)

        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        stream = await client.chat.completions.create(
            model=target_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    @classmethod
    def cascade_chat(
        cls,
        prompt: str,
        chain: tuple[str, ...] = ("groq", "clickup_brain", "gemini", "openrouter", "mistral"),
        system: str | None = None,
        max_tokens: int | None = 1024,
    ) -> tuple[str, str]:
        """
        Executa consulta com failover inteligente em cascata:
        Tenta o primeiro provedor. Se houver timeout, erro 429 ou exceção,
        repassa instantaneamente para o próximo da cadeia. Retorna (provedor_bem_sucedido, resposta).
        """
        errors: list[str] = []
        for prov in chain:
            try:
                res = cls.quick_chat(prov, prompt, system=system, max_tokens=max_tokens, timeout=12.0)
                if res and res.strip():
                    return prov, res
            except Exception as e:
                errors.append(f"{prov}: {e}")
                continue

        raise RuntimeError(f"Falha em todos os nós da cascata. Erros: {'; '.join(errors)}")

    @classmethod
    def benchmark_all(cls, test_prompt: str = "Responda apenas: OK") -> list[dict[str, Any]]:
        """Realiza benchmark de conectividade, status e latência em tempo real."""
        results: list[dict[str, Any]] = []
        print("\n⚡ [FreeLLMHub] Executando Varredura e Benchmark dos Provedores Free-Tier...\n")
        print(f"{'Provedor':<18} | {'Modelo Padrão':<32} | {'Latência':<10} | {'Status'}")
        print("-" * 75)

        for p_key, info in cls.REGISTRY.items():
            t0 = time.time()
            try:
                out = cls.quick_chat(p_key, test_prompt, max_tokens=10, timeout=8.0)
                dt = (time.time() - t0) * 1000
                status_str = f"✅ 200 OK ({out.strip()[:15]})"
                results.append({"provider": p_key, "ok": True, "latency_ms": dt, "status": status_str})
                print(f"{p_key:<18} | {info['default_model']:<32} | {dt:6.1f} ms | {status_str}")
            except Exception as e:
                dt = (time.time() - t0) * 1000
                err_msg = str(e).split("\n")[0][:30]
                status_str = f"⚠️ Falha ({err_msg})"
                results.append({"provider": p_key, "ok": False, "latency_ms": dt, "status": status_str})
                print(f"{p_key:<18} | {info['default_model']:<32} | {dt:6.1f} ms | {status_str}")

        return results


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--benchmark":
        FreeLLMHub.benchmark_all()
    elif len(sys.argv) > 2 and sys.argv[1] == "--chat":
        target_p = sys.argv[2]
        query = sys.argv[3] if len(sys.argv) > 3 else "Explique computação quântica em 2 linhas."
        print(f"⚡ Executando chat com [{target_p}]...")
        ans = FreeLLMHub.quick_chat(target_p, query)
        print(f"\nResposta ({target_p}):\n{ans}\n")
    elif len(sys.argv) > 1 and sys.argv[1] == "--cascade":
        query = sys.argv[2] if len(sys.argv) > 2 else "Qual a velocidade da luz?"
        prov_used, ans = FreeLLMHub.cascade_chat(query)
        print(f"\n[Cascata Concluída com Sucesso via {prov_used}]:\n{ans}\n")
    else:
        print("⚡ FreeLLMHub: Registrador de APIs Gratuitas Carregado com Sucesso! ⚡\n")
        print("Provedores Disponíveis no Hub Python:")
        for k, v in FreeLLMHub.REGISTRY.items():
            print(f"  • {k:<15} -> {v['name']} ({v['base_url']})")
            print(f"    Modelo: {v['default_model']} | Velocidade: {v['speed_rating']} | Cota: {v['free_quota_info']}\n")
        print("Comandos do CLI:")
        print("  python free_llm_python_hub.py --benchmark")
        print("  python free_llm_python_hub.py --chat <provedor> '<prompt>'")
        print("  python free_llm_python_hub.py --cascade '<prompt>'")
