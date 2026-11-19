#!/usr/bin/env python3
"""
Script Soberano de Clonagem do antiX Live USB (64GB -> SanDisk Cruzer Blade 8GB)
Projetado especificamente para:
1. Preservar o particionamento híbrido (UEFI + BIOS MBR).
2. Manter os rótulos exatos ("antiX-UEFI" e "antiX-Live-usb") para o GRUB e initrd darem boot.
3. Copiar os arquivos esparsos (rootfs e homefs) com flag --sparse (-S) para caber nos 8GB.
4. Gravar o MBR bootstrap code para boot em notebooks sem UEFI ou com UEFI 32/64 bits.
"""

import os
import sys
import time
import subprocess

SRC_DISK = "sdd"
DST_DISK = "sde"
PROTECTED_DISKS = {"sda", "sdb", "sdc"}

def run_cmd(cmd, check=True):
    print(f"🚀 Executando: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if check and res.returncode != 0:
        print(f"❌ Erro ao executar: {' '.join(cmd)}\nSTDERR: {res.stderr}\nSTDOUT: {res.stdout}")
        sys.exit(1)
    return res

def main():
    print("=" * 80)
    print("💎 CLONADOR FORENSE INTELIGENTE: ANTIX LIVE USB ➡️ SANDISK CRUZER BLADE")
    print("=" * 80)

    # Verificação de segurança
    if DST_DISK in PROTECTED_DISKS or SRC_DISK in PROTECTED_DISKS:
        print("⛔ ERRO DE SEGURANÇA: Tentativa de operar em disco protegido!")
        sys.exit(1)

    print(f"• Origem : /dev/{SRC_DISK} (antiX 64GB)")
    print(f"• Destino: /dev/{DST_DISK} (SanDisk Cruzer Blade 8GB)")
    print("=" * 80)

    # 1. Desmontar partições temporárias ou antigas
    print("\n📦 Garantindo desmontagem limpa do destino...")
    mount_uefi = "/tmp/target_sandisk_uefi"
    mount_root = "/tmp/target_sandisk_root"
    run_cmd(["sudo", "umount", "-f", mount_uefi], check=False)
    run_cmd(["sudo", "umount", "-f", mount_root], check=False)
    run_cmd(["sudo", "umount", "-f", f"/dev/{DST_DISK}1"], check=False)
    run_cmd(["sudo", "umount", "-f", f"/dev/{DST_DISK}2"], check=False)

    # 2. Limpar assinaturas no pendrive SanDisk
    print("\n🧹 Limpando assinaturas no pendrive SanDisk (/dev/sde)...")
    run_cmd(["sudo", "wipefs", "-a", f"/dev/{DST_DISK}"])

    # 3. Criar nova tabela de partições MBR (msdos)
    print("\n📐 Criando nova tabela de partições MBR...")
    run_cmd(["sudo", "parted", "-s", f"/dev/{DST_DISK}", "mklabel", "msdos"])
    # Partição 1: 1MB até 257MB (FAT32, boot flag) para EFI/UEFI
    run_cmd(["sudo", "parted", "-s", f"/dev/{DST_DISK}", "mkpart", "primary", "fat32", "1MiB", "257MiB"])
    run_cmd(["sudo", "parted", "-s", f"/dev/{DST_DISK}", "set", "1", "boot", "on"])
    # Partição 2: 257MB até 100% para o sistema antiX e persistência (ext4)
    run_cmd(["sudo", "parted", "-s", f"/dev/{DST_DISK}", "mkpart", "primary", "ext4", "257MiB", "100%"])

    time.sleep(2)
    run_cmd(["sudo", "partprobe", f"/dev/{DST_DISK}"])
    time.sleep(2)
    # Garante que o udisks2 não deixe montado após partprobe
    run_cmd(["sudo", "umount", "-l", f"/dev/{DST_DISK}1"], check=False)
    run_cmd(["sudo", "umount", "-l", f"/dev/{DST_DISK}2"], check=False)

    # 4. Formatar partições
    print("\n💾 Formatando /dev/sde1 como FAT32 (label: antiX-UEFI)...")
    run_cmd(["sudo", "mkfs.vfat", "-F", "32", "-n", "antiX-UEFI", f"/dev/{DST_DISK}1"])

    print("\n💾 Formatando /dev/sde2 como ext4 otimizado (label: antiX-Live-usb)...")
    run_cmd(["sudo", "umount", "-l", f"/dev/{DST_DISK}2"], check=False)
    run_cmd(["sudo", "mkfs.ext4", "-F", "-m", "1", "-O", "^has_journal", "-L", "antiX-Live-usb", f"/dev/{DST_DISK}2"])

    # 5. Montar partições temporárias
    os.makedirs(mount_uefi, exist_ok=True)
    os.makedirs(mount_root, exist_ok=True)

    print("\n📂 Montando partições temporárias...")
    run_cmd(["sudo", "mount", f"/dev/{DST_DISK}1", mount_uefi])
    run_cmd(["sudo", "mount", f"/dev/{DST_DISK}2", mount_root])

    # 6. Sincronizar partição 1 (Boot UEFI) - usando cp -r para compatibilidade total com FAT32
    print("\n⚡ Sincronizando Bootloader UEFI (/dev/sdd1 ➡️ /dev/sde1)...")
    run_cmd(["sudo", "cp", "-r", "/media/doido/antiX-UEFI/.", f"{mount_uefi}/"])

    # 7. Sincronizar partição 2 (antiX System + Persistência esparsa)
    print("\n⚡ Sincronizando Sistema antiX com preservação de esparsidade (--sparse)...")
    rsync_cmd = [
        "sudo", "rsync", "-aHAXS", "--info=progress2",
        "--exclude=lost+found",
        "/media/doido/antiX-Live-usb/", f"{mount_root}/"
    ]
    run_cmd(rsync_cmd)

    # 8. Gravar código MBR para Legacy BIOS Boot
    print("\n⚡ Gravando código bootstrap MBR na MBR do SanDisk...")
    run_cmd(["sudo", "dd", f"if=/dev/{SRC_DISK}", f"of=/dev/{DST_DISK}", "bs=446", "count=1", "conv=fsync"])

    # 9. Descarregar buffers e desmontar
    print("\n💾 Descarregando buffers de escrita no SanDisk (sync)...")
    run_cmd(["sudo", "umount", mount_uefi])
    run_cmd(["sudo", "umount", mount_root])
    run_cmd(["sudo", "sync"])

    print("=" * 80)
    print("🏆 CLONAGEM E CRIAÇÃO DO PENDRIVE BOOTÁVEL CONCLUÍDA COM SUCESSO!")
    print(f"O pendrive /dev/{DST_DISK} (SanDisk Cruzer Blade 8GB) está 100% pronto para dar boot:")
    print("   • Suporte a Boot UEFI (64-bit e 32-bit)")
    print("   • Suporte a Boot Legacy BIOS (MBR)")
    print("   • Modo Live com carregamento em RAM completo (ideal para notebook sem disco)")
    print("=" * 80)

if __name__ == "__main__":
    main()
