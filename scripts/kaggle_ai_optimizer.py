#!/usr/bin/env python3
"""⚡ CLI Soberano do Kaggle AI (Kaggle Models Hub, Multi-Account Quota & Cloud Accelerators)

Gerencia as contas Kaggle simultâneas (120h GPU, 80h TPU, $400 USD Benchmarks),
navega pelos modelos de IA gratuitos do Kaggle Models Hub, executa inferência e
controla instâncias na nuvem.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
VENV_PYTHON = HUB_ROOT / ".venv" / "bin" / "python"
VENV_KAGGLE = HUB_ROOT / ".venv" / "bin" / "kaggle"
KAGGLE_DIR = Path.home() / ".kaggle"
ACCOUNTS_DIR = KAGGLE_DIR / "accounts"
SWITCHER_SCRIPT = HUB_ROOT / "scripts" / "kaggle_auth_switcher.py"

ACCOUNTS = {
    "1": {"username": "devter123456789", "gpu": 30, "tpu": 20, "credits": 100.0},
    "2": {"username": "kreftamarcio", "gpu": 30, "tpu": 20, "credits": 100.0},
    "3": {"username": "marciokreftafontella", "gpu": 30, "tpu": 20, "credits": 100.0},
    "4": {"username": "devtestdevtest", "gpu": 30, "tpu": 20, "credits": 100.0},
}

TOP_FREE_MODELS = [
    ("google/gemma-4", "Gemma 4", "Google DeepMind open LLM construído com tecnologia Gemini"),
    ("google/embeddinggemma-2", "EmbeddingGemma 2", "Modelo multimodal unificado de embeddings 768-dim"),
    ("qwen-lm/qwen-3", "Qwen 3", "Geração mais recente da família Qwen (MoE e denso)"),
    ("qwen-lm/qwen2.5", "Qwen 2.5", "Modelos de 0.5B a 72B para código e raciocínio"),
    ("metaresearch/llama-3.1", "Meta Llama 3.1", "LLM aberto de fronteira da Meta (8B, 70B)"),
    ("deepseek-ai/deepseek-r1", "DeepSeek-R1", "Modelo de raciocínio test-time compute formal"),
    ("mistral-ai/mistral-7b", "Mistral 7B", "Modelo de alta densidade e eficiência"),
]


def get_active_account() -> str:
    kaggle_json = KAGGLE_DIR / "kaggle.json"
    if not kaggle_json.exists():
        return "Nenhuma conta ativa"
    try:
        data = json.loads(kaggle_json.read_text())
        user = data.get("username", "")
        for k, v in ACCOUNTS.items():
            if v["username"] == user:
                return f"Conta {k} ({user})"
        return user
    except Exception:
        return "Desconhecida"


def list_accounts():
    active = get_active_account()
    print("=" * 72)
    print("⚡ POOL SOBERANO DE CONTAS KAGGLE (KAGGLE AI FLEET)")
    print(f"   Status Atual: \033[1;32m{active}\033[0m")
    print("=" * 72)
    tot_gpu = sum(a["gpu"] for a in ACCOUNTS.values())
    tot_tpu = sum(a["tpu"] for a in ACCOUNTS.values())
    tot_cred = sum(a["credits"] for a in ACCOUNTS.values())

    print(f"💎 Capacidade Agregada Total: {tot_gpu}h GPU/sem | {tot_tpu}h TPU/sem | ${tot_cred:.2f} USD")
    print("-" * 72)
    for k, a in sorted(ACCOUNTS.items()):
        is_act = "👉 [ATIVA]" if a["username"] in active else "   [OFFLINE]"
        print(f"{is_act} Conta {k}: {a['username']:22} | {a['gpu']}h GPU Dual-T4 | {a['tpu']}h TPU | ${a['credits']:.2f}")
    print("=" * 72)
    print("Comandos: kaggle-ai switch <1|2|3|4|next>")


def switch_account(target: str):
    if SWITCHER_SCRIPT.exists():
        cmd = [str(VENV_PYTHON) if VENV_PYTHON.exists() else "python3", str(SWITCHER_SCRIPT), target]
        subprocess.run(cmd)
    else:
        print(f"❌ Script {SWITCHER_SCRIPT} não encontrado.")


def list_models(query: str | None = None):
    print("=" * 75)
    print("🤖 KAGGLE MODELS HUB — IAs GRATUITAS DE FRONTEIRA")
    print("=" * 75)
    if not query:
        print("🌟 Modelos Populares em Destaque:")
        for ref, title, desc in TOP_FREE_MODELS:
            print(f"  • \033[1;34m{ref:30}\033[0m {title} — {desc}")
        print("-" * 75)
        print("Buscando modelos mais recentes no Kaggle Hub...")

    cmd = [str(VENV_KAGGLE) if VENV_KAGGLE.exists() else "kaggle", "models", "list"]
    if query:
        cmd.extend(["-s", query])
    else:
        cmd.extend(["--sort-by", "hotness"])

    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if res.returncode == 0:
            lines = res.stdout.strip().splitlines()
            for line in lines[:20]:
                print(line)
        else:
            print(f"⚠️ Erro ao listar: {res.stderr.strip()}")
    except Exception as exc:
        print(f"❌ Falha: {exc}")
    print("=" * 75)
    print("💡 Para baixar pesos: kaggle-ai download <model-ref>")


def download_model(model_ref: str, path: str | None = None):
    print(f"⬇️ Iniciando download do modelo: {model_ref}...")
    script = f"""
import kagglehub, sys
try:
    print("Conectando ao KaggleHub...")
    path = kagglehub.model_download("{model_ref}")
    print(f"✅ Modelo baixado com sucesso em: {{path}}")
except Exception as e:
    print(f"❌ Erro ao baixar modelo: {{e}}", file=sys.stderr)
    sys.exit(1)
"""
    cmd = [str(VENV_PYTHON) if VENV_PYTHON.exists() else "python3", "-c", script]
    res = subprocess.run(cmd)
    sys.exit(res.returncode)


def chat_inference(prompt: str, model: str = "gemini-2.5-pro"):
    """Consulta inferência via agentes_power / Kaggle Benchmarks Fleet."""
    script = f"""
import asyncio, sys
sys.path.append('{HUB_ROOT}/src')
from agentes_power import SovereignMoAOrchestrator

async def main():
    orch = SovereignMoAOrchestrator()
    res = await orch.call_kaggle_benchmarks_model(prompt={json.dumps(prompt)}, model={json.dumps(model)})
    if res.success:
        print(res.content)
    else:
        print(f"❌ Erro: {{res.error}}", file=sys.stderr)
        sys.exit(1)

asyncio.run(main())
"""
    cmd = [str(VENV_PYTHON) if VENV_PYTHON.exists() else "python3", "-c", script]
    res = subprocess.run(cmd)
    sys.exit(res.returncode)


def main():
    parser = argparse.ArgumentParser(description="Kaggle AI — Orquestrador de IAs Gratuitas & Contas Kaggle")
    subparsers = parser.add_subparsers(dest="subcommand", help="Comandos disponíveis")

    # accounts / switch
    subparsers.add_parser("accounts", help="Lista as contas e cotas de GPU/TPU")
    switch_p = subparsers.add_parser("switch", help="Alterna entre contas do Kaggle")
    switch_p.add_argument("target", choices=["1", "2", "3", "4", "next"], help="Número da conta ou next")

    # models / search
    models_p = subparsers.add_parser("models", help="Lista modelos gratuitos do Kaggle")
    models_p.add_argument("-s", "--search", type=str, default=None, help="Termo de busca")

    # download
    dl_p = subparsers.add_parser("download", help="Baixa um modelo via KaggleHub")
    dl_p.add_argument("model", type=str, help="Identificador do modelo (ex: google/gemma-4)")

    # chat / inference
    chat_p = subparsers.add_parser("chat", help="Pergunta para modelos do pool de inferência")
    chat_p.add_argument("prompt", type=str, help="Texto da pergunta")
    chat_p.add_argument("--model", type=str, default="gemini-2.5-pro", help="Modelo de inferência")

    # paid / proxy / auth
    paid_p = subparsers.add_parser("paid", help="Monitora e autentica modelos pagos do Kaggle ($30-$40/dia)")
    paid_p.add_argument("--force", "-f", action="store_true", help="Força probing e verificação imediata")
    proxy_p = subparsers.add_parser("proxy", help="Alias para paid")
    proxy_p.add_argument("--force", "-f", action="store_true", help="Força probing e verificação imediata")
    auth_p = subparsers.add_parser("auth", help="Autentica o pool e verifica credenciais")
    auth_p.add_argument("--force", "-f", action="store_true", help="Força emissão de tokens")

    # quota
    subparsers.add_parser("status", help="Exibe status geral do pool")

    if len(sys.argv) == 1:
        list_accounts()
        print()
        list_models()
        return

    args = parser.parse_args()

    if args.subcommand in ("paid", "proxy", "auth"):
        proxy_script = HUB_ROOT / "scripts" / "kaggle_model_proxy_auth.py"
        subprocess.run([str(VENV_PYTHON), str(proxy_script)])
    elif args.subcommand in ("accounts", "status"):
        list_accounts()
    elif args.subcommand == "switch":
        switch_account(args.target)
    elif args.subcommand == "models":
        list_models(args.search)
    elif args.subcommand == "download":
        download_model(args.model)
    elif args.subcommand == "chat":
        chat_inference(args.prompt, args.model)
    else:
        list_accounts()


if __name__ == "__main__":
    main()
