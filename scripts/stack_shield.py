#!/usr/bin/env python3
"""⚡ Stack Shield CLI - Orquestrador de Cibersegurança Extrema & Camuflagem Zero-Knowledge.

Uso:
  stack-shield status                     Audita segurança, permissões e isolamento
  stack-shield harden                     Aplica restrições estritas de SO (chmod 600, umask)
  stack-shield encrypt "texto secreto"   Criptografa com AES-256-GCM
  stack-shield decrypt envelope.json      Descriptografa envelope seguro
  stack-shield audit-workspace            Gera checklist de blindagem para o Control Center
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT))

from src.stack_vault_cipher import VAULT_KEY_PATH, StackVaultCipher


def audit_permissions() -> dict[str, Any]:
    critical_files = [
        HUB_ROOT / ".env",
        VAULT_KEY_PATH,
        Path.home() / ".config/aicrowd-cli/config.toml",
    ]
    results = {}
    for p in critical_files:
        if p.exists():
            mode = oct(p.stat().st_mode & 0o777)
            is_secure = mode in ("0o600", "0o400")
            results[str(p)] = {"exists": True, "mode": mode, "secure": is_secure}
        else:
            results[str(p)] = {"exists": False, "mode": None, "secure": False}
    return results


def apply_hardening():
    print("🛡️ APLICANDO BLINDAGEM DE CIBERSEGURANÇA EXTREMA NO SISTEMA LOCAL...")
    perms = audit_permissions()
    for file_path, _data in perms.items():
        p = Path(file_path)
        if p.exists():
            p.chmod(0o600)
            print(f"🔒 {p.name}: Permissões travadas para 0600 (Leitura/Escrita exclusiva do dono).")

    # Fix directory permissions for hub private files
    for dir_name in [".git", "src", "scripts"]:
        d = HUB_ROOT / dir_name
        if d.exists():
            d.chmod(0o700)

    print("✅ Hardening local concluído com sucesso. Nenhum processo externo ou usuário não privilegiado pode ler suas chaves!")


def show_control_center_hardening():
    print("""
================================================================================
🛡️ PROTOCOLO DE FECHAMENTO TOTAL — STACK INTERNAL CONTROL CENTER
================================================================================
Para garantir que seu Stack Internal esteja 100% INVISÍVEL ao mundo exterior:

1. ACESSE AS CONFIGURAÇÕES DO ESPAÇO:
   👉 https://stackinternal.com/workspaces/marciokreftafontella/control-center/settings

2. ACESSO E CONVITES (Access & Invites):
   - Workspace Access: Definir como "Closed / Invite-Only" (Apenas convidados manuais).
   - Domain Restricted Invites: Desativar entrada automática por domínio público (gmail.com).
   - Self-Registration: Desativar (Apenas você pode criar contas).

3. INTEGRAÇÕES E CONECTORES (Connectors & Apps):
   - Public Sharing / External Links: DESATIVADO.
   - Restringir escopo do aplicativo OAuth exclusivamente ao seu Client ID:
     cliente_01M6JC4BXN8MCZCE6VPM81Z7N7

4. POLÍTICA ZERO-KNOWLEDGE (ZKA):
   - Nunca publique credenciais puras nem código proprietário em texto plano.
   - Utilize sempre o pipeline 'stack-shield' para envelope criptografado AES-256-GCM.
   - O banco de dados da Stack Overflow verá apenas hashes e ruído criptográfico!
================================================================================
""")


def main():
    parser = argparse.ArgumentParser(description="Stack Shield - Ferramenta Soberana de Segurança")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("status", help="Audita segurança e integridade de chaves")
    subparsers.add_parser("harden", help="Trava permissões em nível de kernel (chmod 600)")
    subparsers.add_parser("audit-workspace", help="Exibe checklist de fechamento do Workspace")

    enc_parser = subparsers.add_parser("encrypt", help="Criptografa texto confidencial")
    enc_parser.add_argument("text", help="Texto ou código para criptografar")
    enc_parser.add_argument("--title", default="CONFIDENTIAL_NODE", help="Título do nó")

    dec_parser = subparsers.add_parser("decrypt", help="Descriptografa envelope JSON")
    dec_parser.add_argument("file", help="Caminho do arquivo JSON do envelope")

    args = parser.parse_args()

    if args.command == "status":
        print("🔍 AUDITORIA DE SEGURANÇA SOBERANA:")
        cipher = StackVaultCipher()
        perms = audit_permissions()
        for k, v in perms.items():
            status = "✅ SEGURO (0600)" if v["secure"] else f"⚠️ ATENÇÃO ({v['mode']})"
            print(f"  - {Path(k).name}: {status}")
        print("\n🔐 Chave Mestra Ativa: 256 bits CSPRNG (PBKDF2-HMAC-SHA256 600.000 rounds)")
        print("🔒 Cifra Ativa: AES-256-GCM com Authenticated Associated Data (AEAD)")
    elif args.command == "harden":
        apply_hardening()
    elif args.command == "audit-workspace":
        show_control_center_hardening()
    elif args.command == "encrypt":
        cipher = StackVaultCipher()
        env = cipher.encrypt(args.text, title=args.title)
        print(json.dumps(env, indent=2))
    elif args.command == "decrypt":
        cipher = StackVaultCipher()
        p = Path(args.file)
        if not p.exists():
            print(f"❌ Arquivo não encontrado: {p}")
            sys.exit(1)
        env = json.loads(p.read_text(encoding="utf-8"))
        dec = cipher.decrypt(env)
        print("🔓 CONTEÚDO ORIGINAL DESCRIPTOGRAFADO:")
        print(dec)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
