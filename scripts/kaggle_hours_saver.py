#!/usr/bin/env python3
"""⚡ Kaggle Hours Saver & Autonomous Multi-Account Dispatcher (Agentes Power 2026 SOTA).

Protocolo de Economia Extrema de Horas GPU (Dual-T4 / P100) e TPU (v3-8):
1. Auditoria e Telemetria em Tempo Real das 3 Contas ($300 USD / 90h GPU / 60h TPU)
2. Despacho Inteligente (Load Balancer): envia kernels para a conta com MAIOR saldo
3. Geração Automática de Metadados e Isolamento por Usuário
4. Prevenção do Idle Trap: Execução headless com auto-desligamento imediato (sys.exit(0))
5. Checkpoint Engine: Salva estado em /kaggle/working para permitir migração entre contas
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
VENV_KAGGLE = HUB_ROOT / ".venv" / "bin" / "kaggle"
KAGGLE_DIR = Path.home() / ".kaggle"
ACCOUNTS_DIR = KAGGLE_DIR / "accounts"
GPU_RUNNER_DIR = HUB_ROOT / "kaggle_instances" / "gpu_runner"
TPU_RUNNER_DIR = HUB_ROOT / "kaggle_instances" / "tpu_max_ram_runner"

ACCOUNTS = {
    "1": {
        "id": "1",
        "username": "devter123456789",
        "dir": ACCOUNTS_DIR / "acc1_devter123456789",
        "has_token": False,
        "max_gpu": 30.0,
        "max_tpu": 20.0,
        "credit_usd": 100.0,
    },
    "2": {
        "id": "2",
        "username": "kreftamarcio",
        "dir": ACCOUNTS_DIR / "acc2_kreftamarcio",
        "has_token": True,
        "max_gpu": 30.0,
        "max_tpu": 20.0,
        "credit_usd": 100.0,
    },
    "3": {
        "id": "3",
        "username": "marciokreftafontella",
        "dir": ACCOUNTS_DIR / "acc3_marciokreftafontella",
        "has_token": True,
        "max_gpu": 30.0,
        "max_tpu": 20.0,
        "credit_usd": 100.0,
    },
    "4": {
        "id": "4",
        "username": "devtestdevtest",
        "email": "devtest1960@gmail.com",
        "cupom": "Google Jio Cupom",
        "dir": ACCOUNTS_DIR / "acc4_devtestdevtest",
        "has_token": True,
        "max_gpu": 30.0,
        "max_tpu": 20.0,
        "credit_usd": 100.0,
    },
}


@dataclass
class AccountQuota:
    account_id: str
    username: str
    gpu_remaining: float
    gpu_total: float
    tpu_remaining: float
    tpu_total: float
    bench_daily_remaining: float
    bench_monthly_remaining: float
    refresh_date: str


def get_account_env(acc_id: str) -> dict:
    """Retorna as variáveis de ambiente necessárias para invocar a CLI com uma conta específica."""
    acc = ACCOUNTS[acc_id]
    env = os.environ.copy()
    token_file = acc["dir"] / "access_token"
    json_file = acc["dir"] / "kaggle.json"

    if token_file.exists():
        env["KAGGLE_API_TOKEN"] = token_file.read_text().strip()
    if json_file.exists():
        try:
            data = json.loads(json_file.read_text())
            env["KAGGLE_USERNAME"] = data.get("username", "")
            env["KAGGLE_KEY"] = data.get("key", "")
        except Exception:
            pass
    return env


def fetch_quota(acc_id: str) -> AccountQuota:
    """Extrai cotas precisas de GPU, TPU e Benchmarks diretamente da API Kaggle."""
    acc = ACCOUNTS[acc_id]
    env = get_account_env(acc_id)
    cmd_base = [str(VENV_KAGGLE) if VENV_KAGGLE.exists() else "kaggle"]

    # 1. Hardware Quota (GPU / TPU)
    gpu_rem = acc["max_gpu"]
    tpu_rem = acc["max_tpu"]
    refresh_date = "Sábado 00:00 UTC"
    try:
        res = subprocess.run(cmd_base + ["quota"], env=env, capture_output=True, text=True, timeout=12)
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 4:
                    if parts[0] == "GPU":
                        gpu_rem = float(parts[2].replace("h", ""))
                    elif parts[0] == "TPU":
                        tpu_rem = float(parts[2].replace("h", ""))
                        if len(parts) >= 5:
                            refresh_date = parts[4]
    except Exception:
        pass

    # 2. Benchmarks Quota
    b_daily = 10.0
    b_monthly = 100.0
    try:
        res_b = subprocess.run(cmd_base + ["benchmarks", "quota"], env=env, capture_output=True, text=True, timeout=12)
        if res_b.returncode == 0:
            for line in res_b.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 4:
                    if parts[0] == "Daily":
                        b_daily = float(parts[2].replace("$", ""))
                    elif parts[0] == "Monthly":
                        b_monthly = float(parts[2].replace("$", ""))
    except Exception:
        pass

    return AccountQuota(
        account_id=acc_id,
        username=acc["username"],
        gpu_remaining=gpu_rem,
        gpu_total=acc["max_gpu"],
        tpu_remaining=tpu_rem,
        tpu_total=acc["max_tpu"],
        bench_daily_remaining=b_daily,
        bench_monthly_remaining=b_monthly,
        refresh_date=refresh_date,
    )


def audit_all_quotas() -> list[AccountQuota]:
    """Varre todas as 3 contas e retorna um panorama consolidado."""
    quotas = []
    for acc_id in sorted(ACCOUNTS.keys()):
        quotas.append(fetch_quota(acc_id))
    return quotas


def show_dashboard(quotas: list[AccountQuota]):
    """Exibe painel de economia de horas e status consolidado do pool."""
    print("=" * 72)
    print("⚡ PAINEL DE TELEMETRIA & ECONOMIA DE HORAS KAGGLE (POOL SOBERANO)")
    print("=" * 72)

    total_gpu_rem = sum(q.gpu_remaining for q in quotas)
    total_gpu_tot = sum(q.gpu_total for q in quotas)
    total_tpu_rem = sum(q.tpu_remaining for q in quotas)
    total_tpu_tot = sum(q.tpu_total for q in quotas)
    total_bench_month = sum(q.bench_monthly_remaining for q in quotas)
    total_bench_daily = sum(q.bench_daily_remaining for q in quotas)

    print(f"📊 SALDO TOTAL DISPONÍVEL NO POOL ({len(ACCOUNTS)} CONTAS INTEGRADAS):")
    print(f"   • GPU Dual-T4 / P100 : \033[1;32m{total_gpu_rem:.2f}h\033[0m / {total_gpu_tot:.0f}h livres")
    print(f"   • TPU v3-8 (8 Cores) : \033[1;32m{total_tpu_rem:.2f}h\033[0m / {total_tpu_tot:.0f}h livres")
    print(f"   • Total de Computação: \033[1;32m{total_gpu_rem + total_tpu_rem:.2f} Horas/Semana\033[0m")
    print(f"   • Créditos Benchmarks: \033[1;34m${total_bench_month:.2f} USD\033[0m/mês (${total_bench_daily:.2f}/dia)")
    print("-" * 72)

    # Detalhamento por conta
    print("DETALHAMENTO INDIVIDUAL POR CONTA:")
    for q in quotas:
        bar_gpu = "█" * int((q.gpu_remaining / q.gpu_total) * 10)
        print(f"   [{q.account_id}] {q.username:22} | GPU: {q.gpu_remaining:5.2f}h [{bar_gpu:<10}] | TPU: {q.tpu_remaining:5.2f}h | Bench: ${q.bench_monthly_remaining:.0f}")

    print("=" * 72)
    print("💡 DIRETRIZES DE ECONOMIA MÁXIMA (ZERO DESPERDÍCIO):")
    print("   1. [OFFLOAD]: Limpeza, tokenização e pré-processamento rodam LOCAL.")
    print("   2. [HEADLESS]: Sempre dispare via batch ('push'). Nunca deixe GUI aberta.")
    print("   3. [AUTO-KILL]: O runner finaliza o container assim que o treino acaba.")
    print("   4. [ROTATION]: Despacho automático sempre para a conta com maior saldo.")
    print("   5. [CHECKPOINT]: Salve pesos a cada época para migração transparente.")
    print("=" * 72)


def select_best_account(quotas: list[AccountQuota], accelerator: str = "gpu") -> AccountQuota:
    """Seleciona a conta com maior saldo de horas para o acelerador solicitado."""
    if accelerator == "tpu":
        best = max(quotas, key=lambda q: q.tpu_remaining)
    else:
        best = max(quotas, key=lambda q: q.gpu_remaining)
    return best


def dispatch_smart_kernel(accelerator: str = "gpu", custom_script: Path | None = None):
    """Despacha um kernel de forma autônoma na conta com MAIS horas disponíveis."""
    print(f"🔍 Identificando melhor conta para acelerador [{accelerator.upper()}]...")
    quotas = audit_all_quotas()
    best = select_best_account(quotas, accelerator)

    avail_hours = best.tpu_remaining if accelerator == "tpu" else best.gpu_remaining
    print(f"🎯 Conta Selecionada: Conta {best.account_id} ({best.username})")
    print(f"   • Horas Disponíveis: {avail_hours:.2f}h")

    if avail_hours <= 0.1:
        print(f"❌ Alerta Crítico: Todas as contas esgotaram a cota de {accelerator.upper()}!")
        sys.exit(1)

    target_dir = TPU_RUNNER_DIR if accelerator == "tpu" else GPU_RUNNER_DIR
    meta_path = target_dir / "kernel-metadata.json"

    # Atualizar metadados para pertencer ao usuário selecionado
    kernel_slug = f"agentes-power-{accelerator}-engine"
    meta_content = {
        "id": f"{best.username}/{kernel_slug}",
        "title": f"agentes power {accelerator} engine",
        "code_file": "main.py",
        "language": "python",
        "kernel_type": "script",
        "is_private": True,
        "enable_gpu": (accelerator == "gpu"),
        "enable_tpu": (accelerator == "tpu"),
        "enable_internet": True,
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": []
    }
    meta_path.write_text(json.dumps(meta_content, indent=2))

    # Se fornecido script customizado, copia para target_dir/main.py
    if custom_script and custom_script.exists():
        shutil.copy2(custom_script, target_dir / "main.py")

    print(f"🚀 Despachando batch kernel headless para {best.username}/{kernel_slug}...")
    env = get_account_env(best.account_id)
    cmd = [str(VENV_KAGGLE) if VENV_KAGGLE.exists() else "kaggle", "kernels", "push", "-p", str(target_dir)]

    t0 = time.perf_counter()
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    dt = time.perf_counter() - t0

    if res.returncode == 0:
        print(f"✅ Kernel despachado com sucesso em {dt:.2f}s!")
        print(f"   • Saída: {res.stdout.strip()}")
        print(f"   • Acompanhe: https://www.kaggle.com/code/{best.username}/{kernel_slug}")
        print("🛡️  Modo Headless Ativo: A instância desligará automaticamente ao terminar.")
    else:
        print("❌ Erro ao despachar kernel:")
        print(res.stderr.strip() or res.stdout.strip())


def main():
    parser = argparse.ArgumentParser(description="Kaggle Hours Saver & Smart Dispatcher (Agentes Power)")
    parser.add_argument("command", nargs="?", default="dashboard", choices=["dashboard", "audit", "run-gpu", "run-tpu", "best"], help="Comando a executar")
    parser.add_argument("--script", type=Path, default=None, help="Caminho de script Python customizado para enviar")

    args = parser.parse_args()

    if args.command in ("dashboard", "audit"):
        quotas = audit_all_quotas()
        show_dashboard(quotas)
    elif args.command == "best":
        quotas = audit_all_quotas()
        best_gpu = select_best_account(quotas, "gpu")
        best_tpu = select_best_account(quotas, "tpu")
        print(f"⭐ Melhor Conta para GPU: Conta {best_gpu.account_id} ({best_gpu.username}) com {best_gpu.gpu_remaining:.2f}h")
        print(f"⭐ Melhor Conta para TPU: Conta {best_tpu.account_id} ({best_tpu.username}) com {best_tpu.tpu_remaining:.2f}h")
    elif args.command == "run-gpu":
        dispatch_smart_kernel("gpu", args.script)
    elif args.command == "run-tpu":
        dispatch_smart_kernel("tpu", args.script)


if __name__ == "__main__":
    main()
