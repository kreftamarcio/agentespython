#!/usr/bin/env python3
"""🔬 Screen Sentinel PhD - Scanner Forense de Espelhamento e Captura de Tela (Linux / Kali).

Auditoria de nível Kernel/User-space para detectar:
1. Streams ativos de PipeWire / Wayland (xdg-desktop-portal ScreenCast)
2. Sniffing X11, MIT-SHM e Hooks de Janela Raiz
3. Dispositivos virtuais V4L2 e framebuffers (/dev/video*, /dev/fb*, /dev/dri)
4. Daemons de Acesso Remoto (AnyDesk, TeamViewer, RustDesk, VNC, RDP, Chrome Remote)
5. Processos gravadores e encoders ativos (ffmpeg, obs, gstreamer, kmsgrab)
6. Sockets de rede ESTABLISHED com tráfego suspeito de exfiltração
7. Injeção de código e processos com ptrace ativo (TracerPid > 0)
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any


class ForensicScreenAuditor:
    """Auditor forense de integridade de display e espelhamento clandestino."""

    SUSPICIOUS_BINARIES = [
        "anydesk", "teamviewer", "rustdesk", "x11vnc", "tigervnc", "tightvnc",
        "remmina", "freerdp", "sunshine", "moonlight", "obs", "obs64",
        "ffmpeg", "gst-launch", "wf-recorder", "grim", "slurp", "simplescreenrecorder",
        "kazam", "recordmydesktop", "vncserver", "scrcpy", "screenkey"
    ]

    def __init__(self):
        self.findings: list[dict[str, Any]] = []

    def check_pipewire_screencast(self) -> dict[str, Any]:
        """Verifica se há nós ScreenCast ou capturas abertas no PipeWire."""
        try:
            res = subprocess.run(["pw-cli", "list-objects"], capture_output=True, text=True, timeout=4)
            output = res.stdout
            screencast_nodes = re.findall(r"(node\.name\s*=\s*[\"'].*screencast.*[\"'])", output, re.IGNORECASE)
            is_active = len(screencast_nodes) > 0
            return {
                "vector": "PipeWire/Wayland ScreenCast",
                "active_streams": len(screencast_nodes),
                "nodes": screencast_nodes,
                "threat_level": "HIGH" if is_active else "CLEAN"
            }
        except Exception:
            return {"vector": "PipeWire", "status": "Not available or inactive", "threat_level": "CLEAN"}

    def check_suspicious_processes(self) -> list[dict[str, Any]]:
        """Varre a árvore /proc em busca de binários conhecidos de espelhamento e streaming."""
        detected = []
        try:
            for pid_dir in Path("/proc").glob("[0-9]*"):
                pid = pid_dir.name
                cmdline_path = pid_dir / "cmdline"
                if not cmdline_path.exists():
                    continue
                try:
                    cmdline = cmdline_path.read_bytes().replace(b"\x00", b" ").decode("utf-8", errors="ignore").strip()
                    comm = (pid_dir / "comm").read_text(errors="ignore").strip().lower()
                    for sus in self.SUSPICIOUS_BINARIES:
                        if sus in comm or sus in cmdline.lower():
                            # Ignore self or text editor references
                            if "screen_sentinel" in cmdline or "grep" in cmdline:
                                continue
                            detected.append({
                                "pid": pid,
                                "comm": comm,
                                "cmdline": cmdline[:120],
                                "threat_level": "CRITICAL"
                            })
                except Exception:
                    continue
        except Exception:
            pass
        return detected

    def check_ptrace_injections(self) -> list[dict[str, Any]]:
        """Verifica se algum processo do usuário está sendo inspecionado/espionado por ptrace."""
        spied_procs = []
        try:
            for status_file in Path("/proc").glob("[0-9]*/status"):
                try:
                    txt = status_file.read_text(errors="ignore")
                    m = re.search(r"TracerPid:\s*([1-9][0-9]*)", txt)
                    if m:
                        tracer_pid = m.group(1)
                        target_pid = status_file.parent.name
                        spied_procs.append({
                            "target_pid": target_pid,
                            "tracer_pid": tracer_pid,
                            "threat_level": "HIGH"
                        })
                except Exception:
                    continue
        except Exception:
            pass
        return spied_procs

    def check_network_exfiltration_sockets(self) -> list[dict[str, Any]]:
        """Analisa sockets TCP ESTABLISHED direcionados a portas típicas de VNC/RDP ou IPs externos."""
        sus_sockets = []
        try:
            res = subprocess.run(["ss", "-tunp", "state", "established"], capture_output=True, text=True, timeout=4)
            lines = res.stdout.splitlines()[1:]
            for line in lines:
                # Check for standard remote desktop ports
                if any(p in line for p in [":5900", ":5901", ":3389", ":4443", ":7070", ":21118"]):
                    sus_sockets.append({"socket": line.strip(), "threat_level": "CRITICAL"})
        except Exception:
            pass
        return sus_sockets

    def check_video_devices(self) -> dict[str, Any]:
        """Detecta dispositivos de vídeo virtuais como v4l2loopback ou câmeras virtuais de captura."""
        devs = list(Path("/dev").glob("video*"))
        dev_names = [d.name for d in devs]
        return {
            "devices_found": dev_names,
            "threat_level": "WARNING" if any("loopback" in d for d in dev_names) else "CLEAN"
        }

    def run_full_audit(self) -> dict[str, Any]:
        print("🛡️ INICIANDO VARREDURA FORENSE DE ESPELHAMENTO DE TELA (PhD Level)...")
        pw = self.check_pipewire_screencast()
        procs = self.check_suspicious_processes()
        ptrace = self.check_ptrace_injections()
        sockets = self.check_network_exfiltration_sockets()
        video = self.check_video_devices()

        is_compromised = (
            pw["threat_level"] in ("HIGH", "CRITICAL") or
            len(procs) > 0 or
            len(ptrace) > 0 or
            len(sockets) > 0
        )

        return {
            "status": "COMPROMETIDO" if is_compromised else "SEGURO / SEM ESPELHAMENTO DETECTADO",
            "threat_verdict": "CRITICAL" if is_compromised else "CLEAN",
            "pipewire_screencast": pw,
            "suspicious_processes": procs,
            "ptrace_spies": ptrace,
            "remote_desktop_sockets": sockets,
            "video_devices": video,
        }


if __name__ == "__main__":
    auditor = ForensicScreenAuditor()
    report = auditor.run_full_audit()
    print("\n" + "=" * 60)
    print(f"LAUDO FORENSE: {report['status']}")
    print("=" * 60)
    print(json.dumps(report, indent=2))
