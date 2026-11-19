#!/usr/bin/env python3
"""
ADB Utils - Sovereign Android Management Toolkit (2026 SOTA)
============================================================
Fornece detecção dinâmica de dispositivos ADB (Wi-Fi e USB),
execução segura de comandos sem quebra por shlex/split,
telemetria térmica em tempo real e push atômico de arquivos.
"""

import contextlib
import subprocess
from typing import Any


def get_active_device(preferred_ip: str = "192.168.0.71") -> str:
    """
    Detecta dinamicamente o dispositivo Android conectado via ADB.
    Prioriza o IP preferencial se conectado via Wi-Fi; caso contrário,
    retorna o primeiro dispositivo ativo (USB ou rede).
    """
    try:
        res = subprocess.run(['adb', 'devices'], capture_output=True, text=True, timeout=8)
        lines = res.stdout.strip().splitlines()[1:]
        active_devices = []
        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1] == 'device':
                active_devices.append(parts[0])

        if not active_devices:
            raise RuntimeError("Nenhum dispositivo Android ativo encontrado em 'adb devices'.")

        # Se houver dispositivo com o IP preferencial, priorize-o
        for dev in active_devices:
            if preferred_ip in dev:
                return dev

        return active_devices[0]
    except Exception as e:
        # Fallback de emergência caso haja erro no adb devices
        return f"{preferred_ip}:41229"

def run_adb(cmd: str, device: str | None = None, timeout: int = 30) -> str:
    """
    Executa comando no shell do Android de forma segura,
    passando a string inteira para o shell sem fragilidade de split().
    """
    dev = device or get_active_device()
    full_cmd = ['adb', '-s', dev, 'shell', cmd]
    try:
        res = subprocess.run(full_cmd, capture_output=True, text=True, timeout=timeout)
        return res.stdout.strip()
    except subprocess.TimeoutExpired:
        return f"ERROR: Timeout de {timeout}s expirado para o comando: {cmd}"
    except Exception as e:
        return f"ERROR: {str(e)}"

def adb_push(local_file: str, remote_path: str, device: str | None = None, timeout: int = 30) -> bool:
    """Envia arquivo do host local para o armazenamento do Android."""
    dev = device or get_active_device()
    full_cmd = ['adb', '-s', dev, 'push', local_file, remote_path]
    try:
        res = subprocess.run(full_cmd, capture_output=True, text=True, timeout=timeout)
        return res.returncode == 0
    except Exception:
        return False

def get_battery_and_thermal(device: str | None = None) -> dict[str, Any]:
    """Coleta telemetria de bateria, temperatura e status térmico do hardware."""
    dev = device or get_active_device()
    bat_raw = run_adb('dumpsys battery', device=dev)
    thermal_raw = run_adb('dumpsys thermalservice', device=dev)

    level = None
    temp_c = None
    health = None
    status = None
    voltage_mv = None

    for line in bat_raw.splitlines():
        line = line.strip()
        if line.startswith('level:'):
            level = int(line.split(':')[1].strip())
        elif line.startswith('temperature:'):
            temp_c = float(line.split(':')[1].strip()) / 10.0
        elif line.startswith('voltage:'):
            voltage_mv = int(line.split(':')[1].strip())
        elif line.startswith('health:'):
            health = line.split(':')[1].strip()
        elif line.startswith('status:'):
            status = line.split(':')[1].strip()

    thermal_status = 0
    soc_temp = None
    cpu_temp = None
    gpu_temp = None

    for line in thermal_raw.splitlines():
        if 'Thermal Status:' in line:
            with contextlib.suppress(Exception):
                thermal_status = int(line.split(':')[1].strip())
        if 'mName=CPU' in line and 'mValue=' in line and cpu_temp is None:
            with contextlib.suppress(Exception):
                cpu_temp = float(line.split('mValue=')[1].split(',')[0])
        if 'mName=SOC' in line and 'mValue=' in line and soc_temp is None:
            with contextlib.suppress(Exception):
                soc_temp = float(line.split('mValue=')[1].split(',')[0])
        if 'mName=GPU' in line and 'mValue=' in line and gpu_temp is None:
            with contextlib.suppress(Exception):
                gpu_temp = float(line.split('mValue=')[1].split(',')[0])

    return {
        "device": dev,
        "battery_level": level,
        "battery_temp_c": temp_c,
        "voltage_mv": voltage_mv,
        "battery_health": health,
        "battery_status": status,
        "thermal_status_code": thermal_status,
        "cpu_temp_c": cpu_temp,
        "gpu_temp_c": gpu_temp,
        "soc_temp_c": soc_temp
    }

def get_installed_packages(filter_term: str = "", device: str | None = None) -> list[str]:
    """Lista os pacotes instalados no Android."""
    dev = device or get_active_device()
    cmd = f"pm list packages {filter_term}".strip()
    out = run_adb(cmd, device=dev)
    pkgs = []
    for line in out.splitlines():
        if line.startswith("package:"):
            pkgs.append(line.replace("package:", "").strip())
    return pkgs
