#!/usr/bin/env python3
"""
scripts/upload_curriculos_gdrive_mkfgemini.py
================================================================================
👑 UPLOAD PERICIAL DOS CURRÍCULOS SOBERANOS ATS 99+ PARA O GOOGLE DRIVE
Destinatário / Conta: mkfgemini@gmail.com (gdrive:)
================================================================================
"""

from __future__ import annotations

import os
import shutil
import subprocess
import zipfile
from pathlib import Path

DESKTOP_DIR = Path("/home/doido/Área de trabalho")
CURRICULOS_DIR = DESKTOP_DIR / "Currículos"
TEMP_DIR = Path("/tmp")

FILES_TO_UPLOAD = [
    # Currículos Nacionais PT-BR
    DESKTOP_DIR / "00_CURRICULO_MESTRE_SOBERANO_ATS99.pdf",
    DESKTOP_DIR / "00_CURRICULO_MESTRE_SOBERANO_1PAGINA_ATS99.pdf",
    DESKTOP_DIR / "00_CURRICULO_MESTRE_SOBERANO_ATS99.md",
    # Resumes Internacionais USD / Global
    DESKTOP_DIR / "00_RESUME_GLOBAL_TIER1_USD.pdf",
    DESKTOP_DIR / "00_RESUME_GLOBAL_TIER1_1PAGE_USD.pdf",
    DESKTOP_DIR / "00_RESUME_GLOBAL_TIER1_USD.md",
    # Dossiê de Vagas e Matching Algorítmico
    TEMP_DIR / "job_matching_dossier.json",
]

ZIP_PATH = DESKTOP_DIR / "PACOTE_CURRICULOS_SOBERANOS_ATS99_MARCIO_KREFTA.zip"


def create_zip_bundle() -> Path:
    print(f"[*] Criando arquivo ZIP consolidado: {ZIP_PATH.name}...")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in FILES_TO_UPLOAD:
            if f.exists():
                zf.write(f, arcname=f.name)
                print(f"   + Adicionado: {f.name} ({f.stat().st_size:,} bytes)")
    print(f"[+] ZIP gerado com sucesso: {ZIP_PATH} ({ZIP_PATH.stat().st_size:,} bytes)")
    return ZIP_PATH


def run_rclone(args: list[str]) -> tuple[bool, str, str]:
    cmd = ["rclone"] + args
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode == 0, res.stdout, res.stderr


def main() -> None:
    print("=" * 80)
    print("☁️ UPLOAD SOBERANO DE CURRÍCULOS PARA GOOGLE DRIVE — mkfgemini@gmail.com")
    print("=" * 80)

    zip_file = create_zip_bundle()
    all_files = list(FILES_TO_UPLOAD) + [zip_file]

    # Pastas de destino no Google Drive de mkfgemini@gmail.com
    destinations = [
        "gdrive:00_CURRICULOS_ATUALIZADOS_ATS99_MKFGEMINI",
        "gdrive:empregos/CURRICULOS",
    ]

    for dest in destinations:
        print(f"\n---> Sincronizando com: {dest}")
        ok, _, err = run_rclone(["mkdir", dest])
        if not ok:
            print(f"[-] Aviso ao criar pasta {dest}: {err}")

        for f in all_files:
            if not f.exists():
                print(f"[-] Arquivo não encontrado: {f}")
                continue
            remote_target = f"{dest}/{f.name}"
            print(f"[*] Enviando {f.name} ({f.stat().st_size:,} bytes) -> {remote_target}...")
            success, out, error = run_rclone(["copyto", str(f), remote_target])
            if success:
                print(f"   ✅ [200 OK] {f.name}")
            else:
                print(f"   ❌ [ERRO] {f.name}: {error.strip()}")

    print("\n" + "=" * 80)
    print("🔍 VERIFICAÇÃO FORENSE NO GOOGLE DRIVE:")
    print("=" * 80)
    for dest in destinations:
        print(f"\n📂 Conteúdo de {dest}:")
        ok, out, _ = run_rclone(["ls", dest])
        if ok:
            print(out.strip())
        else:
            print("[-] Falha ao listar pasta.")

    # Também espelhar o ZIP na pasta local de Currículos
    dst_zip = CURRICULOS_DIR / zip_file.name
    shutil.copy2(zip_file, dst_zip)
    print(f"\n📋 ZIP espelhado localmente para: {dst_zip}")
    print("=" * 80)


if __name__ == "__main__":
    main()
