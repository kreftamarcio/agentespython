"""🚀 CLICKUP + BRAIN MAX MOBILE ROCKET ENGINE (MOTOROLA EDGE 60 NEO / ANDROID 16).

Aplica otimizacao AOT ART (-m speed), prioridades de bateria/Doze/AppOps,
limpeza de caches sem perda de sessao, tuning de animacao/TCP/Freezer,
DNS-over-TLS opcional (Cloudflare), push do Prompt PhD Shannon-MDI mobile e
benchmark real de cold-start (am start -W) quando o dispositivo esta online via USB/Wi-Fi ADB.
Em modo --check ou offline, executa diagnostico honesto de prontidao local/cloud (:8123)
sem simular resultados em hardware desconectado.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone, UTC
from pathlib import Path
from typing import Any

HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))

PROMPT_MOBILE_PATH = HUB_ROOT / "PROMPT_PHD_MOBILE_IA_OTIMIZADA.md"
REPORT_PATH = HUB_ROOT / "data" / "laudo_mobile_clickup_foguete_nasa.json"
DUCKDB_PATH = HUB_ROOT / "data" / "clickup_lightspeed.duckdb"

DEFAULT_TARGETS = (
    "192.168.0.71:41229",
    "192.168.0.71:5555",
)

CORE_PACKAGES = (
    "co.mangotechnologies.clickup",
    "com.clickup.max",
    "com.google.android.webview",
    "com.android.chrome",
)

AI_AUX_PACKAGES = (
    "com.openai.chatgpt",
    "ai.perplexity.app.android",
)


def _run_cmd(args: list[str], timeout: int = 15) -> tuple[int, str, str]:
    """Executa subprocesso retornando (returncode, stdout, stderr)."""
    try:
        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout after {timeout}s"
    except FileNotFoundError as exc:
        return 127, "", str(exc)


def _run_adb(serial: str, adb_args: list[str], timeout: int = 30) -> tuple[int, str, str]:
    """Executa comando adb direcionado ao serial exato."""
    return _run_cmd(["adb", "-s", serial, *adb_args], timeout=timeout)


def get_local_lan_ip() -> str:
    """Detecta o IP local da workstation na rede Wi-Fi/Ethernet física (ex: 192.168.x.x)."""
    rc, out, _ = _run_cmd(["ip", "-4", "-o", "addr", "show"], timeout=3)
    if rc == 0:
        for line in out.splitlines():
            if any(v in line for v in ("CloudflareWARP", "docker", "veth", "br-", "tun", "wg")):
                continue
            match = re.search(r"inet\s+(192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+)", line)
            if match:
                return match.group(1)

    rc, out, _ = _run_cmd(["ip", "-4", "route", "show", "default"], timeout=3)
    if rc == 0 and "src" in out:
        parts = out.split()
        if "src" in parts:
            idx = parts.index("src")
            if idx + 1 < len(parts):
                return parts[idx + 1]
    return "127.0.0.1"



def check_local_proxy(url: str = "http://127.0.0.1:8123/health") -> dict[str, Any]:
    """Verifica saude do proxy ClickUp Brain local HTTP/2 e PWA movel."""
    lan_ip = get_local_lan_ip()
    health_res = {"reachable": False}
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            health_res = {"reachable": True, "http_status": resp.status, "payload": payload}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        health_res = {"reachable": False, "error": str(exc)}

    mobile_pwa_url = f"http://{lan_ip}:8123/mobile"
    pwa_ok = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:8123/mobile", timeout=3) as resp:
            pwa_ok = resp.status == 200
    except Exception:
        pass

    return {
        "health": health_res,
        "mobile_pwa_ready": pwa_ok,
        "lan_ip": lan_ip,
        "mobile_pwa_url": mobile_pwa_url,
    }


def discover_adb_device(explicit_target: str | None = None) -> dict[str, Any]:
    """Descobre dispositivo Android realmente conectado em estado 'device'."""
    rc, out, err = _run_cmd(["adb", "devices", "-l"], timeout=8)
    if rc != 0:
        return {"online": False, "reason": err or "adb unavailable", "devices": []}

    online_devices: list[dict[str, str]] = []
    for line in out.splitlines()[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            model_match = re.search(r"model:(\S+)", line)
            online_devices.append(
                {
                    "serial": parts[0],
                    "model": model_match.group(1) if model_match else "unknown",
                    "raw": line,
                }
            )

    if online_devices:
        chosen = online_devices[0]
        if explicit_target:
            for dev in online_devices:
                if dev["serial"] == explicit_target:
                    chosen = dev
                    break
        return {"online": True, "serial": chosen["serial"], "devices": online_devices}

    # Tenta mDNS / target explicito apenas se rapido
    candidates: list[str] = []
    if explicit_target:
        candidates.append(explicit_target)
    _, mdns_out, _ = _run_cmd(["adb", "mdns", "services"], timeout=5)
    for line in mdns_out.splitlines():
        ip_port = re.search(r"(\d+\.\d+\.\d+\.\d+:\d+)", line)
        if ip_port and ip_port.group(1) not in candidates:
            candidates.append(ip_port.group(1))
    if not explicit_target:
        for t in DEFAULT_TARGETS:
            if t not in candidates:
                candidates.append(t)

    for target in candidates:
        c_rc, c_out, _ = _run_cmd(["adb", "connect", target], timeout=3)
        if c_rc == 0 and ("connected to" in c_out.lower() or "already connected" in c_out.lower()):
            _, dev_out, _ = _run_cmd(["adb", "devices", "-l"], timeout=5)
            for line in dev_out.splitlines()[1:]:
                parts = line.strip().split()
                if len(parts) >= 2 and parts[0] == target and parts[1] == "device":
                    return {
                        "online": True,
                        "serial": target,
                        "devices": [{"serial": target, "model": "wifi-adb", "raw": line.strip()}],
                    }

    return {"online": False, "reason": "no authorized USB/Wi-Fi ADB device online", "devices": []}


def get_device_telemetry(serial: str) -> dict[str, Any]:
    """Coleta telemetria real de hardware e SO do dispositivo conectado."""
    props = {}
    for key in (
        "ro.product.model",
        "ro.board.platform",
        "ro.build.version.release",
        "ro.build.version.sdk",
    ):
        _, val, _ = _run_adb(serial, ["shell", "getprop", key], timeout=8)
        props[key] = val

    _, df_out, _ = _run_adb(serial, ["shell", "df", "-h", "/data"], timeout=8)
    _, batt_out, _ = _run_adb(serial, ["shell", "dumpsys", "battery"], timeout=8)
    temp_c = None
    level = None
    for ln in batt_out.splitlines():
        ln_s = ln.strip()
        if ln_s.startswith("temperature:"):
            try:
                temp_c = int(ln_s.split(":", 1)[1].strip()) / 10.0
            except ValueError:
                pass
        elif ln_s.startswith("level:"):
            try:
                level = int(ln_s.split(":", 1)[1].strip())
            except ValueError:
                pass

    return {
        "serial": serial,
        "model": props.get("ro.product.model", ""),
        "platform": props.get("ro.board.platform", ""),
        "android_release": props.get("ro.build.version.release", ""),
        "sdk": props.get("ro.build.version.sdk", ""),
        "battery_pct": level,
        "battery_temp_c": temp_c,
        "storage_data": df_out.splitlines()[-1] if df_out else "",
    }


def list_installed_targets(serial: str) -> list[str]:
    """Filtra apenas pacotes-alvo efetivamente instalados no aparelho."""
    _, pkg_out, _ = _run_adb(serial, ["shell", "pm", "list", "packages"], timeout=15)
    installed = {ln.replace("package:", "").strip() for ln in pkg_out.splitlines() if ln.strip()}
    return [pkg for pkg in (*CORE_PACKAGES, *AI_AUX_PACKAGES) if pkg in installed]


def optimize_packages(serial: str, packages: list[str], aot_timeout: int = 90) -> dict[str, Any]:
    """Aplica AOT speed, standby active, background allow, Doze whitelist e cache trim."""
    results: dict[str, Any] = {}
    for pkg in packages:
        is_primary = pkg in ("co.mangotechnologies.clickup", "com.clickup.max")
        aot_rc, aot_out, aot_err = _run_adb(
            serial,
            ["shell", "cmd", "package", "compile", "-m", "speed", "-f", pkg],
            timeout=aot_timeout,
        )
        pkg_report: dict[str, Any] = {
            "aot_speed": "ok" if aot_rc == 0 else f"rc={aot_rc} {aot_err or aot_out}",
        }

        if is_primary:
            for label, cmd in (
                ("standby_active", ["shell", "am", "set-standby-bucket", pkg, "active"]),
                ("run_in_bg", ["shell", "cmd", "appops", "set", pkg, "RUN_IN_BACKGROUND", "allow"]),
                ("run_any_bg", ["shell", "cmd", "appops", "set", pkg, "RUN_ANY_IN_BACKGROUND", "allow"]),
                ("doze_whitelist", ["shell", "dumpsys", "deviceidle", "whitelist", f"+{pkg}"]),
                ("cache_purge", ["shell", "rm", "-rf", f"/sdcard/Android/data/{pkg}/cache/*"]),
            ):
                c_rc, c_out, c_err = _run_adb(serial, cmd, timeout=15)
                pkg_report[label] = "ok" if c_rc == 0 else f"rc={c_rc} {c_err or c_out}"

        results[pkg] = pkg_report

    trim_rc, trim_out, trim_err = _run_adb(
        serial, ["shell", "pm", "trim-caches", "999G"], timeout=25
    )
    results["_global_trim_caches"] = "ok" if trim_rc == 0 else f"rc={trim_rc} {trim_err or trim_out}"
    return results


def apply_system_tuning(serial: str, enable_dns_dot: bool = False) -> dict[str, str]:
    """Aplica escala de animacao ultra-rapida, TCP IW60, Freezer e DNS DoT opcional."""
    commands: dict[str, list[str]] = {
        "window_animation_scale": ["shell", "settings", "put", "global", "window_animation_scale", "0.25"],
        "transition_animation_scale": ["shell", "settings", "put", "global", "transition_animation_scale", "0.25"],
        "animator_duration_scale": ["shell", "settings", "put", "global", "animator_duration_scale", "0.50"],
        "tcp_default_init_rwnd": ["shell", "settings", "put", "global", "tcp_default_init_rwnd", "60"],
        "cached_apps_freezer": ["shell", "settings", "put", "global", "cached_apps_freezer", "enabled"],
    }
    if enable_dns_dot:
        commands["private_dns_mode"] = ["shell", "settings", "put", "global", "private_dns_mode", "hostname"]
        commands["private_dns_specifier"] = [
            "shell",
            "settings",
            "put",
            "global",
            "private_dns_specifier",
            "one.one.one.one",
        ]

    status: dict[str, str] = {}
    for key, cmd in commands.items():
        rc, _, err = _run_adb(serial, cmd, timeout=10)
        status[key] = "ok" if rc == 0 else f"rc={rc} {err}"
    return status


def push_mobile_prompt(serial: str) -> dict[str, str]:
    """Envia PROMPT_PHD_MOBILE_IA_OTIMIZADA.md atualizado para /sdcard/Download."""
    if not PROMPT_MOBILE_PATH.exists():
        return {"status": "missing_local_prompt"}
    remote = "/sdcard/Download/PROMPT_PHD_MOBILE_IA_OTIMIZADA.md"
    rc, out, err = _run_adb(serial, ["push", str(PROMPT_MOBILE_PATH), remote], timeout=20)
    return {"status": "ok" if rc == 0 else f"rc={rc} {err or out}", "remote_path": remote}


def benchmark_clickup_cold_start(serial: str, pkg: str = "co.mangotechnologies.clickup") -> dict[str, Any]:
    """Mede cold-start real via am force-stop + am start -W."""
    rc_res, activity, err_res = _run_adb(
        serial, ["shell", "cmd", "package", "resolve-activity", "--brief", pkg], timeout=10
    )
    if rc_res != 0 or "/" not in activity:
        return {"status": "resolve_failed", "detail": err_res or activity}

    component = activity.splitlines()[-1].strip()
    _run_adb(serial, ["shell", "am", "force-stop", pkg], timeout=10)
    rc_start, start_out, start_err = _run_adb(
        serial, ["shell", "am", "start", "-W", "-n", component], timeout=35
    )
    if rc_start != 0:
        return {"status": "start_failed", "component": component, "detail": start_err or start_out}

    metrics: dict[str, Any] = {"status": "ok", "component": component}
    for line in start_out.splitlines():
        if line.startswith("TotalTime:") or line.startswith("WaitTime:"):
            k, v = line.split(":", 1)
            try:
                metrics[k.strip()] = int(v.strip())
            except ValueError:
                metrics[k.strip()] = v.strip()
    return metrics


def persist_duckdb_log(telemetry: dict[str, Any], pkg_count: int, status: str) -> str:
    """Registra execução no clickup_lightspeed.duckdb sem falhar em ambiente sem DuckDB."""
    try:
        import duckdb

        DUCKDB_PATH.parent.mkdir(parents=True, exist_ok=True)
        con = duckdb.connect(str(DUCKDB_PATH))
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS mobile_optimizations (
                device VARCHAR,
                model VARCHAR,
                packages_optimized INT,
                status VARCHAR,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        con.execute(
            "INSERT INTO mobile_optimizations (device, model, packages_optimized, status) VALUES (?, ?, ?, ?)",
            [
                telemetry.get("serial", "offline"),
                telemetry.get("model", "motorola edge 60 neo"),
                pkg_count,
                status,
            ],
        )
        con.close()
        return "ok"
    except Exception as exc:
        return f"skipped: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Otimizador Foguete NASA para ClickUp & Brain MAX no Motorola Edge 60 Neo."
    )
    parser.add_argument("--check", action="store_true", help="Somente diagnostico de prontidao.")
    parser.add_argument("--target", default=None, help="Serial USB ou IP:PORTA ADB Wi-Fi.")
    parser.add_argument("--dns-dot", action="store_true", help="Configura Private DNS Cloudflare (one.one.one.one).")
    parser.add_argument("--aot-timeout", type=int, default=90, help="Timeout em segundos por pacote ART.")
    args = parser.parse_args()

    proxy_status = check_local_proxy()
    discovery = discover_adb_device(explicit_target=args.target)

    if not discovery["online"] or args.check:
        mode = "check_offline" if not discovery["online"] else "check_online"
        telemetry = get_device_telemetry(discovery["serial"]) if discovery["online"] else {}
        packages = list_installed_targets(discovery["serial"]) if discovery["online"] else []
        report = {
            "timestamp": datetime.now(UTC).isoformat(),
            "mode": mode,
            "proxy_8123": proxy_status,
            "adb_discovery": discovery,
            "telemetry": telemetry,
            "target_packages_present": packages,
            "prompt_mobile_ready": PROMPT_MOBILE_PATH.exists(),
            "pair_instructions": [
                f"1) PWA Mobile Pocket Rocket: Abra no Chrome do celular: {proxy_status['mobile_pwa_url']} (Talk to Text nativo por voz!)",
                "2) Depuração USB/Wi-Fi: No Motorola Edge 60 Neo: Opcoes de desenvolvedor -> Depuracao USB / Depuracao por Wi-Fi",
                "3) Pareamento rápido: 'adb pair <IP>:<PORTA_PAREAMENTO>' seguido de 'adb connect <IP>:<PORTA>'",
                "4) Aceleração Total AOT: .venv/bin/python3 scripts/otimizar_clickup_mobile_foguete_nasa.py --dns-dot",
            ],
        }
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    serial = discovery["serial"]
    telemetry = get_device_telemetry(serial)
    installed = list_installed_targets(serial)
    pkg_results = optimize_packages(serial, installed, aot_timeout=args.aot_timeout)
    sys_tuning = apply_system_tuning(serial, enable_dns_dot=args.dns_dot)
    prompt_push = push_mobile_prompt(serial)
    cold_start = (
        benchmark_clickup_cold_start(serial, "co.mangotechnologies.clickup")
        if "co.mangotechnologies.clickup" in installed
        else {"status": "not_installed"}
    )
    duck_status = persist_duckdb_log(telemetry, len(installed), "ROCKET_NASA_APPLIED")

    report = {
        "timestamp": datetime.now(UTC).isoformat(),
        "mode": "applied_online",
        "proxy_8123": proxy_status,
        "telemetry": telemetry,
        "packages_optimized": pkg_results,
        "system_tuning": sys_tuning,
        "prompt_push": prompt_push,
        "clickup_cold_start_ms": cold_start,
        "duckdb_log": duck_status,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
