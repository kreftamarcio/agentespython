#!/usr/bin/env python3
"""
Hugging Face Dual-Account Switcher & Health Verifier
Gerenciador soberano para as contas devdevdev12 e fkm1989.
"""

import os
import sys
from pathlib import Path

import requests

HF_TOKEN_FILE = Path.home() / ".cache" / "huggingface" / "token"
GIT_CREDENTIALS_FILE = Path.home() / ".git-credentials"

# Carregar tokens com segurança via ambiente para evitar exposição de segredos
ACCOUNTS = {
    "devdevdev12": {
        "space": "devdevdev12/dev",
        "token": os.getenv("HF_TOKEN_DEV12") or os.getenv("HF_TOKEN_DEVDEVDEV12", ""),
    },
    "fkm1989": {
        "space": "fkm1989/sovereign-dev",
        "token": os.getenv("HF_TOKEN_FKM1989", ""),
    },
}

def get_active_account():
    if not HF_TOKEN_FILE.exists():
        return None, None
    current_token = HF_TOKEN_FILE.read_text().strip()
    for user, data in ACCOUNTS.items():
        if data["token"] == current_token:
            return user, current_token
    return "unknown", current_token

def switch_to(user: str):
    if user not in ACCOUNTS:
        print(f"❌ Conta '{user}' desconhecida. Use: {list(ACCOUNTS.keys())}")
        return False
    token = ACCOUNTS[user]["token"]
    HF_TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    HF_TOKEN_FILE.write_text(token + "\n")
    HF_TOKEN_FILE.chmod(0o600)
    print(f"✅ Token ativo alternado com sucesso para: {user} (chmod 600 cravado)")
    return True

def audit_spaces():
    print("=" * 65)
    print("🛰️ AUDITORIA SOBERANA DOS SPACES HUGGING FACE (DUAL ACCOUNTS)")
    print("=" * 65)

    active_user, _ = get_active_account()
    print(f"📌 Conta ativa em ~/.cache/huggingface/token: [{active_user}]")
    print("-" * 65)

    all_ok = True
    for user, data in ACCOUNTS.items():
        space_name = data["space"]
        token = data["token"]
        headers = {"Authorization": f"Bearer {token}"}
        try:
            r = requests.get(f"https://huggingface.co/api/spaces/{space_name}", headers=headers, timeout=10)
            if r.status_code == 200:
                info = r.json()
                stage = info.get("runtime", {}).get("stage", "UNKNOWN")
                private = info.get("private", False)
                sdk = info.get("sdk", "UNKNOWN")
                print(f"✅ [{user}] Space: {space_name:<24} | Status: {stage:<8} | Privado: {private} | SDK: {sdk}")
            else:
                print(f"❌ [{user}] Space: {space_name:<24} | Erro HTTP: {r.status_code}")
                all_ok = False
        except Exception as e:
            print(f"⚠️ [{user}] Falha na conexão: {e}")
            all_ok = False

    print("=" * 65)
    return all_ok

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd in ("switch", "use"):
            if len(sys.argv) > 2:
                switch_to(sys.argv[2])
            else:
                print("Uso: hf_auth_switcher.py switch <devdevdev12|fkm1989>")
        elif cmd in ("status", "audit", "check"):
            audit_spaces()
        else:
            print(f"Comando desconhecido: {cmd}. Comandos disponíveis: status, switch <usuario>")
    else:
        audit_spaces()

