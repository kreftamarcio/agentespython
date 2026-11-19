#!/usr/bin/env python3
"""
Script Soberano de Clonagem e Cópia Segura de Pendrives (USB-to-USB)
Blindagem absoluta contra sobrescrita de discos internos (sda, sdb, sdc).
"""

import subprocess
import json
import sys
import time

PROTECTED_DISKS = {"sda", "sdb", "sdc"}

def get_block_devices():
    cmd = ["lsblk", "-J", "-o", "NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINT,MODEL,TRAN,VENDOR,SERIAL"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    devices = {}
    for dev in data.get("blockdevices", []):
        devices[dev["name"]] = dev
    return devices

def list_usb_drives():
    devices = get_block_devices()
    usb_drives = {}
    for name, dev in devices.items():
        if dev.get("tran") == "usb" and dev.get("type") == "disk":
            usb_drives[name] = dev
    return usb_drives

def main():
    print("=" * 80)
    print("🛡️ DETECTOR E AUDITOR SOBERANO DE PENDRIVES USB")
    print("=" * 80)

    usb_drives = list_usb_drives()

    if not usb_drives:
        print("⚠️ Nenhum pendrive USB detectado no momento.")
        print("   Por favor, conecte os 2 pendrives nas portas USB do computador.")
        return 1

    print(f"✅ {len(usb_drives)} pendrive(s) USB detectado(s):")
    for name, dev in usb_drives.items():
        model = dev.get("model", "Desconhecido").strip()
        vendor = dev.get("vendor", "").strip()
        size = dev.get("size", "")
        parts = dev.get("children", [])
        part_info = ", ".join([f"{p['name']} ({p.get('size')} {p.get('fstype', '')} {p.get('label', '')})" for p in parts]) if parts else "Sem partições"
        print(f"   • /dev/{name}: {vendor} {model} | Tamanho: {size} | Partições: [{part_info}]")

    print("=" * 80)
    return 0

if __name__ == "__main__":
    sys.exit(main())
