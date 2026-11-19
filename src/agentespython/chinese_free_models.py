"""
agentespython.chinese_free_models
=================================
Catálogo auditado e cliente assíncrono de 53 modelos chineses abertos ($0.00)
em 6 provedores autenticados (ModelScope, Cloudflare Workers AI, Chinese Vault
:8124, ZenMux, OpenRouter :free e Groq), validados pelo Coronel Auditor.
"""

from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import Any

import httpx
from dotenv import dotenv_values

from agentespython.coronel_orchestrator import CoronelAuditor

HUB_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = HUB_ROOT / ".env"

CN_MODEL_REGEX = re.compile(
    r"(qwen|deepseek|glm|chatglm|z-ai|zhipu|kimi|moonshot|minimax|ernie|baidu|yi-|01-ai|"
    r"baichuan|stepfun|hunyuan|tencent|mimo|xiaomi|internlm|doubao|seed|xingchen|bge-m3|wan-ai)",
    re.I,
)

CHINESE_FREE_CATALOG: dict[str, tuple[str, ...]] = {
    "modelscope": (
        "MiniMax/MiniMax-M1-80k",
        "MiniMax/MiniMax-M3",
        "MusePublic/Qwen-Image-Edit",
        "PaddlePaddle/ERNIE-4.5-0.3B-PT",
        "PaddlePaddle/ERNIE-4.5-21B-A3B-PT",
        "PaddlePaddle/ERNIE-4.5-300B-A47B-PT",
        "PaddlePaddle/ERNIE-4.5-VL-28B-A3B-PT",
        "Qwen/Qwen-Image-Edit",
        "Qwen/Qwen3.5-122B-A10B",
        "Qwen/Qwen3.5-27B",
        "Qwen/Qwen3.5-35B-A3B",
        "Qwen/Qwen3.5-397B-A17B",
        "Qwen/Qwen3.8-27B",
        "Qwen/Qwen3.8-Flash-Next",
        "XGenerationLab/XiYanSQL-QwenCoder-32B-2412",
        "XGenerationLab/XiYanSQL-QwenCoder-32B-2504",
        "ZhipuAI/GLM-4.7-Flash",
        "ZhipuAI/GLM-5.2",
        "deepseek-ai/DeepSeek-V4-Flash-0731",
        "deepseek-ai/DeepSeek-V4-Pro",
        "deepseek-ai/DeepSeek-V4-Pro-0813",
        "deepseek-ai/DeepSeek-V4.1-Flash",
        "deepseek-ai/DeepSeek-V4.1-Flash-1017",
        "moonshotai/Kimi-K3.1-Pro",
        "stepfun-ai/Step-3.5-Flash",
        "stepfun-ai/Step-3.7-Flash",
        "stepfun-ai/Step-5-Preview",
    ),
    "cloudflare": (
        "@cf/baai/bge-m3",
        "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
        "@cf/deepseek-ai/deepseek-v4-flash-0731",
        "@cf/deepseek-ai/deepseek-v4-pro-0813",
        "@cf/deepseek-ai/deepseek-v4.1-flash-1017",
        "@cf/moonshotai/kimi-k2.6",
        "@cf/moonshotai/kimi-k2.7-code",
        "@cf/qwen/qwen2.5-coder-32b-instruct",
        "@cf/qwen/qwen3-30b-a3b-fp8",
        "@cf/qwen/qwen3-embedding-0.6b",
        "@cf/qwen/qwen3.8-27b",
        "@cf/qwen/qwq-32b",
        "@cf/zai-org/glm-4.7-flash",
        "@cf/zai-org/glm-5.2",
        "@cf/zai-org/glm-5.3",
        "@cf/zai-org/glm-5.3-flash",
    ),
    "chinese_vault": (
        "deepseek-r1-distill-qwen-32b",
        "deepseek-v3-moe",
        "glm-4-flash",
        "qwen-2.5-coder-32b",
        "qwen-3.8-27b",
        "yi-1.5-34b",
    ),
    "zenmux": (
        "z-ai/glm-4.6v-flash-free",
        "z-ai/glm-4.7-flash-free",
    ),
    "openrouter": (
        "baidu/ernie-5.5-flash-preview:free",
    ),
    "groq": (
        "qwen/qwen3.8-27b",
    ),
}


class ChineseFreeMesh:
    """Descoberta ao vivo e inferência $0.00 em modelos chineses abertos com gate do Coronel Auditor."""

    def __init__(self, env_path: Path = ENV_PATH) -> None:
        self.env = dotenv_values(env_path) if env_path.exists() else {}
        self.coronel = CoronelAuditor()

    async def discover_live(self) -> dict[str, list[str]]:
        """Consulta os endpoints /models dos 6 provedores e filtra modelos chineses $0.00."""
        cf_acc = self.env.get("CLOUDFLARE_ACCOUNT_ID") or ""
        sources = [
            ("modelscope", "https://api-inference.modelscope.cn/v1/models", self.env.get("MODELSCOPE_API_TOKEN") or ""),
            ("zenmux", "https://zenmux.ai/api/v1/models", self.env.get("ZENMUX_API_KEY") or ""),
            ("openrouter", "https://openrouter.ai/api/v1/models", self.env.get("OPENROUTER_API_KEY") or ""),
            ("groq", "https://api.groq.com/openai/v1/models", self.env.get("GROQ_API_KEY") or ""),
            (
                "cloudflare",
                f"https://api.cloudflare.com/client/v4/accounts/{cf_acc}/ai/models/search?per_page=100",
                self.env.get("CLOUDFLARE_API_TOKEN") or "",
            ),
            ("chinese_vault", "http://127.0.0.1:8124/v1/models", ""),
        ]

        async def _get(client: httpx.AsyncClient, name: str, url: str, token: str) -> tuple[str, list[str]]:
            headers = {"Authorization": f"Bearer {token}"} if token else {}
            try:
                resp = await client.get(url, headers=headers)
                if resp.status_code != 200:
                    return name, []
                data = resp.json()
                raw = (
                    [str(m.get("name", "")) for m in data.get("result", [])]
                    if name == "cloudflare"
                    else [str(m.get("id", "")) for m in data.get("data", [])]
                )
                filtered = [
                    mid
                    for mid in raw
                    if CN_MODEL_REGEX.search(mid)
                    and (name != "openrouter" or mid.endswith(":free"))
                    and (name != "zenmux" or "free" in mid.lower())
                ]
                return name, sorted(filtered)
            except Exception:
                return name, []

        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            pairs = await asyncio.gather(*(_get(client, n, u, t) for n, u, t in sources))
        return dict(pairs)

    async def ask_groq_qwen(self, prompt: str, verify_ast: bool = False) -> dict[str, Any]:
        """Executa inferência gratuita no Qwen 3.8 27B via Groq LPU com auditoria do Coronel."""
        key = self.env.get("GROQ_API_KEY") or ""
        if not key:
            return {"ok": False, "error": "GROQ_API_KEY missing"}
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={
                    "model": "qwen/qwen3.8-27b",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                },
            )
            if resp.status_code != 200:
                return {"ok": False, "status": resp.status_code, "error": resp.text[:200]}
            content = resp.json()["choices"][0]["message"]["content"]
        if verify_ast:
            code = self.coronel.extract_python_code(content)
            ast_ok, ast_err = self.coronel.check_ast(code)
            ruff_ok, ruff_err = self.coronel.check_ruff_lint(code) if ast_ok else (False, ast_err)
            return {
                "ok": ast_ok and ruff_ok,
                "model": "qwen/qwen3.8-27b",
                "provider": "groq",
                "ast_valid": ast_ok,
                "ruff_valid": ruff_ok,
                "error": ruff_err or ast_err,
                "content": code,
            }
        return {"ok": True, "model": "qwen/qwen3.8-27b", "provider": "groq", "content": content}

