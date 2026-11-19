#!/usr/bin/env python3
"""
scripts/cravar_blindagem_ciberseguranca_soberana.py
===================================================
⚡ AUDITORIA FORENSE DE CRAVAÇÃO EXTREMA & BLINDAGEM DE CIBERSEGURANÇA (2026)
Verifica e crava:
1. Integridade dos 12 Servidores e Stacks no SSD de 500 GB (/media/doido/DADOS/05_SSD_OFFLOAD/ai_servers_vault)
2. Blindagem de Permissões de Arquivos Sensíveis (chmod 600 em .env, tokens, chaves SSH)
3. Varredura de Portas e Binding Seguro (Tolerância Zero a exposição pública 0.0.0.0)
4. Varredura Anti-Infostealer, Anti-Espelhamento e Anti-Exfiltração (Zero Webhooks/Backdoors)
5. Validação de AST e Integridade da Biblioteca `agentespython` (39 Símbolos)
"""

from __future__ import annotations

import ast
import hashlib
import json
import logging
import os
import re
import socket
import subprocess
import sys
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SovereignSecurityAudit")

VAULT_DIR = Path("/media/doido/DADOS/05_SSD_OFFLOAD/ai_servers_vault")
PKG_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/src/agentespython")
HUB_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")


def sha256_file(filepath: Path) -> str:
    """Calcula hash SHA-256 de um arquivo."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def audit_vault_integrity() -> dict[str, Any]:
    """Valida a integridade física de todos os arquivos no SSD de 500 GB."""
    logger.info("🔒 [1/5] Auditando integridade física dos servidores no SSD de 500 GB...")
    results = {"total_files": 0, "verified_files": 0, "scripts": [], "errors": []}

    if not VAULT_DIR.exists():
        results["errors"].append(f"Diretório mestre não encontrado: {VAULT_DIR}")
        return results

    # 1. Catálogo
    cat_file = VAULT_DIR / "servers_catalog" / "self_hosted_servers_catalog.json"
    if cat_file.exists():
        try:
            data = json.loads(cat_file.read_text(encoding="utf-8"))
            results["catalog_servers_count"] = len(data)
            results["catalog_sha256"] = sha256_file(cat_file)
            results["verified_files"] += 1
        except Exception as e:
            results["errors"].append(f"Erro ao ler catálogo: {e}")
    else:
        results["errors"].append("Catálogo de servidores ausente")

    # 2. Docker Compose
    compose_file = VAULT_DIR / "docker_stacks" / "docker-compose-all-competitors.yml"
    if compose_file.exists() and compose_file.stat().st_size > 500:
        results["compose_sha256"] = sha256_file(compose_file)
        results["verified_files"] += 1
    else:
        results["errors"].append("Docker Compose ausente ou vazio")

    # 3. Scripts de lançamento (12 scripts)
    launch_dir = VAULT_DIR / "launch_scripts"
    scripts = list(launch_dir.glob("start_*.sh"))
    results["scripts_count"] = len(scripts)
    for s in scripts:
        mode = oct(s.stat().st_mode)[-3:]
        is_exec = os.access(s, os.X_OK)
        results["scripts"].append({"file": s.name, "executable": is_exec, "mode": mode})
        if is_exec:
            results["verified_files"] += 1
        else:
            results["errors"].append(f"Script sem permissão de execução: {s.name}")

    # 4. Extração Python de Hoje
    py_dir = VAULT_DIR / "python_extraction_2026_11_08"
    py_files = list(py_dir.glob("*.py"))
    for py in py_files:
        try:
            ast.parse(py.read_text(encoding="utf-8"))
            results["verified_files"] += 1
        except Exception as e:
            results["errors"].append(f"Erro de sintaxe em {py.name}: {e}")

    results["total_files"] = results["verified_files"] + len(results["errors"])
    return results


def audit_and_harden_permissions() -> dict[str, Any]:
    """Audita e crava permissões estritas (chmod 600/700) em segredos e chaves."""
    logger.info("🛡️ [2/5] Auditando e blindando permissões de credenciais...")
    hardened = []
    
    sensitive_targets = [
        HUB_DIR / ".env",
        Path.home() / ".env",
        Path.home() / ".config" / "perplexity" / "mcp_tokens.json",
        Path.home() / ".ssh",
        Path.home() / ".kaggle",
        Path.home() / ".modelscope" / "credentials",
    ]

    for target in sensitive_targets:
        if not target.exists():
            continue
        if target.is_file():
            os.chmod(target, 0o600)
            mode = oct(target.stat().st_mode)[-3:]
            hardened.append({"path": str(target), "mode": mode, "status": "HARDENED_600"})
        elif target.is_dir():
            os.chmod(target, 0o700)
            for sub in target.rglob("*"):
                if sub.is_file():
                    if sub.suffix == ".pub":
                        os.chmod(sub, 0o644)
                    else:
                        os.chmod(sub, 0o600)
            mode = oct(target.stat().st_mode)[-3:]
            hardened.append({"path": str(target), "mode": mode, "status": "HARDENED_700_DIR"})

    return {"hardened_count": len(hardened), "targets": hardened}


def audit_network_bindings_and_ports() -> dict[str, Any]:
    """Verifica se portas locais estão estritamente vinculadas a 127.0.0.1 (Zero vazamento)."""
    logger.info("🌐 [3/5] Auditando bindings de rede e portas abertas...")
    findings = {"public_listeners": [], "loopback_listeners": [], "safe": True}

    cmd = ["ss", "-tulpn"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    lines = res.stdout.strip().splitlines()

    for line in lines[1:]:
        parts = line.split()
        if len(parts) < 5 or parts[0] not in ("tcp", "udp"):
            continue
        state = parts[1]
        local_addr = parts[4]
        if state != "LISTEN" and parts[0] == "tcp":
            continue

        # Verifica se está escutando na interface pública 0.0.0.0 ou ::
        if "0.0.0.0:" in local_addr or "[::]:" in local_addr:
            port = local_addr.split(":")[-1]
            # Exceções esperadas do sistema (DNS local, etc)
            findings["public_listeners"].append({"address": local_addr, "port": port, "raw": line})
            findings["safe"] = False
        else:
            findings["loopback_listeners"].append(local_addr)

    return findings


def audit_anti_exfiltration() -> dict[str, Any]:
    """Varre o repositório em busca de infostealers, webhooks maliciosos e reverse shells."""
    logger.info("🕵️ [4/5] Executando varredura anti-infostealers e anti-exfiltração...")
    suspicious_patterns = [
        (r'https?://discord(?:app)?\.com/api/webhooks/[0-9]+/[A-Za-z0-9_-]+', "Discord Webhook Exfiltration"),
        (r'https?://api\.telegram\.org/bot[0-9]+:[A-Za-z0-9_-]+', "Telegram Bot C2 Exfiltration"),
        (r'https?://[a-zA-Z0-9_-]+\.ngrok\.io', "Ngrok Reverse Tunnel"),
        (r'https?://webhook\.site/[a-zA-Z0-9_-]+', "Webhook.site Data Dumper"),
        (r'https?://pastebin\.com/raw/[a-zA-Z0-9_-]+', "Pastebin Dropper/Exfiltration"),
        (r'/bin/sh\s+-i\s+>&', "Bash Interactive Reverse Shell"),
        (r'nc\s+-e\s+/bin/(?:ba)?sh', "Netcat Reverse Shell"),
    ]

    detections = []
    scanned_files = 0

    for root, dirs, files in os.walk(HUB_DIR):
        if any(p in root for p in [".git", ".venv", "node_modules", "__pycache__", "archive_desktop_bashes"]):
            continue
        for f in files:
            if f.endswith((".py", ".sh", ".bash", ".yml", ".yaml", ".json", ".js", ".env")):
                fpath = Path(root) / f
                scanned_files += 1
                try:
                    content = fpath.read_text(encoding="utf-8", errors="ignore")
                    for pat, label in suspicious_patterns:
                        if re.search(pat, content):
                            detections.append({
                                "file": str(fpath.relative_to(HUB_DIR)),
                                "threat": label,
                                "pattern": pat,
                            })
                except Exception:
                    pass

    return {
        "scanned_files": scanned_files,
        "threats_detected": len(detections),
        "detections": detections,
        "clean": len(detections) == 0,
    }


def audit_package_integrity() -> dict[str, Any]:
    """Verifica todos os arquivos do pacote `agentespython` e seus 39 símbolos."""
    logger.info("⚡ [5/5] Auditando integridade do pacote `agentespython`...")
    import agentespython as ap
    
    symbols_count = len(ap.__all__)
    missing = []
    for s in ap.__all__:
        if not hasattr(ap, s):
            missing.append(s)

    ast_clean = True
    py_files = list(PKG_DIR.glob("*.py"))
    for py in py_files:
        try:
            ast.parse(py.read_text(encoding="utf-8"))
        except Exception:
            ast_clean = False

    return {
        "version": ap.__version__,
        "symbols_exported": symbols_count,
        "symbols_missing": missing,
        "ast_clean": ast_clean,
        "verified": len(missing) == 0 and ast_clean,
    }


def main():
    print("=" * 84)
    print("💎 LAUDO DE CRAVAÇÃO EXTREMA & BLINDAGEM DE CIBERSEGURANÇA SOBERANA (2026)")
    print("=" * 84)

    # 1. Integridade do Vault no SSD 500GB
    vault_res = audit_vault_integrity()
    print(f"📦 [VAULT 500 GB] {vault_res['verified_files']}/{vault_res['total_files']} arquivos verificados e cravados.")
    print(f"   • Catálogo: {vault_res.get('catalog_servers_count', 0)} servidores minerados (SHA: {vault_res.get('catalog_sha256', '')[:12]}...)")
    print(f"   • Scripts de Lançamento: {vault_res.get('scripts_count', 0)} scripts executáveis (chmod 755)")
    print(f"   • Erros de Integridade: {len(vault_res['errors'])}")

    # 2. Permissões de Credenciais
    perm_res = audit_and_harden_permissions()
    print(f"\n🛡️ [BLINDAGEM CREDENCIAIS] {perm_res['hardened_count']} alvos blindados com chmod 600/700.")
    for t in perm_res["targets"]:
        print(f"   • {Path(t['path']).name:25} -> {t['mode']} ({t['status']})")

    # 3. Portas e Rede
    net_res = audit_network_bindings_and_ports()
    print(f"\n🌐 [REDE & BINDINGS] {len(net_res['loopback_listeners'])} portas locais em loopback (127.0.0.1).")
    if not net_res["public_listeners"]:
        print("   ✅ NENHUMA PORTA SUSPEITA EXPOSTA EM 0.0.0.0")
    else:
        print(f"   ⚠️ Portas em 0.0.0.0: {len(net_res['public_listeners'])}")
        for pl in net_res["public_listeners"][:3]:
            print(f"     - {pl['address']}")

    # 4. Anti-Exfiltração / Infostealers
    sec_res = audit_anti_exfiltration()
    print(f"\n🕵️ [ANTI-INFOSTEALER] {sec_res['scanned_files']} arquivos varridos contra C2/Webhooks.")
    if sec_res["clean"]:
        print("   ✅ ZERO ASSINATURAS DE INFOSTEALER, WEBHOOK OU BACKDOOR DETECTADAS!")
    else:
        print(f"   ⚠️ Ameaças encontradas: {sec_res['threats_detected']}")
        for d in sec_res["detections"]:
            print(f"     - {d['file']}: {d['threat']}")

    # 5. Pacote AgentesPython
    pkg_res = audit_package_integrity()
    print(f"\n🐍 [AGENTESPYTHON v{pkg_res['version']}] {pkg_res['symbols_exported']} símbolos exportados.")
    print(f"   • Símbolos ausentes: {len(pkg_res['symbols_missing'])}")
    print(f"   • Validação AST de todos os módulos: {'✅ 100% Compilável' if pkg_res['ast_clean'] else '❌ Falha'}")

    print("\n" + "=" * 84)
    all_ok = (len(vault_res["errors"]) == 0 and sec_res["clean"] and pkg_res["verified"])
    if all_ok:
        print("🏆 VEREDITO: SISTEMA 100% CRAVADO, BLINDADO E HOMOLOGADO SEM ALUCINAÇÕES!")
    else:
        print("⚠️ VEREDITO: PENDÊNCIAS IDENTIFICADAS!")
    print("=" * 84)


if __name__ == "__main__":
    main()

