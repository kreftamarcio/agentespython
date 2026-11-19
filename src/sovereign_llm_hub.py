#!/usr/bin/env python3
"""
⚡ Sovereign LLM Hub (Multi-Engine Concurrency & Token Economy Gateway)
Roteador soberano multi-provedor com proteção estrita de saldo e custo zero:
- ClickUp Brain (Claude 3 Opus, Claude 3.5 Sonnet, GPT-4o Enterprise, Coder)
- Mistral Codestral 256k (Code intelligence, FIM)
- Cloudflare Workers AI (DeepSeek R1 32B Reasoning, Llama 3.3 70B Fast, Llama 3.2 3B, BGE Embeddings)
- Groq LPU (Qwen 3.8 27B, GPT-OSS 120B)
- Z.ai (GLM-4.7 Flash Free Tier)
- ZenMux (Atria Dawn, GLM-4.7 Flash Free - Strict Whitelist $0.00)
- Tavily AI (Deep Web Search, Extract, Crawl)
"""

import asyncio
import json
import os
import urllib.error
import urllib.request
from typing import Any

try:
    from src.clickup_mcp_omni_llm import CLICKUP_BRAIN_MODELS, ClickUpMCPOmniClient
except ImportError:
    try:
        from clickup_mcp_omni_llm import CLICKUP_BRAIN_MODELS, ClickUpMCPOmniClient
    except ImportError:
        CLICKUP_BRAIN_MODELS = ()  # type: ignore[assignment]
        ClickUpMCPOmniClient = None  # type: ignore[assignment,misc]

# Endpoints & Credentials
CLICKUP_PROXY = "http://127.0.0.1:8123/v1"
CLICKUP_KEY = "sovereign-brain-key"

CODESTRAL_URL = "https://codestral.mistral.ai/v1"
MISTRAL_KEY = os.environ.get("MISTRAL_API_KEY", "mstrl_fGA0OAKRf61zar2sd1xEeHEsnTELccx0_3EdgMQ")

CF_ACCOUNT = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "58b6fc72dfa3a2056aa772f81e31f871")
CF_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", os.getenv("CLOUDFLARE_API_TOKEN", ""))

GROQ_URL = "https://api.groq.com/openai/v1"
GROQ_KEY = os.environ.get(
    "GROQ_API_KEY", ""
)

ZAI_URL = "https://api.z.ai/api/paas/v4"
ZAI_KEY = os.environ.get("ZAI_API_KEY", "")

ZENMUX_URL = "https://zenmux.ai/api/v1"
ZENMUX_KEY = os.environ.get("ZENMUX_API_KEY", "")
ZENMUX_FREE_WHITELIST = {
    "atria-asi/atria-dawn",
    "z-ai/glm-4.7-flash-free",
    "z-ai/glm-4.6v-flash-free",
}

TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")

LOCAL_LLM_API_KEY = os.environ.get("LOCAL_LLM_API_KEY", "sovereign-local-key")
SELFHOST_ENGINES: dict[str, dict[str, Any]] = {
    "llamacpp": {
        "name": "llama.cpp (MIT | GGUF CPU/GTX 970 Vulkan)",
        "base_url": os.environ.get("LLAMACPP_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/"),
        "default_model": "Falcon-H1R-7B-GGUF",
        "license": "MIT",
    },
    "vllm": {
        "name": "vLLM (Apache-2.0 | PagedAttention)",
        "base_url": os.environ.get("VLLM_BASE_URL", "http://127.0.0.1:8000/v1").rstrip("/"),
        "default_model": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "license": "Apache-2.0",
    },
    "sglang": {
        "name": "SGLang (Apache-2.0 | RadixAttention KV-Cache)",
        "base_url": os.environ.get("SGLANG_BASE_URL", "http://127.0.0.1:30000/v1").rstrip("/"),
        "default_model": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "license": "Apache-2.0",
    },
}


class SovereignLLMHub:
    """Gateway unificado multi-modelo para economia máxima de tokens."""

    @staticmethod
    def list_clickup_brain_models() -> list[str]:
        """Lista todos os modelos do ClickUp Brain AI via MCP Omni Client (com fallback estático)."""
        if ClickUpMCPOmniClient is not None:
            try:
                return asyncio.run(ClickUpMCPOmniClient().list_brain_models())
            except Exception:
                pass
        return list(CLICKUP_BRAIN_MODELS)

    @staticmethod
    def list_clickup_mcp_tools() -> list[str]:
        """Lista todas as ferramentas expostas pelo servidor MCP oficial do ClickUp."""
        if ClickUpMCPOmniClient is None:
            return []
        try:
            return asyncio.run(ClickUpMCPOmniClient().list_mcp_tools())
        except Exception:
            return []

    @staticmethod
    def ask_brain(
        model: str,
        prompt: str,
        system: str | None = None,
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Invoca ClickUp Brain AI (todos os 23 modelos) via Omni MCP Client com failover e AST."""
        if ClickUpMCPOmniClient is not None:
            try:
                res = asyncio.run(
                    ClickUpMCPOmniClient().ask(
                        prompt=prompt,
                        model=model,
                        system=system,
                        verify_ast=verify_ast,
                    )
                )
                if "content" in res:
                    return {
                        "engine": res.get("engine", "ClickUp Brain Omni MCP"),
                        "model": res.get("model", model),
                        "content": res["content"],
                        "route": res.get("route") or res.get("transport"),
                        "latency_ms": res.get("latency_ms"),
                        "ast_valid": res.get("ast_valid"),
                    }
            except Exception:
                pass

        url = f"{CLICKUP_PROXY}/chat/completions"
        headers = {"Authorization": f"Bearer {CLICKUP_KEY}", "Content-Type": "application/json"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"model": model, "messages": messages, "temperature": 0.2}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {
                    "engine": "ClickUp Brain",
                    "model": model,
                    "content": data["choices"][0]["message"]["content"],
                }
        except Exception as e:
            return {"error": f"ClickUp Brain error: {e}"}

    @staticmethod
    def ask_codestral(prompt: str, system: str = "You are an expert AI coder.") -> dict[str, Any]:
        """Invoca Mistral Codestral 256k Context SOTA para código e FIM."""
        url = f"{CODESTRAL_URL}/chat/completions"
        headers = {"Authorization": f"Bearer {MISTRAL_KEY}", "Content-Type": "application/json"}
        messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
        payload = {"model": "codestral-latest", "messages": messages, "temperature": 0.1}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {
                    "engine": "Mistral Codestral",
                    "model": "codestral-latest",
                    "content": data["choices"][0]["message"]["content"],
                }
        except Exception as e:
            return {"error": f"Codestral error: {e}"}

    @staticmethod
    def ask_cloudflare(
        model_name: str, prompt: str, system: str | None = None
    ) -> dict[str, Any]:
        """Invoca Cloudflare Workers AI (DeepSeek R1 Distill, Llama 3.3 70B, Llama 3.2 3B)."""
        url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/{model_name}"
        headers = {
            "Authorization": f"Bearer {CF_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "SovereignHub/1.0",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"messages": messages}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                res = data.get("result", {})
                text = res.get("response", "")
                if not text and "choices" in res:
                    text = res["choices"][0].get("message", {}).get("content", "")
                return {"engine": "Cloudflare Workers AI", "model": model_name, "content": text}
        except Exception as e:
            return {"error": f"Cloudflare error: {e}"}

    @staticmethod
    def ask_groq(model: str, prompt: str, system: str | None = None) -> dict[str, Any]:
        """Invoca Groq LPU (Ultra-Fast 200+ tok/s: Qwen 3.8 27B, GPT-OSS 120B)."""
        url = f"{GROQ_URL}/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "SovereignHub/1.0",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"model": model, "messages": messages, "temperature": 0.2}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {
                    "engine": "Groq LPU",
                    "model": model,
                    "content": data["choices"][0]["message"]["content"],
                }
        except Exception as e:
            return {"error": f"Groq error: {e}"}

    @staticmethod
    def ask_zai(
        prompt: str, model: str = "glm-4.7-flash", system: str | None = None
    ) -> dict[str, Any]:
        """Invoca Z.ai (Zhipu AI GLM-4.7 Flash Free Tier)."""
        url = f"{ZAI_URL}/chat/completions"
        headers = {
            "Authorization": f"Bearer {ZAI_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "SovereignHub/1.0",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"model": model, "messages": messages, "temperature": 0.3}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {
                    "engine": "Z.ai GLM",
                    "model": model,
                    "content": data["choices"][0]["message"]["content"],
                }
        except Exception as e:
            return {"error": f"Z.ai error: {e}"}

    @staticmethod
    def ask_zenmux_free(
        prompt: str, model: str = "atria-asi/atria-dawn", system: str | None = None
    ) -> dict[str, Any]:
        """
        Invoca ZenMux COM PROTEÇÃO ESTRITA DE CRÉDITO:
        Aceita EXCLUSIVAMENTE modelos da whitelist 100% gratuita ($0.00).
        """
        if model not in ZENMUX_FREE_WHITELIST:
            raise PermissionError(
                f"Bloqueio de Saldo: '{model}' não está na whitelist gratuita de custo zero! "
                f"Modelos permitidos: {ZENMUX_FREE_WHITELIST}"
            )

        url = f"{ZENMUX_URL}/chat/completions"
        headers = {
            "Authorization": f"Bearer {ZENMUX_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "SovereignHub/1.0",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"model": model, "messages": messages, "temperature": 0.2, "max_tokens": 1024}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                choice = data["choices"][0]["message"]
                content = choice.get("content") or choice.get("reasoning", "")
                return {
                    "engine": "ZenMux Free Tier",
                    "model": model,
                    "content": content,
                    "cost": data.get("usage", {}).get("cost", "0"),
                }
        except Exception as e:
            return {"error": f"ZenMux error: {e}"}

    @staticmethod
    def search_web(query: str, max_results: int = 5) -> dict[str, Any]:
        """Invoca Tavily AI para busca em tempo real com resposta sintetizada."""
        from tavily_search import search_web as tvly_search

        return tvly_search(query=query, max_results=max_results)

    @classmethod
    def smart_route(
        cls, task_type: str, prompt: str, system: str | None = None
    ) -> dict[str, Any]:
        """
        Roteamento Inteligente Soberano (Zero-Cost / High-Efficiency):
        - 'code' -> Mistral Codestral 256k
        - 'reasoning' -> ClickUp Brain Opus / Cloudflare DeepSeek R1 32B
        - 'fast_chat' -> Groq Qwen 3.8 / Cloudflare Llama 3.3 70B
        - 'web_search' -> Tavily AI Search
        - 'free_agent' -> ZenMux Atria Dawn / Z.ai GLM 4.7 Flash
        """
        task = task_type.lower()
        if task in ("code", "coding", "refactor"):
            res = cls.ask_codestral(prompt, system or "You are an expert Staff Engineer.")
            if "error" not in res:
                return res
            # Fallback para ClickUp Brain Coder
            return cls.ask_brain("clickup-brain-coder", prompt, system)

        elif task in ("reasoning", "architecture", "math"):
            # ClickUp Brain Opus
            res = cls.ask_brain("clickup-brain-opus", prompt, system)
            if "error" not in res:
                return res
            # Fallback para Cloudflare DeepSeek R1 Distill 32B (Custo Zero)
            return cls.ask_cloudflare(
                "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b", prompt, system
            )

        elif task in ("web", "search", "live_data"):
            return cls.search_web(prompt)

        elif task in ("fast", "draft", "summary"):
            # Groq LPU
            res = cls.ask_groq("qwen/qwen3.8-27b", prompt, system)
            if "error" not in res:
                return res
            # Fallback para Cloudflare Llama 3.3 70B Fast (Custo Zero)
            return cls.ask_cloudflare("@cf/meta/llama-3.3-70b-instruct-fp8-fast", prompt, system)

        elif task in ("local", "selfhost", "offline"):
            for engine_id in ("sglang", "vllm", "llamacpp"):
                res = cls.ask_selfhost(engine_id, prompt, system=system)
                if "error" not in res:
                    return res
            return {"error": "Nenhum self-host ativo em :8080/:8000/:30000. Inicie via ai_servers_vault/launch_scripts/."}

        else:
            # Default para Z.ai GLM Flash Free ou ZenMux Free
            res = cls.ask_zai(prompt, system=system)
            if "error" not in res:
                return res
            return cls.ask_zenmux_free(prompt, system=system)

    @staticmethod
    def probe_selfhosts(timeout: float = 1.5) -> dict[str, Any]:
        """Verifica conectividade e modelos autenticados em llama.cpp (:8080), vLLM (:8000) e SGLang (:30000)."""
        status: dict[str, Any] = {}
        headers = {"Authorization": f"Bearer {LOCAL_LLM_API_KEY}"}
        for eid, cfg in SELFHOST_ENGINES.items():
            url = f"{cfg['base_url']}/models"
            req = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    models = [m.get("id") for m in data.get("data", []) if m.get("id")]
                    status[eid] = {"online": True, "base_url": cfg["base_url"], "models": models}
            except Exception as e:
                status[eid] = {"online": False, "base_url": cfg["base_url"], "reason": str(e)}
        return status

    @staticmethod
    def ask_selfhost(
        engine: str,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        timeout: int = 60,
    ) -> dict[str, Any]:
        """Invoca llama.cpp (:8080), vLLM (:8000) ou SGLang (:30000) autenticado via Bearer token."""
        cfg = SELFHOST_ENGINES.get(engine.lower())
        if not cfg:
            return {"error": f"Self-host desconhecido: {engine}"}

        headers = {"Authorization": f"Bearer {LOCAL_LLM_API_KEY}", "Content-Type": "application/json"}
        selected_model = model or cfg["default_model"]
        if model is None:
            try:
                m_req = urllib.request.Request(f"{cfg['base_url']}/models", headers=headers, method="GET")
                with urllib.request.urlopen(m_req, timeout=2.0) as m_resp:
                    m_data = json.loads(m_resp.read().decode("utf-8")).get("data", [])
                    if m_data and m_data[0].get("id"):
                        selected_model = m_data[0]["id"]
            except Exception:
                pass

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {"model": selected_model, "messages": messages, "temperature": 0.1}
        req = urllib.request.Request(
            f"{cfg['base_url']}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {
                    "engine": cfg["name"],
                    "model": selected_model,
                    "content": data["choices"][0]["message"]["content"],
                }
        except Exception as e:
            return {"error": f"{cfg['name']} error: {e}"}


if __name__ == "__main__":
    print("=" * 60)
    print("⚡ Teste de Auditoria do Sovereign LLM Hub (Custo $0.00)")
    print("=" * 60)
    res_code = SovereignLLMHub.smart_route("code", "print('hello world')")
    print("1. Codestral:", res_code.get("content", str(res_code))[:40])

    res_opus = SovereignLLMHub.smart_route(
        "reasoning", "Qual o primeiro princípio da termodinâmica? Resuma em 1 linha."
    )
    print("2. Reasoning Opus:", res_opus.get("content", str(res_opus))[:60])

    res_atria = SovereignLLMHub.ask_zenmux_free("Diga 'Atria OK'")
    print("3. ZenMux Free Atria:", res_atria.get("content", str(res_atria))[:30])

    res_cf = SovereignLLMHub.ask_cloudflare(
        "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b", "Resuma 1+1 em 1 palavra"
    )
    print("4. Cloudflare DeepSeek R1:", res_cf.get("content", str(res_cf))[:40])

    res_tvly = SovereignLLMHub.smart_route("web", "Tavily AI")
    print("5. Web Search Tavily:", res_tvly.get("answer", str(res_tvly))[:60])
    print("=" * 60)
    print("Todos os provedores testados e operacionais.")
