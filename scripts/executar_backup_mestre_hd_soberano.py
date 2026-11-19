#!/usr/bin/env python3
"""
scripts/executar_backup_mestre_hd_soberano.py
=============================================
⚡ SCRIPT DE BACKUP MESTRE INTEGRAL PARA O HD (PREPARAÇÃO DE MIGRAÇÃO LINUX 2026)
Salva 100% dos arquivos do SSD Pai (/media/doido/DADOS), do Hub de IA, projetos,
chaves, configurações e /home/doido no HD WD 500GB (/media/doido/HD_TURBO).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

HD_DEST = Path("/media/doido/HD_TURBO/BACKUP_SOBERANO_MIGRACAO_LINUX_2026")
DADOS_SRC = Path("/media/doido/DADOS")
HOME_SRC = Path("/home/doido")


def run_rsync(src: str, dst: str, exclude_list: list[str] | None = None) -> bool:
    cmd = ["sudo", "rsync", "-aHAX", "--delete"]
    if exclude_list:
        for ex in exclude_list:
            cmd.extend(["--exclude", ex])
    cmd.extend([src, dst])
    print(f"📦 Sincronizando: {src} -> {dst}...")
    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t0
    if res.returncode == 0:
        print(f"✅ Concluído em {dt:.1f}s!")
        return True
    else:
        print(f"⚠️ Erro no rsync ({src}): {res.stderr[:300]}")
        return False


def main():
    print("=" * 80)
    print("💎 INICIANDO BACKUP MESTRE INTEGRAL NO HD WD 500 GB (PRE-MIGRAÇÃO)")
    print("=" * 80)

    # 1. Criar diretório mestre no HD
    HD_DEST.mkdir(parents=True, exist_ok=True)
    subprocess.run(["sudo", "chown", "-R", "doido:doido", str(HD_DEST)], check=True)

    # 2. Backup de /media/doido/DADOS (Workspaces, Repositórios, Hub de IA)
    dest_dados = HD_DEST / "01_DADOS_E_HUB_WORKSPACE"
    dest_dados.mkdir(parents=True, exist_ok=True)
    run_rsync(f"{DADOS_SRC}/", f"{dest_dados}/", exclude_list=["lost+found", ".Trash-*"])

    # 3. Backup de /home/doido (Configs, Chaves, Documentos, IDEs)
    dest_home = HD_DEST / "02_HOME_USUARIO_E_CONFIGS"
    dest_home.mkdir(parents=True, exist_ok=True)
    run_rsync(f"{HOME_SRC}/", f"{dest_home}/", exclude_list=[
        ".cache",
        "GoogleDrive",
        "05_meu_hub_privado", # Já é symlink para DADOS que foi copiado no bloco 1
        ".Trash-*",
        "*.sock"
    ])

    # 4. Backup de Configurações Críticas do Sistema (/etc/fstab, sysctl, systemd, boot/efi)
    dest_sys = HD_DEST / "03_SISTEMA_E_BOOT_EFI"
    dest_sys.mkdir(parents=True, exist_ok=True)
    sys_files = [
        "/etc/fstab",
        "/etc/sysctl.d/999-sovereign-hard-dev-phd-turbo.conf",
        "/etc/systemd/system/sovereign-hard-dev-ultraturbo.service",
        "/boot/efi/B450MDS3HWIFI.F70c"
    ]
    for sf in sys_files:
        if os.path.exists(sf):
            subprocess.run(["sudo", "cp", "-a", sf, str(dest_sys)], check=False)
            print(f"   • Copiado: {sf}")

    # 5. Sincronizar buffers de disco
    print("\n💾 Descarregando buffers de escrita no HD mecânico (sync)...")
    subprocess.run(["sync"], check=True)

    # 6. Auditoria de Espaço e Integridade
    res_df = subprocess.run(["df", "-h", "/media/doido/HD_TURBO"], capture_output=True, text=True)
    res_du = subprocess.run(["sudo", "du", "-sh", str(HD_DEST)], capture_output=True, text=True)
    
    print("\n" + "=" * 80)
    print("🏆 LAUDO DE CONCLUSÃO DO BACKUP NO HD:")
    print(f"   • Tamanho do Backup Consolidado no HD: {res_du.stdout.strip()}")
    print(f"   • Status de Espaço do HD:\n{res_df.stdout.strip()}")
    print("=" * 80)


if __name__ == "__main__":
    main()

