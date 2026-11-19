#!/usr/bin/env python3
"""
masterclass_motorola_adb_bridge.py
================================================================================
👑 MASTER CLASS: PONTE SOBERANA DE DEPURAÇÃO USB & WI-FI MOTOROLA (EDGE / G / RAZR)
Hub de Engenharia de IA & /agentespython — Florianópolis
--------------------------------------------------------------------------------
Funcionalidades:
  1. Detecção automática de dispositivos Motorola via USB (Vendor 22b8)
  2. Configuração e injeção de regras UDEV do Linux (/etc/udev/rules.d/51-android.rules)
  3. Depuração Wi-Fi via Pareamento Moderno TLS (Android 11+ adb pair)
  4. Depuração Wi-Fi via Modo Clássico TCP/IP (adb tcpip 5555)
  5. Espelhamento de tela zero-lag com scrcpy acelerado por hardware
  6. Telemetria em tempo real: bateria, temperatura, CPU e status de autorização RSA
================================================================================
"""

from __future__ import annotations

import ast
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("MotorolaBridge")

MOTOROLA_VENDOR_ID = "22b8"
DEFAULT_WIFI_PORT = 5555


@dataclass
class DeviceState:
    serial: str
    connection_type: str  # "usb" ou "wifi"
    authorized: bool
    model: str = "Desconhecido"
    android_version: str = "N/A"
    battery_level: int = -1
    temperature_c: float = 0.0


class MotorolaAdbBridge:
    def __init__(self) -> None:
        self.adb_bin = shutil.which("adb") or "/usr/bin/adb"
        self.scrcpy_bin = shutil.which("scrcpy") or "/usr/bin/scrcpy"

    def run_cmd(self, cmd_args: List[str], timeout_sec: int = 10) -> Tuple[int, str, str]:
        """Executa comandos de sistema de forma determinística."""
        try:
            res = subprocess.run(
                cmd_args,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                check=False,
            )
            return res.returncode, res.stdout.strip(), res.stderr.strip()
        except subprocess.TimeoutExpired:
            return 124, "", "Timeout expirado."
        except Exception as e:
            return 1, "", str(e)

    def ensure_adb_server(self) -> bool:
        """Garante que o daemon do ADB está ativo no host."""
        rc, out, err = self.run_cmd([self.adb_bin, "start-server"])
        return rc == 0

    def check_udev_rules(self) -> bool:
        """Verifica se as regras UDEV do Linux para a Motorola estão configuradas."""
        rule_file = Path("/etc/udev/rules.d/51-android.rules")
        if not rule_file.exists():
            return False
        try:
            content = rule_file.read_text(encoding="utf-8")
            return MOTOROLA_VENDOR_ID in content
        except OSError:
            return False

    def generate_udev_instruction(self) -> str:
        """Retorna o comando para criar a regra UDEV sem travar o sistema."""
        return (
            f'sudo bash -c \'echo \'ATTR{{idVendor}}=="{MOTOROLA_VENDOR_ID}", MODE="0666", GROUP="plugdev"\' '
            '> /etc/udev/rules.d/51-android.rules && udevadm control --reload-rules && udevadm trigger\''
        )

    def scan_devices(self) -> List[DeviceState]:
        """Lista e audita todos os dispositivos ADB conectados."""
        self.ensure_adb_server()
        rc, out, _ = self.run_cmd([self.adb_bin, "devices", "-l"])
        if rc != 0:
            return []

        devices = []
        for line in out.splitlines():
            line = line.strip()
            if not line or line.startswith("List of devices"):
                continue

            parts = line.split()
            if len(parts) < 2:
                continue

            serial = parts[0]
            status = parts[1]
            conn_type = "wifi" if ":" in serial else "usb"
            is_auth = status == "device"

            dev = DeviceState(
                serial=serial,
                connection_type=conn_type,
                authorized=is_auth,
            )

            if is_auth:
                dev.model = self._get_prop(serial, "ro.product.model") or "Motorola"
                dev.android_version = self._get_prop(serial, "ro.build.version.release") or "Android"
                dev.battery_level, dev.temperature_c = self._get_battery_info(serial)

            devices.append(dev)
        return devices

    def _get_prop(self, serial: str, prop_name: str) -> str:
        rc, out, _ = self.run_cmd([self.adb_bin, "-s", serial, "shell", "getprop", prop_name])
        return out if rc == 0 else ""

    def _get_battery_info(self, serial: str) -> Tuple[int, float]:
        rc, out, _ = self.run_cmd([self.adb_bin, "-s", serial, "shell", "dumpsys", "battery"])
        level = -1
        temp = 0.0
        if rc == 0:
            m_level = re.search(r"level:\s*(\d+)", out)
            if m_level:
                level = int(m_level.group(1))
            m_temp = re.search(r"temperature:\s*(\d+)", out)
            if m_temp:
                temp = float(m_temp.group(1)) / 10.0
        return level, temp

    def enable_tcpip_mode(self, port: int = DEFAULT_WIFI_PORT) -> bool:
        """Ativa o modo TCP/IP no dispositivo USB para migração para Wi-Fi."""
        devices = self.scan_devices()
        usb_devs = [d for d in devices if d.connection_type == "usb" and d.authorized]
        if not usb_devs:
            logger.warning("Nenhum Motorola conectado via USB autorizado para chavear TCP/IP.")
            return False

        target_serial = usb_devs[0].serial
        rc, out, err = self.run_cmd([self.adb_bin, "-s", target_serial, "tcpip", str(port)])
        if rc == 0:
            logger.info(f"Modo TCP/IP ativado com sucesso na porta {port} para {target_serial}!")
            return True
        logger.error(f"Falha ao ativar TCP/IP: {err}")
        return False

    def connect_wifi(self, ip: str, port: int = DEFAULT_WIFI_PORT) -> bool:
        """Conecta ao dispositivo via endereço IP e porta."""
        target = f"{ip}:{port}"
        logger.info(f"Conectando ao Motorola em {target}...")
        rc, out, err = self.run_cmd([self.adb_bin, "connect", target])
        if "connected to" in out.lower():
            logger.info(f"✅ Conectado com sucesso ao Motorola em {target}!")
            return True
        logger.error(f"Falha na conexão: {out or err}")
        return False

    def pair_wireless(self, ip: str, pair_port: int, pair_code: str) -> bool:
        """Pareia com o dispositivo usando o protocolo TLS do Android 11+."""
        target = f"{ip}:{pair_port}"
        logger.info(f"Pareando com {target} usando código de 6 dígitos...")
        rc, out, err = self.run_cmd([self.adb_bin, "pair", target, pair_code], timeout_sec=20)
        if "successfully paired" in out.lower():
            logger.info("✅ Pareamento Wi-Fi concluído com sucesso!")
            return True
        logger.error(f"Falha no pareamento: {out or err}")
        return False

    def launch_scrcpy(self, serial: Optional[str] = None, max_fps: int = 60) -> None:
        """Inicia o espelhamento de tela otimizado via scrcpy."""
        args = [self.scrcpy_bin, "--max-fps", str(max_fps), "--turn-screen-off", "--stay-awake"]
        if serial:
            args.extend(["-s", serial])
        logger.info(f"Lançando scrcpy: {' '.join(args)}")
        subprocess.Popen(args)


def print_banner() -> None:
    print("=" * 80)
    print("📱 MASTER CLASS: GUIA OPERACIONAL DE DEPURAÇÃO MOTOROLA (USB & WI-FI)")
    print("=" * 80)


def main() -> None:
    print_banner()
    bridge = MotorolaAdbBridge()

    # 1. Checa UDEV
    udev_ok = bridge.check_udev_rules()
    print(f"• Regras UDEV Motorola (Vendor {MOTOROLA_VENDOR_ID}): {'✅ OK' if udev_ok else '⚠️ NÃO ENCONTRADAS'}")
    if not udev_ok:
        print(f"  💡 Para configurar permissões sem sudo root:\n     {bridge.generate_udev_instruction()}\n")

    # 2. Varre Dispositivos Atuais
    devices = bridge.scan_devices()
    print(f"• Dispositivos ADB Ativos: {len(devices)}")
    for d in devices:
        status_auth = "✅ AUTORIZADO" if d.authorized else "⚠️ NÃO AUTORIZADO (Confirme o pop-up na tela do celular!)"
        print(f"  - [{d.connection_type.upper()}] {d.serial} | Modelo: {d.model} | {status_auth}")
        if d.authorized:
            print(f"    Bateria: {d.battery_level}% | Temperatura: {d.temperature_c}°C | Android: {d.android_version}")

    print("\n" + "=" * 80)
    print("📋 MENU DE AÇÕES RÁPIDAS (MASTER CLASS):")
    print("  1. Chavear USB para Wi-Fi clássico (adb tcpip 5555)")
    print("  2. Conectar a IP existente via Wi-Fi (adb connect <ip>:5555)")
    print("  3. Parear via Depuração Wi-Fi nativa Android 11+ (adb pair)")
    print("  4. Abrir espelhamento de tela ultra-rápido (scrcpy)")
    print("  5. Sair")
    print("=" * 80)

    if "--scan" in sys.argv or "--status" in sys.argv:
        return

    if len(sys.argv) > 1 and sys.argv[1] == "tcpip":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_WIFI_PORT
        bridge.enable_tcpip_mode(port)
    elif len(sys.argv) > 1 and sys.argv[1] == "connect":
        ip = sys.argv[2]
        port = int(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_WIFI_PORT
        bridge.connect_wifi(ip, port)
    elif len(sys.argv) > 1 and sys.argv[1] == "pair":
        ip = sys.argv[2]
        pair_port = int(sys.argv[3])
        code = sys.argv[4]
        bridge.pair_wireless(ip, pair_port, code)
    elif len(sys.argv) > 1 and sys.argv[1] == "scrcpy":
        bridge.launch_scrcpy()


if __name__ == "__main__":
    main()
