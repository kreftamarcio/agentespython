#!/usr/bin/env python3
"""⚡ Kaggle Sovereign Multi-Account Switcher & Pool Manager (Agentes Power).

Gerencia as 4 contas Kaggle simultâneas:
- Conta 1: devter123456789        (Quota: $100 Benchmarks, 30h GPU, 20h TPU)
- Conta 2: kreftamarcio           (Quota: $100 Benchmarks, 30h GPU, 20h TPU)
- Conta 3: marciokreftafontella   (Quota: $100 Benchmarks, 30h GPU, 20h TPU)
- Conta 4: devtestdevtest         (Quota: $100 Benchmarks, 30h GPU, 20h TPU, Google Jio Cupom, devtest1960@gmail.com)
Total Disponível: $400 em créditos de inferência/benchmarks ($40/dia), 120h GPU Dual-T4 e 80h TPU v3-8.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KAGGLE_DIR = Path.home() / ".kaggle"
ACCOUNTS_DIR = KAGGLE_DIR / "accounts"
VENV_KAGGLE = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/.venv/bin/kaggle")

ACCOUNTS = {
    "1": {
        "id": "1",
        "username": "devter123456789",
        "dir": ACCOUNTS_DIR / "acc1_devter123456789",
        "has_token": False,
        "gpu_hours": 30,
        "tpu_hours": 20,
        "benchmark_credit_usd": 100.0,
    },
    "2": {
        "id": "2",
        "username": "kreftamarcio",
        "dir": ACCOUNTS_DIR / "acc2_kreftamarcio",
        "has_token": True,
        "gpu_hours": 30,
        "tpu_hours": 20,
        "benchmark_credit_usd": 100.0,
    },
    "3": {
        "id": "3",
        "username": "marciokreftafontella",
        "email": "marciokrefta10@gmail.com",
        "sms_verified": True,
        "dir": ACCOUNTS_DIR / "acc3_marciokreftafontella",
        "has_token": True,
        "gpu_hours": 30,
        "tpu_hours": 20,
        "benchmark_credit_usd": 100.0,
    },
    "4": {
        "id": "4",
        "username": "devtestdevtest",
        "email": "devtest1960@gmail.com",
        "cupom": "Google Jio Cupom",
        "sms_verified": True,
        "dir": ACCOUNTS_DIR / "acc4_devtestdevtest",
        "has_token": True,
        "gpu_hours": 30,
        "tpu_hours": 20,
        "benchmark_credit_usd": 100.0,
    },
}


def get_active_account() -> str:
    kaggle_json = KAGGLE_DIR / "kaggle.json"
    if not kaggle_json.exists():
        return "Nenhuma"
    try:
        data = json.loads(kaggle_json.read_text())
        user = data.get("username", "")
        for k, v in ACCOUNTS.items():
            if v["username"] == user:
                return f"Conta {k} ({user})"
        return user
    except Exception:
        return "Indefinida"


def switch_to_account(account_id: str):
    if account_id not in ACCOUNTS:
        print(f"❌ Conta inválida '{account_id}'. Escolha 1, 2, 3 ou 4.")
        sys.exit(1)

    acc = ACCOUNTS[account_id]
    src_json = acc["dir"] / "kaggle.json"
    src_token = acc["dir"] / "access_token"

    if not src_json.exists():
        print(f"❌ Arquivo kaggle.json não encontrado para {acc['username']}.")
        sys.exit(1)

    KAGGLE_DIR.mkdir(parents=True, exist_ok=True)
    dst_json = KAGGLE_DIR / "kaggle.json"
    shutil.copy2(src_json, dst_json)
    os.chmod(dst_json, 0o600)

    dst_token = KAGGLE_DIR / "access_token"
    if src_token.exists():
        shutil.copy2(src_token, dst_token)
        os.chmod(dst_token, 0o600)
    elif dst_token.exists():
        dst_token.unlink()

    print("=" * 65)
    print(f"⚡ KAGGLE SWITCH: Ativada Conta {account_id} -> {acc['username']}")
    print(f"   • Créditos de Benchmark: ${acc['benchmark_credit_usd']:.2f} USD")
    print(f"   • Quota Semanal: {acc['gpu_hours']}h GPU Dual-T4 / P100 + {acc['tpu_hours']}h TPU v3-8")
    print(f"   • Token API: {'Configurado (Bearer SOTA)' if acc['has_token'] else 'Legacy API Key'}")
    print("=" * 65)

    # Teste de verificação imediata
    test_cli()


def rotate_next():
    active = get_active_account()
    curr_id = "1"
    for k in ("1", "2", "3", "4"):
        if f"Conta {k}" in active:
            curr_id = k
            break
    next_id = str((int(curr_id) % len(ACCOUNTS)) + 1)
    print(f"🔄 Rotacionando da Conta {curr_id} para a Conta {next_id}...")
    switch_to_account(next_id)


def test_cli():
    cmd = [str(VENV_KAGGLE) if VENV_KAGGLE.exists() else "kaggle", "competitions", "list"]
    try:
        env = os.environ.copy()
        # Se houver access_token ativo, usa o token
        token_path = KAGGLE_DIR / "access_token"
        if token_path.exists():
            env["KAGGLE_API_TOKEN"] = token_path.read_text().strip()
        res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=12)
        if res.returncode == 0:
            print("✅ Verificação Kaggle CLI: 200 OK (Autenticação 100% Operacional!)")
        else:
            print(f"⚠️ Aviso no Kaggle CLI: {res.stderr.strip()[:100]}")
    except Exception as e:
        print(f"⚠️ Erro ao testar CLI: {e}")


def status():
    active = get_active_account()
    print("=" * 70)
    print(f"⚡ POOL SOBERANO DE CONTAS KAGGLE ({len(ACCOUNTS)} CONTAS INTEGRADAS)")
    print(f"   Conta Ativa no Momento: \033[1;32m{active}\033[0m")
    print("=" * 70)
    tot_cred = sum(a["benchmark_credit_usd"] for a in ACCOUNTS.values())
    tot_gpu = sum(a["gpu_hours"] for a in ACCOUNTS.values())
    tot_tpu = sum(a["tpu_hours"] for a in ACCOUNTS.values())

    print("💎 Capacidade Total Agregada do Pool:")
    print(f"   • Créditos Totais em Benchmarks / API: ${tot_cred:.2f} USD (${len(ACCOUNTS)*10:.2f}/dia)")
    print(f"   • Horas Semanais de GPU (Dual T4/P100): {tot_gpu} Horas")
    print(f"   • Horas Semanais de TPU (v3-8 8 Cores): {tot_tpu} Horas")
    print("-" * 70)
    for k, a in sorted(ACCOUNTS.items()):
        is_curr = "👉 [ATIVA]" if a["username"] in active else "   [OFFLINE]"
        tok = "API Token Ativo" if a["has_token"] else "Key Autenticada"
        print(f"{is_curr} Conta {k}: {a['username']:22} | $100 USD | 30h GPU / 20h TPU | {tok}")
    print("=" * 70)
    print("Para alternar instantaneamente, execute: kaggle-switch <1|2|3|4|next>")


def main():
    parser = argparse.ArgumentParser(description="Kaggle Sovereign Multi-Account Switcher")
    parser.add_argument("action", nargs="?", default="status", help="1, 2, 3, next, status")
    args = parser.parse_args()

    act = args.action.lower()
    if act in ("1", "2", "3", "4"):
        switch_to_account(act)
    elif act in ("next", "rotate"):
        rotate_next()
    elif act in ("status", "list"):
        status()
    else:
        status()


if __name__ == "__main__":
    main()
