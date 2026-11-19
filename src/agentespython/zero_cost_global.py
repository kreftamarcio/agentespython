"""
agentespython.zero_cost_global
==============================
Catálogo unificado e roteador $0.00 das melhores IAs do mundo em Python,
incluindo todos os modelos Claude (Opus, Sonnet, Haiku e Fable 5 / 5.1) via
GitLens Pro Edu + ClickUp Brain, além de OpenRouter :free, Groq, Gemini Pool,
ZenMux Free, ModelScope e Cloudflare Workers AI.
"""

from __future__ import annotations

import asyncio
import base64
from pathlib import Path
from typing import Any

import httpx
from dotenv import dotenv_values

from agentespython.chinese_free_models import CHINESE_FREE_CATALOG
from agentespython.coronel_orchestrator import CoronelAuditor
from agentespython.models import GitLensModels
from clickup_mcp_omni_llm import ClickUpMCPOmniClient
from gitlens_ai_client import GitLensAIClient
from perplexity_computer_client import PerplexityComputerClient

HUB_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = HUB_ROOT / ".env"

CLAUDE_FABLE_MODELS: tuple[str, ...] = (
    "pplx_asi_fable_5",
    GitLensModels.CLAUDE_FABLE_5_1.value,
    GitLensModels.CLAUDE_FABLE_5.value,
)

PERPLEXITY_MCP_MODELS: tuple[str, ...] = (
    "pplx_asi_fable_5",
    "pplx_asi_opus",
    "pplx_asi_opus_fast",
    "pplx_asi_sonnet",
    "pplx_asi_astra",
    "pplx_asi_astra_fast",
    "pplx_asi_astra_ultrafast",
    "pplx_asi_gpt_6_1_sol",
    "pplx_asi_gpt_6_1_sol_fast",
    "pplx_asi_gpt_6_1_sol_ultrafast",
    "pplx_asi_gemini_4_carbon",
    "pplx_asi_glm",
    "pplx_asi_glm_5_3",
    "pplx_asi_kimi_k3",
    "pplx_asi_grok",
    "pplx_asi_deepseek_v4_pro",
)

CLAUDE_ZERO_COST_MODELS: tuple[str, ...] = (
    # Perplexity Computer MCP OAuth (Claude Fable 5.2, Opus 5.5, Sonnet 5.5)
    "pplx_asi_fable_5",
    "pplx_asi_opus",
    "pplx_asi_opus_fast",
    "pplx_asi_sonnet",
    # GitLens Pro Edu (12 modelos Claude incluindo Fable 5 & 5.1)
    GitLensModels.CLAUDE_FABLE_5_1.value,
    GitLensModels.CLAUDE_FABLE_5.value,
    GitLensModels.CLAUDE_OPUS_5_5.value,
    GitLensModels.CLAUDE_SONNET_5_5.value,
    GitLensModels.CLAUDE_HAIKU_5_5.value,
    GitLensModels.CLAUDE_OPUS_5.value,
    GitLensModels.CLAUDE_OPUS_4_8.value,
    GitLensModels.CLAUDE_OPUS_4_7.value,
    GitLensModels.CLAUDE_SONNET_5.value,
    GitLensModels.CLAUDE_SONNET_4_6.value,
    GitLensModels.CLAUDE_SONNET_4_5.value,
    GitLensModels.CLAUDE_HAIKU_4_5.value,
    # ClickUp Brain Proxy :8123 / Hosted MCP (6 modelos Claude)
    "clickup-brain-opus",
    "clickup-brain-sonnet",
    "clickup-brain-haiku",
    "claude-3-5-sonnet-20241022",
    "claude-3-7-sonnet-20250219",
    "claude-3-opus-20240229",
)

GEMINI_ARGON_ZERO_COST_MODELS: tuple[str, ...] = (
    "gemini-4-argon",
    "gemini-4-carbon",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-pro-preview",
    "gemini-3.1-pro-preview-customtools",
    "gemini-3.1-flash-lite-preview",
    "gemini-3-flash-preview",
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-omni-1.2-flash",
    "gemini-omni-1.1-flash",
    "gemma-4-31b-it",
    "gemma-4-26b-a4b-it",
)

CODEX_GPT_ZERO_COST_MODELS: tuple[str, ...] = (
    # Groq & Cloudflare $0.00 OpenAI GPT-OSS
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-safeguard-20b",
    "@cf/openai/gpt-oss-120b",
    "@cf/openai/gpt-oss-20b",
    # GitLens Edu Pro GPT-5/6 (13 modelos)
    "openai:gpt-6.1-sol",
    "openai:gpt-6-astra",
    "openai:gpt-6-luna",
    "openai:gpt-6-sol",
    "openai:gpt-5.6-luna",
    "openai:gpt-5.6-sol",
    "openai:gpt-5.6-terra",
    "openai:gpt-5.5",
    "openai:gpt-5.4",
    "openai:gpt-5.4-mini",
    "openai:gpt-5.4-nano",
    "openai:gpt-5-mini",
    "openai:gpt-5-nano",
    # ClickUp Brain GPT/o-series
    "clickup-brain-o1",
    "clickup-brain-o3-mini",
    "clickup-brain-gpt-4o",
    "clickup-brain-gpt-4o-mini",
    "clickup-brain-gpt-4-turbo",
)

DEEPSEEK_ZERO_COST_MODELS: tuple[str, ...] = (
    "deepseek-ai/DeepSeek-V4.1-Flash",
    "deepseek-ai/DeepSeek-V4.1-Flash-1017",
    "deepseek-ai/DeepSeek-V4-Pro",
    "deepseek-ai/DeepSeek-V4-Pro-0813",
    "deepseek-ai/DeepSeek-V4-Flash-0731",
    "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
    "@cf/deepseek-ai/deepseek-v4.1-flash-1017",
    "@cf/deepseek-ai/deepseek-v4-pro-0813",
    "@cf/deepseek-ai/deepseek-v4-flash-0731",
    "deepseek-r1-distill-qwen-32b",
    "deepseek-v3-moe",
)

GROK_ZERO_COST_MODELS: tuple[str, ...] = (
    # Perplexity Computer MCP OAuth ($0.00)
    "pplx_asi_grok",
    # Chinese Vault :8124 ($0.00 local proxy)
    "x-ai/grok-4.7",
    "x-ai/grok-4.5",
)

KIMI_ZERO_COST_MODELS: tuple[str, ...] = (
    "pplx_asi_kimi_k3",
    "moonshotai/Kimi-K3.1-Pro",
    "@cf/moonshotai/kimi-k2.6",
    "@cf/moonshotai/kimi-k2.7-code",
)

NVIDIA_ZERO_COST_MODELS: tuple[str, ...] = (
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3.5-lightning:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "nvidia/Qwen3.6-35B-A3B-NVFP4",
    "nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16",
    "nvidia/Gemma-4-26B-A4B-NVFP4",
)

ZAI_ZERO_COST_MODELS: tuple[str, ...] = (
    "z-ai/glm-4.7-flash-free",
    "z-ai/glm-4.6v-flash-free",
    "pplx_asi_glm_5_3",
    "@cf/zai-org/glm-5.3",
    "@cf/zai-org/glm-5.3-flash",
    "@cf/zai-org/glm-5.2",
    "@cf/zai-org/glm-4.7-flash",
    "zai-org/GLM-5.3-Flash",
    "zai-org/GLM-5.3",
    "zai-org/GLM-5",
    "zai-org/GLM-4.7-Flash",
    "ZhipuAI/GLM-5.2",
    "ZhipuAI/GLM-4.7-Flash",
)

XIAOMI_MIMO_MODELS: tuple[str, ...] = (
    "XiaomiMiMo/MiMo-V2.6-Pro-RL",
    "XiaomiMiMo/MiMo-V2.6-Flash-RL",
    "XiaomiMiMo/MiMo-V2.5",
    "XiaomiMiMo/MiMo-V2.6-Pro-MOPD",
    "XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B",
    "XiaomiMiMo/MiMo-7B-RL",
)

HUGGINGFACE_WARM_TOP_MODELS: tuple[str, ...] = (
    "Qwen/Qwen3-32B",
    "Qwen/Qwen3-14B",
    "Qwen/Qwen3-8B",
    "deepseek-ai/DeepSeek-V4-Flash-0731",
    "deepseek-ai/DeepSeek-V3.2",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "meta-llama/Llama-3.1-8B-Instruct",
)

ZERO_COST_WORLD_CATALOG: dict[str, tuple[str, ...]] = {
    "perplexity_max_mcp": PERPLEXITY_MCP_MODELS,
    "claude_zero_cost": CLAUDE_ZERO_COST_MODELS,
    "grok_zero_cost": GROK_ZERO_COST_MODELS,
    "kimi_zero_cost": KIMI_ZERO_COST_MODELS,
    "nvidia_zero_cost": NVIDIA_ZERO_COST_MODELS,
    "zai_glm_zero_cost": ZAI_ZERO_COST_MODELS,
    "xiaomi_mimo_hf": XIAOMI_MIMO_MODELS,
    "huggingface_warm_top": HUGGINGFACE_WARM_TOP_MODELS,
    "gemini_argon_free_pool": GEMINI_ARGON_ZERO_COST_MODELS,
    "codex_gpt_zero_cost": CODEX_GPT_ZERO_COST_MODELS,
    "deepseek_zero_cost": DEEPSEEK_ZERO_COST_MODELS,
    "gitlens_all_free_edu": tuple(m.value for m in GitLensModels),
    "openrouter_free": (
        "nvidia/nemotron-3-ultra-550b-a55b:free",
        "nvidia/nemotron-3.5-super-vl:free",
        "nvidia/nemotron-3.5-lightning:free",
        "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
        "google/gemma-4-31b-it:free",
        "google/gemma-4-26b-a4b-it:free",
        "cohere/north-mini-code:free",
        "baidu/ernie-5.5-flash-preview:free",
        "thinkingmachines/inkling-2-small:free",
        "recursive/flint-v1.0:free",
        "dots-studio/dots-3-note-preview:free",
        "liquid/lfm-3-1.7b:free",
        "liquid/lfm-2.5-2.6b:free",
    ),
    "groq_free": (
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "openai/gpt-oss-safeguard-20b",
        "qwen/qwen3.8-27b",
        "whisper-large-v3-turbo",
    ),
    "zenmux_free": CHINESE_FREE_CATALOG["zenmux"],
    "modelscope_free": CHINESE_FREE_CATALOG["modelscope"],
    "cloudflare_free": CHINESE_FREE_CATALOG["cloudflare"],
    "chinese_vault_local": CHINESE_FREE_CATALOG["chinese_vault"],
}


class ZeroCostWorldMesh:
    """Roteador $0.00 unificado para Claude (Fable/Opus/Sonnet/Haiku) e SOTA globais."""

    def __init__(self, env_path: Path = ENV_PATH) -> None:
        self.env = dotenv_values(env_path) if env_path.exists() else {}
        self.coronel = CoronelAuditor()
        self.clickup = ClickUpMCPOmniClient()

    @staticmethod
    def list_claude_and_fable() -> dict[str, tuple[str, ...]]:
        return {
            "fable": CLAUDE_FABLE_MODELS,
            "all_claude_zero_cost": CLAUDE_ZERO_COST_MODELS,
        }

    @staticmethod
    def summary_counts() -> dict[str, int]:
        return {k: len(v) for k, v in ZERO_COST_WORLD_CATALOG.items()}

    async def list_kaggle_models(self, page_size: int = 10) -> list[str]:
        """Lista modelos reais da conta Kaggle autenticada."""
        u, k = self.env.get("KAGGLE_USER") or "", self.env.get("KAGGLE_KEY") or ""
        if not (u and k):
            return []
        b64 = base64.b64encode(f"{u}:{k}".encode()).decode()
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            r = await client.get(
                f"https://www.kaggle.com/api/v1/models/list?pageSize={page_size}",
                headers={"Authorization": f"Basic {b64}"},
            )
            if r.status_code != 200:
                return []
            return [str(m.get("ref", "")) for m in r.json().get("models", []) if m.get("ref")]

    async def list_perplexity_max_models(self) -> dict[str, Any]:
        """Consulta ao vivo todos os modelos e modos autenticados no Perplexity Computer MCP."""
        client = PerplexityComputerClient()
        return await asyncio.to_thread(client.list_models)

    async def ask_perplexity_max(
        self,
        prompt: str,
        model: str = "pplx_asi_opus",
        mode: str = "standard",
        effort: str = "high",
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Executa Perplexity Computer MCP (Claude Fable 5.2, Opus 5.5, GPT-6 Astra, etc.)."""
        client = PerplexityComputerClient()
        res = await asyncio.to_thread(
            client.execute_task,
            prompt,
            mode=mode,
            model=model,
            effort=effort,
        )
        if not res.success:
            return {"ok": False, "provider": "perplexity_mcp", "model": model, "error": res.error}
        code = self.coronel.extract_python_code(res.text)
        if verify_ast:
            ast_ok, ast_err = self.coronel.check_ast(code)
            ruff_ok, ruff_err = self.coronel.check_ruff_lint(code) if ast_ok else (False, ast_err)
            return {
                "ok": ast_ok and ruff_ok,
                "provider": "perplexity_mcp",
                "model": model,
                "mode": mode,
                "latency_ms": res.latency_ms,
                "ast_valid": ast_ok,
                "ruff_valid": ruff_ok,
                "error": ruff_err or ast_err,
                "content": code,
            }
        return {
            "ok": True,
            "provider": "perplexity_mcp",
            "model": model,
            "mode": mode,
            "latency_ms": res.latency_ms,
            "content": res.text,
        }

    async def select_gitlens_claude_model(
        self,
        model: str = GitLensModels.CLAUDE_FABLE_5_1.value,
    ) -> dict[str, Any]:
        """Seleciona modelo Claude/Fable ($0.00 via GitLens Edu Pro) e retorna quota ativa."""
        client = GitLensAIClient()
        ok = await asyncio.to_thread(client.set_active_model, model)
        quota = await asyncio.to_thread(client.get_quota)
        return {"provider": "gitlens_edu_pro", "model": model, "selected": ok, "quota": quota}

    async def ask_grok_zero_cost(
        self,
        prompt: str,
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Executa Grok 4.7 ($0.00 via Perplexity MCP `pplx_asi_grok`, fallback Vault :8124)."""
        res = await self.ask_perplexity_max(
            prompt=prompt,
            model="pplx_asi_grok",
            mode="standard",
            effort="high",
            verify_ast=verify_ast,
        )
        if res.get("ok"):
            return res

        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.post(
                "http://127.0.0.1:8124/v1/chat/completions",
                json={
                    "model": "x-ai/grok-4.7",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                },
            )
            if r.status_code != 200:
                return {"ok": False, "provider": "grok_zero_cost", "status": r.status_code, "error": r.text[:200]}
            txt = r.json()["choices"][0]["message"]["content"]
        code = self.coronel.extract_python_code(txt)
        if verify_ast:
            ast_ok, ast_err = self.coronel.check_ast(code)
            ruff_ok, ruff_err = self.coronel.check_ruff_lint(code) if ast_ok else (False, ast_err)
            return {
                "ok": ast_ok and ruff_ok,
                "provider": "chinese_vault_8124",
                "model": "x-ai/grok-4.7",
                "ast_valid": ast_ok,
                "ruff_valid": ruff_ok,
                "error": ruff_err or ast_err,
                "content": code,
            }
        return {"ok": True, "provider": "chinese_vault_8124", "model": "x-ai/grok-4.7", "content": txt}

    async def ask_gemini_argon(
        self,
        prompt: str,
        model: str = "gemini-4-argon",
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Executa Gemini 4 Argon / Gemini 3.x na Google AI API com rotação no Key Pool $0.00."""
        keys = [
            v
            for k, v in self.env.items()
            if k.startswith("GEMINI_API_KEY") and v and "," not in v
        ]
        if not keys:
            return {"ok": False, "error": "No GEMINI_API_KEY configured"}
        txt = ""
        last_status = 0
        last_err = ""
        async with httpx.AsyncClient(timeout=20.0) as client:
            for key in keys:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                r = await client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.1},
                    },
                )
                last_status = r.status_code
                if r.status_code == 200:
                    txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    break
                last_err = r.text[:200]
        if not txt:
            return {"ok": False, "status": last_status, "error": last_err}
        code = self.coronel.extract_python_code(txt)
        if verify_ast:
            ast_ok, ast_err = self.coronel.check_ast(code)
            ruff_ok, ruff_err = self.coronel.check_ruff_lint(code) if ast_ok else (False, ast_err)
            return {
                "ok": ast_ok and ruff_ok,
                "provider": "google_gemini_pool",
                "model": model,
                "ast_valid": ast_ok,
                "ruff_valid": ruff_ok,
                "error": ruff_err or ast_err,
                "content": code,
            }
        return {"ok": True, "provider": "google_gemini_pool", "model": model, "content": txt}

    async def ask_groq_gpt_oss(
        self,
        prompt: str,
        model: str = "openai/gpt-oss-120b",
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Executa OpenAI GPT-OSS-120B ($0.00) via Groq LPU com auditoria do Coronel."""
        key = self.env.get("GROQ_API_KEY") or ""
        if not key:
            return {"ok": False, "error": "GROQ_API_KEY missing"}
        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.1},
            )
            if r.status_code != 200:
                return {"ok": False, "status": r.status_code, "error": r.text[:200]}
            txt = r.json()["choices"][0]["message"]["content"]
        code = self.coronel.extract_python_code(txt)
        if verify_ast:
            ast_ok, ast_err = self.coronel.check_ast(code)
            ruff_ok, ruff_err = self.coronel.check_ruff_lint(code) if ast_ok else (False, ast_err)
            return {
                "ok": ast_ok and ruff_ok,
                "provider": "groq_free",
                "model": model,
                "ast_valid": ast_ok,
                "ruff_valid": ruff_ok,
                "error": ruff_err or ast_err,
                "content": code,
            }
        return {"ok": True, "provider": "groq_free", "model": model, "content": txt}

    async def ask_zero_cost_cascade(
        self,
        prompt: str,
        prefer_claude: bool = True,
        verify_ast: bool = False,
    ) -> dict[str, Any]:
        """Cascata $0.00: ClickUp Brain Claude -> OpenRouter :free -> Groq."""
        if prefer_claude:
            cu_res = await self.clickup.ask(
                prompt=prompt,
                model="clickup-brain-sonnet",
                verify_ast=verify_ast,
            )
            if cu_res.get("ok") and (not verify_ast or cu_res.get("ast_valid")):
                return {"provider": "clickup_brain_claude", **cu_res}

        or_key = self.env.get("OPENROUTER_API_KEY") or ""
        if or_key:
            async with httpx.AsyncClient(timeout=15.0) as client:
                r = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {or_key}"},
                    json={
                        "model": "google/gemma-4-31b-it:free",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.1,
                    },
                )
                if r.status_code == 200:
                    txt = r.json()["choices"][0]["message"]["content"]
                    if not verify_ast or self.coronel.check_ast(self.coronel.extract_python_code(txt))[0]:
                        return {
                            "ok": True,
                            "provider": "openrouter_free",
                            "model": "google/gemma-4-31b-it:free",
                            "content": txt,
                        }

        groq_key = self.env.get("GROQ_API_KEY") or ""
        if groq_key:
            async with httpx.AsyncClient(timeout=15.0) as client:
                r = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    json={
                        "model": "qwen/qwen3.8-27b",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.1,
                    },
                )
                if r.status_code == 200:
                    txt = r.json()["choices"][0]["message"]["content"]
                    code = self.coronel.extract_python_code(txt)
                    if not verify_ast or self.coronel.check_ast(code)[0]:
                        return {
                            "ok": True,
                            "provider": "groq_free",
                            "model": "qwen/qwen3.8-27b",
                            "content": code,
                        }

        return {"ok": False, "error": "No $0.00 provider succeeded"}
