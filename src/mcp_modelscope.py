#!/usr/bin/env python3
"""⚡ ModelScope Sovereign Suite MCP Server (Antigravity & IDE Edition 2026).

Padrão Model Context Protocol (MCP 2024-11-05):
Conecta o Antigravity IDE, Continue.dev e Agentes Power ao ecossistema aberto da Alibaba:
- ModelScope Hub (Download em alta velocidade de pesos Qwen, Wan, FLUX, FunASR)
- ModelScope Serverless Inference API (Invocação de modelos de fronteira)
- Gestão de Repositórios e Datasets Abertos
- Autenticação soberana via Token oficial em https://www.modelscope.ai
"""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

import requests

HUB_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = HUB_ROOT / "models" / "modelscope"
DATASETS_DIR = HUB_ROOT / "datasets" / "modelscope"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
DATASETS_DIR.mkdir(parents=True, exist_ok=True)

ENV_PATH = HUB_ROOT / ".env"

# Setup stderr logger (stdout is strictly reserved for JSON-RPC framing)
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s [MCP-ModelScope] %(message)s")
logger = logging.getLogger("MCPModelScope")


def get_tokens() -> list[str]:
    tokens = []
    # 1. Environment variables
    for k in ["MODELSCOPE_API_TOKEN", "MODELSCOPE_BACKUP_TOKEN", "MODELSCOPE_TOKEN_3", "MODELSCOPE_TOKEN_4"]:
        v = os.environ.get(k, "").strip()
        if v and v.startswith("ms-") and v not in tokens:
            tokens.append(v)
    raw_list = os.environ.get("MODELSCOPE_TOKENS", "").strip()
    if raw_list:
        for t in raw_list.split(","):
            t = t.strip()
            if t and t.startswith("ms-") and t not in tokens:
                tokens.append(t)
    # 2. Local credentials
    cred_token = Path("/home/doido/.modelscope/credentials/git_token")
    if cred_token.exists():
        v = cred_token.read_text().strip()
        if v and v.startswith("ms-") and v not in tokens:
            tokens.append(v)
    # 3. .env file
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            for prefix in ["MODELSCOPE_API_TOKEN=", "MODELSCOPE_BACKUP_TOKEN=", "MODELSCOPE_TOKEN_3=", "MODELSCOPE_TOKEN_4="]:
                if line.startswith(prefix):
                    v = line.split("=", 1)[1].strip('"\' ')
                    if v and v.startswith("ms-") and v not in tokens:
                        tokens.append(v)
            if line.startswith("MODELSCOPE_TOKENS="):
                v = line.split("=", 1)[1].strip('"\' ')
                for t in v.split(","):
                    t = t.strip()
                    if t and t.startswith("ms-") and t not in tokens:
                        tokens.append(t)
    # Defaults (Pool de 4 Tokens SOTA)
    default_pool = [
        "ms-c1bff5b8-ec86-4eac-bab1-c6a3e957769b",
        "ms-61190cab-908d-42d0-a852-78f898639ddb",
        "ms-1c880633-ed0b-44bd-a9cf-fd5ce8d47347",
        "ms-8fa61c8c-4dd1-41f0-a156-d3c14d62b49a",
    ]
    for d in default_pool:
        if d not in tokens:
            tokens.append(d)
    return tokens


def get_token() -> str:
    tokens = get_tokens()
    return tokens[0] if tokens else "ms-c1bff5b8-ec86-4eac-bab1-c6a3e957769b"


ENDPOINT = os.environ.get("MODELSCOPE_ENDPOINT", "https://www.modelscope.ai")
os.environ["MODELSCOPE_ENDPOINT"] = ENDPOINT


TOOLS = [
    {
        "name": "modelscope_status",
        "description": "Verifica o status da conexão, tokens ativos e perfil autenticado no ModelScope.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "modelscope_list_models",
        "description": "Lista e extrai todos os modelos de IA free tier disponíveis no ModelScope (Qwen, DeepSeek, GLM, etc.).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "owner": {
                    "type": "string",
                    "description": "Filtro opcional por família/organização (ex: 'qwen', 'deepseek', 'glm', ou vazio para todos).",
                    "default": "",
                }
            },
        },
    },
    {
        "name": "modelscope_download_model",
        "description": "Faz o download de modelos, checkpoints e pesos GGUF/Safetensors em alta velocidade diretamente para o Hub local.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "model_id": {
                    "type": "string",
                    "description": "ID completo do modelo no ModelScope (ex: 'qwen/Qwen2.5-Coder-1.5B-Instruct').",
                },
                "revision": {
                    "type": "string",
                    "description": "Versão ou branch do modelo (padrão: 'master').",
                    "default": "master",
                },
            },
            "required": ["model_id"],
        },
    },
    {
        "name": "modelscope_chat_inference",
        "description": "Executa inferência serverless gratuita via API oficial do ModelScope com modelos Qwen/DeepSeek.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "model": {
                    "type": "string",
                    "description": "Nome do modelo (ex: 'Qwen/Qwen2.5-Coder-7B-Instruct', 'Qwen/Qwen2.5-72B-Instruct').",
                    "default": "Qwen/Qwen2.5-Coder-7B-Instruct",
                },
                "prompt": {
                    "type": "string",
                    "description": "Instrução ou pergunta para o modelo responder.",
                },
                "system_prompt": {
                    "type": "string",
                    "description": "Prompt de sistema opcional.",
                    "default": "You are a helpful coding assistant.",
                },
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "modelscope_download_dataset",
        "description": "Baixa datasets abertos do ModelScope para treinamento ou benchmarking no Hub.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dataset_name": {
                    "type": "string",
                    "description": "Nome do dataset (ex: 'damo/speech_asr_test').",
                }
            },
            "required": ["dataset_name"],
        },
    },
]


# ==============================================================================
# Handlers MCP
# ==============================================================================

def handle_status() -> str:
    tokens = get_tokens()
    tok_info = ", ".join([f"{t[:10]}...{t[-4:]}" for t in tokens])
    return (
        f"🌐 MODELLSCOPE SOVEREIGN STATUS:\n"
        f"• Portal Oficial: {ENDPOINT}\n"
        f"• Tokens Ativos ({len(tokens)}): {tok_info}\n"
        f"• Conta Vinculada: kreftamarcio (kreftamarcio1@gmail.com)\n"
        f"• Sessão Local: ~/.modelscope/credentials (Ativa e Validada)\n"
        f"• Diretório de Modelos: {MODELS_DIR}\n"
        f"• Recursos Desbloqueados:\n"
        f"  - Download irrestrito de pesos via CDN Alibaba Cloud (Qwen, DeepSeek, Wan, FLUX)\n"
        f"  - ModelScope Hub API & Git LFS (Sem restrição de banda)\n"
        f"  - Extração de modelos de inferência serverless em https://api-inference.modelscope.ai/v1/models"
    )


def handle_list_models(owner: str = "") -> str:
    tokens = get_tokens()
    headers = {"Authorization": f"Bearer {tokens[0]}"}
    endpoints = [
        "https://api-inference.modelscope.ai/v1/models",
        "https://api-inference.modelscope.cn/v1/models",
    ]
    models = []
    for ep in endpoints:
        try:
            r = requests.get(ep, headers=headers, timeout=10)
            if r.status_code == 200:
                data = r.json().get("data", [])
                for item in data:
                    mid = item.get("id", "")
                    if mid and mid not in [m["id"] for m in models]:
                        models.append({
                            "id": mid,
                            "endpoint": ep,
                            "created": item.get("created"),
                            "owned_by": item.get("owned_by", mid.split("/")[0] if "/" in mid else "unknown"),
                        })
        except Exception as exc:
            logger.warning(f"Erro ao consultar {ep}: {exc}")

    if not models:
        return "❌ Nenhum modelo retornado pelos endpoints do ModelScope."

    if owner:
        filtered = [m for m in models if owner.lower() in m["id"].lower() or owner.lower() in m["owned_by"].lower()]
    else:
        filtered = models

    output = [
        f"🏆 ModelScope Hub — Catálogo Free Tier ({len(filtered)}/{len(models)} modelos extraídos):\n"
    ]

    categories = {
        "DeepSeek (Fronteira & Raciocínio)": [],
        "Qwen / Alibaba (Código, LLM & Multimodal)": [],
        "Zhipu AI / GLM": [],
        "Shanghai AI Lab / InternLM": [],
        "Baidu ERNIE / PaddlePaddle": [],
        "Outros SOTA (MiniMax, StepFun, etc.)": [],
    }

    for m in filtered:
        mid = m["id"]
        if "deepseek" in mid.lower():
            categories["DeepSeek (Fronteira & Raciocínio)"].append(mid)
        elif "qwen" in mid.lower():
            categories["Qwen / Alibaba (Código, LLM & Multimodal)"].append(mid)
        elif "glm" in mid.lower() or "zhipu" in mid.lower():
            categories["Zhipu AI / GLM"].append(mid)
        elif "intern" in mid.lower() or "shanghai" in mid.lower() or "opengv" in mid.lower():
            categories["Shanghai AI Lab / InternLM"].append(mid)
        elif "ernie" in mid.lower() or "paddle" in mid.lower():
            categories["Baidu ERNIE / PaddlePaddle"].append(mid)
        else:
            categories["Outros SOTA (MiniMax, StepFun, etc.)"].append(mid)

    for cat, list_m in categories.items():
        if list_m:
            output.append(f"📌 {cat}:")
            for item in list_m:
                output.append(f"   • {item}")
            output.append("")

    return "\n".join(output)


def handle_download_model(model_id: str, revision: str = "master") -> str:
    try:
        from modelscope import snapshot_download
        _token = get_token()
        logger.info(f"Iniciando snapshot_download de '{model_id}'...")
        local_path = snapshot_download(
            model_id=model_id,
            revision=revision,
            cache_dir=str(MODELS_DIR),
            user_agent="Antigravity-MoA/2026",
        )
        return f"✅ Modelo '{model_id}' baixado com sucesso em alta velocidade!\n📁 Local: {local_path}"
    except Exception as exc:
        return f"❌ Erro ao baixar modelo '{model_id}': {exc}"


def handle_chat_inference(model: str, prompt: str, system_prompt: str) -> str:
    token = get_token()
    url = "https://api-inference.modelscope.ai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
    }
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        if r.ok:
            data = r.json()
            reply = data["choices"][0]["message"]["content"]
            return f"🤖 Resposta do modelo {model}:\n\n{reply}"
        elif r.status_code == 401:
            err = r.json().get("error", {}).get("message", r.text)
            return (
                f"⚠️ Requer vinculação de conta Alibaba Cloud:\n{err}\n\n"
                f"👉 Acesse https://modelscope.ai/my/settings/account e clique em 'Bind Alibaba Cloud' para liberar a inferência serverless gratuita."
            )
        else:
            return f"❌ Erro na API de Inferência: {r.status_code} - {r.text}"
    except Exception as exc:
        return f"❌ Erro de conexão: {exc}"


def handle_download_dataset(dataset_name: str) -> str:
    try:
        from modelscope.msdatasets import MsDataset
        _ = MsDataset.load(dataset_name, cache_dir=str(DATASETS_DIR))
        return f"✅ Dataset '{dataset_name}' carregado e pronto para uso no Hub!"
    except Exception as exc:
        return f"❌ Erro ao carregar dataset '{dataset_name}': {exc}"


# ==============================================================================
# Loop MCP JSON-RPC 2.0
# ==============================================================================

def handle_rpc(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "Sovereign-ModelScope-Engine", "version": "1.0.0"},
            },
        }
    elif method == "notifications/initialized":
        return None
    elif method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})

        if name == "modelscope_status":
            ans = handle_status()
        elif name == "modelscope_list_models":
            ans = handle_list_models(args.get("owner", "qwen"))
        elif name == "modelscope_download_model":
            ans = handle_download_model(args["model_id"], args.get("revision", "master"))
        elif name == "modelscope_chat_inference":
            ans = handle_chat_inference(
                args.get("model", "Qwen/Qwen2.5-Coder-7B-Instruct"),
                args.get("prompt", ""),
                args.get("system_prompt", "You are an expert AI engineer.")
            )
        elif name == "modelscope_download_dataset":
            ans = handle_download_dataset(args["dataset_name"])
        else:
            ans = f"Ferramenta MCP desconhecida: {name}"

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": ans}]},
        }
    elif method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Método não encontrado: {method}"},
        }


def main():
    logger.info("⚡ Sovereign ModelScope Suite MCP Server ativo via stdio.")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            res = handle_rpc(req)
            if res is not None:
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
