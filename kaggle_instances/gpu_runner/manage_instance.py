#!/usr/bin/env python3
"""⚡ Kaggle Instance Orchestrator.

Gerencia ciclo de vida de instâncias remotas (Kernels/Notebooks com GPU/TPU).
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def run_cmd(cmd: list[str]) -> int:
    """Executa comando shell de forma controlada."""
    print(f"🚀 Executando: {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=BASE_DIR, capture_output=True, text=True, check=False)
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(f"[stderr]: {res.stderr.strip()}", file=sys.stderr)
    return res.returncode


def push() -> int:
    """Publica e inicia execução remota."""
    print("📦 Enviando e iniciando instância remota no Kaggle...")
    return run_cmd(["kaggle", "kernels", "push", "-p", str(BASE_DIR)])


def status() -> int:
    """Verifica status da execução remota."""
    return run_cmd(["kaggle", "kernels", "status", "devter123456789/agentes-power-gpu-instance"])


def output() -> int:
    """Baixa artefatos de saída da instância."""
    return run_cmd(
        [
            "kaggle",
            "kernels",
            "output",
            "devter123456789/agentes-power-gpu-instance",
            "-p",
            str(BASE_DIR / "output"),
        ]
    )


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "status"
    if action == "push":
        push()
    elif action == "status":
        status()
    elif action == "output":
        output()
    else:
        print("Uso: ./manage_instance.py [push|status|output]")
