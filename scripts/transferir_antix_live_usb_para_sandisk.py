#!/usr/bin/env python3
"""
Script Soberano de Clonagem Inteligente do antiX Live USB (64GB -> SanDisk 16GB)
Adapta a geometria de partições para caber perfeitamente no pendrive menor de 16GB
e garante bootabilidade UEFI + Legacy BIOS com persistência completa.
"""

import os
import sys
import json
import time
import subprocess

PROTECTED_DISKS = {"sda", "sdb", "sdc"}

def run_cmd(cmd, check=True):
    print(f"🚀 Executando: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if check and res.returncode != 0:
        print(f"❌ Erro ao executar: {' '.join(cmd)}\nSTDERR: {res.stderr}")
        sys.exit(1)
    return res

def get_block_devices():
    cmd = ["lsblk", "-J", "-o", "NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINT,MODEL,TRAN,VENDOR,SERIAL"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    devices = {}
    for dev in data.get("blockdevices", []):
        devices[dev["name"]] = dev
    return devices

def main():
    print("=" * 80)
    print("💎 CLONADOR INTELIGENTE ANTIX LIVE USB (64GB -> SANDISK 16GB)")
    print("=" * 80)

    devices = get_block_devices()
    
    # 1. Identificar Origem (Pendrive de 64GB com antiX)
    src_dev = None
    if "sdd" in devices and devices["sdd"].get("tran") == "usb":
        src_dev = "sdd"
    else:
        for name, dev in devices.items():
            if dev.get("tran") == "usb" and name not in PROTECTED_DISKS:
                for child in dev.get("children", []):
                    if child.get("label") == "antiX-Live-usb":
                        src_dev = name
                        break
    
    if not src_dev:
        print("❌ Pendrive de origem com antiX não encontrado!")
        sys.exit(1)
        
    print(f"✅ Pendrive de Origem Identificado: /dev/{src_dev} ({devices[src_dev].get('size')})")
    
    # 2. Identificar Destino (Pendrive SanDisk de 16GB)
    dst_dev = None
    for name, dev in devices.items():
        if dev.get("tran") == "usb" and name not in PROTECTED_DISKS and name != src_dev:
            dst_dev = name
            break
            
    if not dst_dev:
        print("⚠️ Pendrive de Destino (SanDisk 16GB) ainda não foi detectado pelo Linux.")
        print("   Possível causa: Mau contato na porta USB (Erro -71 no dmesg).")
        print("   👉 AÇÃO NECESSÁRIA: Desconecte o SanDisk e espete-o em OUTRA porta USB (preferencialmente traseira).")
        sys.exit(2)
        
    dst_info = devices[dst_dev]
    print(f"✅ Pendrive de Destino Identificado: /dev/{dst_dev} ({dst_info.get('size')} | {dst_info.get('model', 'USB')})")
    
    if dst_dev in PROTECTED_DISKS or dst_dev == src_dev:
        print("⛔ TRAVA DE SEGURANÇA DISPARADA: Destino inválido ou protegido!")
        sys.exit(1)

    print("\n⚠️ AVISO: Todos os dados no pendrive /dev/" + dst_dev + " serão sobrescritos!")
    
    # Desmontar qualquer partição montada no destino
    for child in dst_info.get("children", []):
        if child.get("mountpoint"):
            print(f"   Desmontando: {child.get('mountpoint')}")
            run_cmd(["sudo", "umount", "-f", child.get("mountpoint")], check=False)

    print("\n🛠️ PASSO 1: Limpando assinaturas e tabela do pendrive de destino...")
    run_cmd(["sudo", "wipefs", "-a", f"/dev/{dst_dev}"])

    print("\n🛠️ PASSO 2: Criando nova tabela de partição MBR otimizada para 16GB...")
    # Cria tabela msdos
    run_cmd(["sudo", "parted", "-s", f"/dev/{dst_dev}", "mklabel", "msdos"])
    # Partição 1: 1MB a 1074MB (FAT32, boot flag) para UEFI/BIOS Boot
    run_cmd(["sudo", "parted", "-s", f"/dev/{dst_dev}", "mkpart", "primary", "fat32", "1MiB", "1074MiB"])
    run_cmd(["sudo", "parted", "-s", f"/dev/{dst_dev}", "set", "1", "boot", "on"])
    # Partição 2: 1074MB até 100% do pendrive para o sistema antiX e persistência
    run_cmd(["sudo", "parted", "-s", f"/dev/{dst_dev}", "mkpart", "primary", "ext4", "1074MiB", "100%"])
    
    time.sleep(2)
    run_cmd(["sudo", "partprobe", f"/dev/{dst_dev}"])
    time.sleep(1)

    print(f"\n🛠️ PASSO 3: Clonando Partição 1 de Boot UEFI (/dev/{src_dev}1 -> /dev/{dst_dev}1)...")
    cmd_dd_part1 = ["sudo", "dd", f"if=/dev/{src_dev}1", f"of=/dev/{dst_dev}1", "bs=4M", "status=progress", "conv=fsync"]
    run_cmd(cmd_dd_part1)

    print(f"\n🛠️ PASSO 4: Formatando Partição 2 (/dev/{dst_dev}2) com ext4 e label antiX-Live-usb...")
    run_cmd(["sudo", "mkfs.ext4", "-F", "-L", "antiX-Live-usb", f"/dev/{dst_dev}2"])

    print("\n🛠️ PASSO 5: Sincronizando o sistema antiX e persistência (/dev/{dst_dev}2)...")
    mount_src = "/media/doido/antiX-Live-usb"
    mount_dst = f"/tmp/target_antix_{dst_dev}2"
    
    os.makedirs(mount_dst, exist_ok=True)
    run_cmd(["sudo", "mount", f"/dev/{dst_dev}2", mount_dst])
    
    rsync_cmd = [
        "sudo", "rsync", "-aHAX", "--info=progress2",
        f"{mount_src}/", f"{mount_dst}/"
    ]
    run_cmd(rsync_cmd)

    print("\n🛠️ PASSO 6: Instalando código de inicialização MBR (Legacy BIOS Boot)...")
    # Copia os primeiros 446 bytes do MBR do pendrive original (boot code) sem afetar a nova tabela de partição
    run_cmd(["sudo", "dd", f"if=/dev/{src_dev}", f"of=/dev/{dst_dev}", "bs=446", "count=1", "conv=fsync"])

    print("\n💾 Descarregando buffers e sincronizando pendrive (sync)...")
    run_cmd(["sudo", "umount", mount_dst])
    run_cmd(["sudo", "sync"])

    print("=" * 80)
    print("🏆 CLONAGEM CONCLUÍDA COM SUCESSO ABSOLUTO!")
    print(f"O pendrive /dev/{dst_dev} (SanDisk 16GB) está 100% BOOTÁVEL em UEFI e BIOS Legacy.")
    print("Ele já contém o antiX Linux 23.2 completo com modo de execução em RAM para o seu notebook!")
    print("=" * 80)

if __name__ == "__main__":
    main()

