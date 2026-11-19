#!/usr/bin/env python3
"""
Upload oficial do Pacote de Editais TACOCLIP AI 2026 para o Google Drive de kreftamarcio1@gmail.com
Utiliza rclone com autenticação OAuth ativa e verificada.
"""

import json
import subprocess
from pathlib import Path

BASE_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DESKTOP_DIR = Path("/home/doido/Área de trabalho")
PACKAGE_DIR = DESKTOP_DIR / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026"

FILES_TO_UPLOAD_ROOT = [
    DESKTOP_DIR / "01_DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.pdf",
    DESKTOP_DIR / "02_PROJETO_EXECUTIVO_EDITAIS_FINEP_FAPESC_TACOCLIP.pdf",
    DESKTOP_DIR / "03_LAUDO_PERICIAL_AUDITORIA_EXTREMA_ZERO_ERROS_2026.pdf",
    DESKTOP_DIR / "04_CURRICULO_OFICIAL_INVENTOR_MARCIO_KREFTA.pdf",
    DESKTOP_DIR / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026.zip",
    PACKAGE_DIR / "LEIA_ME_INSTRUCOES_CONSULTOR_IGOR.txt",
]

MARKDOWN_FILES = [
    BASE_DIR / "DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.md",
    BASE_DIR / "PROJETO_TACOCLIP_EDITAIS_PUBLICOS_FINEP_FAPESC.md",
    BASE_DIR / "LAUDO_AUDITORIA_EXTREMA_SOTA_ZERO_ERROS_2026.md",
    BASE_DIR / "CURRICULO_OFICIAL_HONESTO_MARCIO_KREFTA.md",
    BASE_DIR / "DOSSIE_MESTRE_TACOCLIP_AI_FINEP_FAPESC_2026.md",
]

LEGAL_FILES = [
    DESKTOP_DIR / "DOSSIE_JURIDICO_E_LAUDO_MEDICO_MARCIO_KREFTA.pdf",
    DESKTOP_DIR / "LAUDO_MEDICO_OFICIAL_MARCIO_KREFTA_PCD.pdf",
    DESKTOP_DIR / "TRANSCRICAO_JURIDICA_LAUDO_MEDICO_MARCIO_KREFTA.md",
]

GDRIVE_ROOT = "gdrive:DRIVE_TACO_EDITAIS_2026"


def run_rclone(args):
    cmd = ["rclone"] + args
    print(f"Executando: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Erro no rclone: {res.stderr}")
        return False, res.stdout, res.stderr
    return True, res.stdout, res.stderr


def main():
    print("=" * 70)
    print("INICIANDO SYNC COM GOOGLE DRIVE: kreftamarcio1@gmail.com")
    print(f"Destino: {GDRIVE_ROOT}")
    print("=" * 70)

    # 1. Upload dos arquivos executivos principais
    print("\n--- 1. Enviando PDFs e Pacote Principal ---")
    for f in FILES_TO_UPLOAD_ROOT:
        if not f.exists():
            print(f"[AVISO] Arquivo não encontrado: {f}")
            continue
        print(f"Upload: {f.name} ({f.stat().st_size:,} bytes)...")
        ok, out, err = run_rclone(["copyto", str(f), f"{GDRIVE_ROOT}/{f.name}"])
        if ok:
            print(f" -> OK: {f.name}")
        else:
            print(f" -> FALHA: {f.name}: {err}")

    # 2. Upload dos Dossiês Markdown Fonte
    print("\n--- 2. Enviando Dossiês Markdown Fonte ---")
    run_rclone(["mkdir", f"{GDRIVE_ROOT}/01_DOSSIES_MARKDOWN_FONTE"])
    for f in MARKDOWN_FILES:
        if not f.exists():
            print(f"[AVISO] Arquivo não encontrado: {f}")
            continue
        print(f"Upload: {f.name} ({f.stat().st_size:,} bytes)...")
        ok, out, err = run_rclone(["copyto", str(f), f"{GDRIVE_ROOT}/01_DOSSIES_MARKDOWN_FONTE/{f.name}"])
        if ok:
            print(f" -> OK: {f.name}")
        else:
            print(f" -> FALHA: {f.name}: {err}")

    # 3. Upload dos Documentos de Blindagem Legal e Laudos
    print("\n--- 3. Enviando Documentos de Blindagem Legal e Laudos ---")
    run_rclone(["mkdir", f"{GDRIVE_ROOT}/02_COMPROVANTES_E_BLINDAGEM_LEGAL"])
    for f in LEGAL_FILES:
        if not f.exists():
            print(f"[AVISO] Arquivo não encontrado: {f}")
            continue
        print(f"Upload: {f.name} ({f.stat().st_size:,} bytes)...")
        ok, out, err = run_rclone(["copyto", str(f), f"{GDRIVE_ROOT}/02_COMPROVANTES_E_BLINDAGEM_LEGAL/{f.name}"])
        if ok:
            print(f" -> OK: {f.name}")
        else:
            print(f" -> FALHA: {f.name}: {err}")

    # 4. Listagem e Validação Completa
    print("\n" + "=" * 70)
    print("VERIFICAÇÃO FORENSE DOS ARQUIVOS NO GOOGLE DRIVE:")
    print("=" * 70)
    ok, out, err = run_rclone(["lsjson", "-R", GDRIVE_ROOT])
    if ok:
        items = json.loads(out)
        for item in sorted(items, key=lambda x: x.get("Path", "")):
            is_dir = item.get("IsDir", False)
            tipo = "DIR " if is_dir else "FILE"
            tamanho = f"{item.get('Size', 0):,} bytes" if not is_dir else ""
            item_id = item.get("ID", "N/A")
            print(f"[{tipo}] {item.get('Path')} | {tamanho} | ID: {item_id}")
        print(f"\nTotal de itens sincronizados: {len(items)}")
    else:
        print(f"Erro ao listar: {err}")


if __name__ == "__main__":
    main()

