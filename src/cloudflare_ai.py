#!/usr/bin/env python3
"""
⚡ Cloudflare Workers AI Python Client
Free Tier: 10,000 Neurons/dia (~100k-500k tokens dependendo do modelo).
Modelos Ativos Verificados: Llama 3.3 70B, DeepSeek R1 32B, Llama 3.2 3B, BGE Embeddings.
"""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


def _load_env_val(key: str, default: str = "") -> str:
    if os.environ.get(key):
        return os.environ[key]
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if env_file.exists():
        for raw in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() == key:
                    return v.strip().strip('"').strip("'")
    return default


DEFAULT_ACCOUNT_ID = _load_env_val("CLOUDFLARE_ACCOUNT_ID", "58b6fc72dfa3a2056aa772f81e31f871")
DEFAULT_API_TOKEN = _load_env_val("CLOUDFLARE_API_TOKEN", "")

# Modelos 100% Free Tier Verificados (10.000 Neurons/dia = $0.00)
MODELS = {
    "llama3.3": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    "llama4-scout": "@cf/meta/llama-4-scout-17b-16e-instruct",
    "deepseek-r1": "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
    "qwen3.8": "@cf/qwen/qwen3.8-27b",
    "qwen-coder": "@cf/qwen/qwen2.5-coder-32b-instruct",
    "gpt-oss-120b": "@cf/openai/gpt-oss-120b",
    "llama3.2": "@cf/meta/llama-3.2-3b-instruct",
    "llama3.1": "@cf/meta/llama-3.1-8b-instruct",
    "embeddings": "@cf/baai/bge-large-en-v1.5",
    "embeddings-m3": "@cf/baai/bge-m3",
}


class CloudflareAI:
    def __init__(self, account_id: str | None = None, api_token: str | None = None):
        self.account_id = account_id or DEFAULT_ACCOUNT_ID
        self.api_token = api_token or DEFAULT_API_TOKEN
        self.base_url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run"

    def chat(
        self, prompt: str, model_alias: str = "deepseek-r1", system_prompt: str | None = None
    ) -> dict:
        model_name = MODELS.get(model_alias, model_alias)
        if "gpt-oss" in model_name:
            body_dict = {"input": f"{system_prompt}\n\n{prompt}" if system_prompt else prompt}
        else:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            body_dict = {"messages": messages}

        headers = {"Authorization": f"Bearer {self.api_token}", "Content-Type": "application/json"}

        req = urllib.request.Request(
            f"{self.base_url}/{model_name}",
            data=json.dumps(body_dict).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                result = data.get("result", {})
                resp_text = result.get("response", "") or result.get("output_text", "")
                if not resp_text and "choices" in result:
                    resp_text = result["choices"][0].get("message", {}).get("content", "")
                if not resp_text and "output" in result:
                    for item in result["output"]:
                        if item.get("type") == "message":
                            for part in item.get("content", []):
                                if part.get("text"):
                                    resp_text += part["text"]
                return {"success": True, "model": model_name, "response": resp_text}
        except urllib.error.HTTPError as e:
            return {
                "success": False,
                "status": e.code,
                "error": e.read().decode("utf-8", errors="ignore"),
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def embed(self, texts: list) -> dict:
        headers = {"Authorization": f"Bearer {self.api_token}", "Content-Type": "application/json"}
        req = urllib.request.Request(
            f"{self.base_url}/@cf/baai/bge-large-en-v1.5",
            data=json.dumps({"text": texts}).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {"success": True, "data": data.get("result", {}).get("data", [])}
        except Exception as e:
            return {"success": False, "error": str(e)}


if __name__ == "__main__":
    cf = CloudflareAI()
    print("Testing DeepSeek R1 on Cloudflare:")
    res = cf.chat("O que é um agente autônomo em poucas palavras?", model_alias="deepseek-r1")
    print(res.get("response", res)[:300])
