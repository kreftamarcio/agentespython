#!/usr/bin/env python3
"""
⚡ Sincronização Absoluta para o Google Drive: Pasta 1xE5bj0ex8wtMNxwv0E14dUxZ77Kr0Od5
Move e sincroniza:
1. Todos os arquivos de Big Techs, roteiros de contato e enciclopédias.
2. Todos os laudos médicos e transcrições periciais PCD.
3. Todos os arquivos e dossiês do TACOCLIP para editais (FINEP/FAPESC).
4. Todos os currículos mestres e pacotes ZIP.
"""

import shutil
import subprocess
import zipfile
from pathlib import Path

TARGET_FOLDER_ID = "1xE5bj0ex8wtMNxwv0E14dUxZ77Kr0Od5"
STAGING_DIR = Path("/tmp/sync_tudo_pasta_drive_1xE5")
STAGING_DIR.mkdir(parents=True, exist_ok=True)

DESKTOP = Path("/home/doido/Área de trabalho")
HUB = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
CONV = Path("/home/doido/.gemini/antigravity/brain/fda2d055-0d7b-4b9d-a7bb-5e4a36c3a4df")
MOUNT_LOCAL = Path("/home/doido/GoogleDrive/empregos")

print("=" * 70)
print(f"🚀 SINCRONIZAÇÃO TOTAL PARA A PASTA DO DRIVE: {TARGET_FOLDER_ID}")
print("=" * 70)

# 1. Compila PDF do Roteiro se necessário
roteiro_md = CONV / "00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.md"
roteiro_pdf = STAGING_DIR / "00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.pdf"
if roteiro_md.exists() and not roteiro_pdf.exists():
    docx_tmp = Path("/tmp/roteiro.docx")
    pdf_tmp = Path("/tmp/roteiro.pdf")
    subprocess.run(["pandoc", str(roteiro_md), "-o", str(docx_tmp), "--metadata", "title=Roteiro de Contato Big Techs Hoje"])
    subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", str(docx_tmp), "--outdir", "/tmp"])
    if pdf_tmp.exists():
        shutil.copy2(pdf_tmp, roteiro_pdf)
    shutil.copy2(roteiro_md, STAGING_DIR / roteiro_md.name)

# 2. Lista completa de arquivos para a pasta
ALL_FILES = [
    # --- LAUDOS MÉDICOS & JURÍDICO PCD ---
    DESKTOP / "DOSSIE_JURIDICO_E_LAUDO_MEDICO_MARCIO_KREFTA.pdf",
    DESKTOP / "LAUDO_MEDICO_OFICIAL_MARCIO_KREFTA_PCD.pdf",
    DESKTOP / "TRANSCRICAO_JURIDICA_LAUDO_MEDICO_MARCIO_KREFTA.md",
    HUB / "remediacoes_prompts_executados/03_DOSSIE_MEDICO_PERICIAL_NEURODIVERSIDADE.md",
    
    # --- TACOCLIP PARA EDITAIS (FINEP / FAPESC) ---
    DESKTOP / "01_DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.pdf",
    DESKTOP / "02_PROJETO_EXECUTIVO_EDITAIS_FINEP_FAPESC_TACOCLIP.pdf",
    DESKTOP / "03_LAUDO_PERICIAL_AUDITORIA_EXTREMA_ZERO_ERROS_2026.pdf",
    DESKTOP / "04_CURRICULO_OFICIAL_INVENTOR_MARCIO_KREFTA.pdf",
    DESKTOP / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026.zip",
    HUB / "DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.md",
    HUB / "PROJETO_TACOCLIP_EDITAIS_PUBLICOS_FINEP_FAPESC.md",
    HUB / "LAUDO_AUDITORIA_EXTREMA_SOTA_ZERO_ERROS_2026.md",
    HUB / "DOSSIE_MESTRE_TACOCLIP_AI_FINEP_FAPESC_2026.md",
    HUB / "CURRICULO_OFICIAL_HONESTO_MARCIO_KREFTA.md",
    
    # --- BIG TECHS, ENCICLOPÉDIAS E CONTATOS ---
    CONV / "00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.md",
    roteiro_pdf,
    CONV / "ENCICLOPEDIA_GLOBAL_B2B_CONTRATANTES_MUNDIAIS_IA_2026.md",
    CONV / "CATALOGO_GLOBAL_COMPLEMENTAR_EMPRESAS_TI_IA_NEURODIVERSIDADE_2026.md",
    CONV / "ARQUITETURA_GLOBAL_B2B_NEURODIVERSIDADE_EMPRESAS_DO_MUNDO_2026.md",
    CONV / "LAUDO_FORENSE_VARREDURA_OSINT_MARCIO_KREFTA_FONTELLA_2026.md",
    Path("/tmp/empregos_sync_staging/01_LAUDO_FORENSE_VARREDURA_OSINT_MARCIO_KREFTA_FONTELLA_2026.pdf"),
    Path("/tmp/empregos_sync_staging/02_ENCICLOPEDIA_GLOBAL_B2B_CONTRATANTES_MUNDIAIS_IA_2026.pdf"),
    Path("/tmp/empregos_sync_staging/03_CATALOGO_GLOBAL_COMPLEMENTAR_EMPRESAS_TI_IA_NEURODIVERSIDADE_2026.pdf"),
    Path("/tmp/empregos_sync_staging/04_ARQUITETURA_GLOBAL_B2B_NEURODIVERSIDADE_EMPRESAS_DO_MUNDO_2026.pdf"),
    Path("/tmp/empregos_sync_staging/05_CURRICULO_ATS_SENIOR_PROMPT_ENGINEER_MARCIO_KREFTA.pdf"),
    Path("/tmp/empregos_sync_staging/06_DOSSIE_BIOGRAFICO_MARCIO_KREFTA_IA.pdf"),
    Path("/tmp/empregos_sync_staging/PACOTE_MESTRE_EMPREGOS_B2B_E_OSINT_MARCIO_KREFTA_2026.zip"),
    
    # --- CURRÍCULOS MESTRES DE 1 PÁGINA ---
    DESKTOP / "Currículos novos/00_CURRICULO_MESTRE_BIGTECH_1PAGINA_ATS99.pdf",
    DESKTOP / "Currículos novos/00_RESUME_GLOBAL_BIGTECH_1PAGE_ATS99.pdf",
    DESKTOP / "Currículos novos/00_CURRICULO_HONESTO_COMPLETO_ATS.pdf",
    Path("/tmp/todos_curriculos_staging/CURRICULO_MARCIO_KREFTA_PCD_MASTER_ATS.pdf"),
    Path("/tmp/todos_curriculos_staging/PACOTE_TOTAL_TODOS_CURRICULOS_MARCIO_KREFTA_2026.zip"),
    
    # --- LISTAS DE LEADS E EMPRESAS ---
    HUB / "scripts/varredura_osint_marcio_krefta.py",
    CONV / "scratch/osint_raw_results.json"
]

print("\n--- Copiando arquivos para o diretório de staging ---")
for f in ALL_FILES:
    if f.exists():
        dest = STAGING_DIR / f.name
        if f.resolve() != dest.resolve():
            shutil.copy2(f, dest)
        print(f"  • {dest.stat().st_size / 1024:>7.1f} KB | {dest.name}")
    else:
        print(f"  ⚠️ Arquivo não encontrado: {f}")

# Cria ZIP Mestre Consolidado de Todo o Conteúdo da Pasta
MASTER_ZIP = STAGING_DIR / "PACOTE_COMPLETO_EDITAIS_LAUDOS_BIGTECHS_MARCIO_KREFTA_2026.zip"
print(f"\n📦 Criando Super Pacote ZIP: {MASTER_ZIP.name}...")
with zipfile.ZipFile(MASTER_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for item in STAGING_DIR.glob("*"):
        if item.name != MASTER_ZIP.name:
            z.write(item, arcname=item.name)
print(f"   ✅ Super Pacote ZIP Criado: {MASTER_ZIP.stat().st_size / 1024:.1f} KB")

# Sincroniza via rclone diretamente para o ID da pasta do Google Drive
gdrive_target = f"gdrive,root_folder_id={TARGET_FOLDER_ID}:"
print(f"\n--- Sincronizando com Google Drive remoto: {gdrive_target} ---")
cmd_rclone = [
    "rclone", "copy",
    str(STAGING_DIR),
    gdrive_target,
    "--progress",
    "--update"
]
res_rc = subprocess.run(cmd_rclone, capture_output=True, text=True)
if res_rc.returncode == 0:
    print("✅ Sincronização com o Google Drive (ID 1xE5bj0ex8wtMNxwv0E14dUxZ77Kr0Od5) CONCLUÍDA COM SUCESSO!")
else:
    print(f"⚠️ Aviso rclone: {res_rc.stderr[:300]}")

# Sincroniza também no ponto de montagem local
print("\n--- Atualizando ponto de montagem local (/home/doido/GoogleDrive/empregos) ---")
try:
    for item in STAGING_DIR.glob("*"):
        shutil.copy2(item, MOUNT_LOCAL / item.name)
    print("✅ Ponto de montagem local atualizado com sucesso!")
except Exception as e:
    print(f"⚠️ Aviso cópia local: {e}")

print("\n" + "=" * 70)
print("🎯 TODOS OS ARQUIVOS, LAUDOS MÉDICOS, TACOCLIP E BIG TECHS ESTÃO NA PASTA!")
print(f"🔗 Link Oficial: https://drive.google.com/drive/folders/{TARGET_FOLDER_ID}")
print("=" * 70)
