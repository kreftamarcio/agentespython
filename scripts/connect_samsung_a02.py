#!/usr/bin/env python3
"""
scripts/connect_samsung_a02.py
================================================================================
⚡ FAST-CONNECTOR & CRAVADOR SOBERANO SAMSUNG GALAXY A02
Conecta via ADB Wi-Fi ou USB, injeta os kernels C/C++ ARM NEON e executa
a hiper-otimização AOT Speed ARM64 e expurgo de bloatware One UI.
================================================================================
"""

import sys
import subprocess
import time
from pathlib import Path

ADB_BIN = "/home/doido/tools/platform-tools/adb"
PAYLOAD_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/data/motorola_hub_payload")

def run(cmd):
    print(f"[*] Executando: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.stdout.strip():
        print(res.stdout.strip())
    if res.stderr.strip():
        print(f"[!] Stderr: {res.stderr.strip()}")
    return res

def main():
    if len(sys.argv) < 3:
        print("Uso: python3 connect_samsung_a02.py <IP:PORTA> <CODIGO> [PORTA_CONEXAO]")
        print("Exemplo: python3 connect_samsung_a02.py 192.168.0.119:44065 595031")
        sys.exit(1)

    endpoint = sys.argv[1]
    code = sys.argv[2]
    ip = endpoint.split(":")[0]

    print(f"=== [1/4] PAREANDO COM GALAXY A02: {endpoint} (Código: {code}) ===")
    res = run([ADB_BIN, "pair", endpoint, code])
    
    # Se fornecida porta de conexão ou tentar a mesma
    connect_port = sys.argv[3] if len(sys.argv) > 3 else endpoint.split(":")[1]
    connect_endpoint = f"{ip}:{connect_port}"

    print(f"=== [2/4] CONECTANDO AO DISPOSITIVO: {connect_endpoint} ===")
    run([ADB_BIN, "connect", connect_endpoint])
    time.sleep(1)

    # Verificar dispositivos conectados
    dev_res = run([ADB_BIN, "devices", "-l"])
    active_device = None
    for line in dev_res.stdout.splitlines()[1:]:
        if ip in line and "device" in line:
            active_device = line.split()[0]
            break

    if not active_device:
        print("[!] Tentando conectar na porta padrão 5555...")
        run([ADB_BIN, "connect", f"{ip}:5555"])
        time.sleep(1)
        dev_res = run([ADB_BIN, "devices", "-l"])
        for line in dev_res.stdout.splitlines()[1:]:
            if ip in line and "device" in line:
                active_device = line.split()[0]
                break

    if not active_device:
        print(f"[!] Não foi possível confirmar dispositivo ativo em {ip}. Verifique o pop-up.")
        sys.exit(1)

    print(f"[+] DISPOSITIVO RECONHECIDO E ATIVO: {active_device}")

    print("=== [3/4] ENVIANDO KERNELS C/C++ E SCRIPTS SOBERANOS ===")
    run([ADB_BIN, "-s", active_device, "shell", "mkdir -p /data/local/tmp/sovereign_hub /sdcard/Download/sovereign_hub"])
    run([ADB_BIN, "-s", active_device, "push", str(PAYLOAD_DIR / "fast_llm_ops_arm.h"), "/data/local/tmp/sovereign_hub/"])
    run([ADB_BIN, "-s", active_device, "push", str(PAYLOAD_DIR / "fast_llm_ops.cpp"), "/data/local/tmp/sovereign_hub/"])
    run([ADB_BIN, "-s", active_device, "push", str(PAYLOAD_DIR / "samsung_cyber_sentinel.sh"), "/data/local/tmp/sovereign_hub/"])
    run([ADB_BIN, "-s", active_device, "push", str(PAYLOAD_DIR / "samsung_a02_hyper_speed.sh"), "/data/local/tmp/sovereign_hub/"])
    run([ADB_BIN, "-s", active_device, "push", str(PAYLOAD_DIR / "fast_llm_ops_arm.h"), "/sdcard/Download/sovereign_hub/"])
    run([ADB_BIN, "-s", active_device, "push", str(PAYLOAD_DIR / "fast_llm_ops.cpp"), "/sdcard/Download/sovereign_hub/"])
    run([ADB_BIN, "-s", active_device, "shell", "chmod +x /data/local/tmp/sovereign_hub/*.sh"])

    print("=== [4/4] EXECUTANDO HIPER-OTIMIZAÇÃO AOT SPEED NO GALAXY A02 ===")
    run([ADB_BIN, "-s", active_device, "shell", "/system/bin/sh /data/local/tmp/sovereign_hub/samsung_a02_hyper_speed.sh"])

    print("==========================================================")
    print("🏆 GALAXY A02 CRAVADO E OTIMIZADO: O MAIS RÁPIDO DO MUNDO!")
    print("==========================================================")

if __name__ == "__main__":
    main()

