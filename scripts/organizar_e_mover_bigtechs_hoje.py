#!/usr/bin/env python3
"""
⚡ Organização e Sincronização da Pasta 'BIG_TECHS_CONTATO_IMEDIATO_HOJE'
Garante que todos os arquivos das Big Techs, enciclopédias, roteiros de contato e currículos
fiquem em uma pasta isolada, com acesso imediato no Google Drive e no ClickUp.
"""

import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

CLICKUP_API_KEY = os.getenv("CLICKUP_API_KEY", "")
TASK_ID = "z9c630na42"

BASE_CONV = Path("/home/doido/.gemini/antigravity/brain/fda2d055-0d7b-4b9d-a7bb-5e4a36c3a4df")
HUB_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
LOCAL_DEST = Path("/home/doido/GoogleDrive/empregos/BIG_TECHS_CONTATO_IMEDIATO_HOJE")
STAGING_DIR = Path("/tmp/bigtechs_contato_staging")
TMP_PDF_DIR = Path("/tmp/pdf_build_bigtechs")

LOCAL_DEST.mkdir(parents=True, exist_ok=True)
STAGING_DIR.mkdir(parents=True, exist_ok=True)
TMP_PDF_DIR.mkdir(parents=True, exist_ok=True)

def safe_copy(src: Path, dst: Path):
    """Copia segura sem invocar xattr, prevenindo OSError [Errno 5] em FUSE mounts."""
    try:
        shutil.copyfile(src, dst)
    except Exception:
        dst.write_bytes(src.read_bytes())

# 1. Compila PDF do Roteiro de Contato
src_roteiro = BASE_CONV / "00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.md"
if not src_roteiro.exists():
    fallback_candidates = list(HUB_DIR.glob("**/00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.md"))
    if fallback_candidates:
        src_roteiro = fallback_candidates[0]

pdf_roteiro = STAGING_DIR / "00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.pdf"

if src_roteiro.exists():
    print("📄 Compilando PDF do Roteiro de Contato Imediato...")
    docx_tmp = TMP_PDF_DIR / "roteiro.docx"
    pdf_tmp = TMP_PDF_DIR / "roteiro.pdf"

    subprocess.run([
        "pandoc", str(src_roteiro), "-o", str(docx_tmp),
        "--metadata", "title=Roteiro de Contato Imediato com Big Techs (Ação Hoje)",
        "--table-of-contents", "--toc-depth=3"
    ], capture_output=True)

    subprocess.run([
        "libreoffice", "--headless", "--convert-to", "pdf",
        str(docx_tmp), "--outdir", str(TMP_PDF_DIR)
    ], capture_output=True)

    if pdf_tmp.exists():
        safe_copy(pdf_tmp, pdf_roteiro)
        print(f"✅ PDF Roteiro gerado ({pdf_roteiro.stat().st_size / 1024:.1f} KB)")

    # Copia o Markdown do roteiro
    safe_copy(src_roteiro, STAGING_DIR / src_roteiro.name)
else:
    print(f"⚠️ Roteiro de contato não encontrado em {src_roteiro}, prosseguindo com os demais arquivos...")

# 2. Reúne todos os arquivos principais das Big Techs e Contatos
FILES_TO_INCLUDE = [
    # Documentos de Inteligência e Enciclopédias
    BASE_CONV / "ENCICLOPEDIA_GLOBAL_B2B_CONTRATANTES_MUNDIAIS_IA_2026.md",
    BASE_CONV / "CATALOGO_GLOBAL_COMPLEMENTAR_EMPRESAS_TI_IA_NEURODIVERSIDADE_2026.md",
    BASE_CONV / "ARQUITETURA_GLOBAL_B2B_NEURODIVERSIDADE_EMPRESAS_DO_MUNDO_2026.md",
    BASE_CONV / "LAUDO_FORENSE_VARREDURA_OSINT_MARCIO_KREFTA_FONTELLA_2026.md",

    # PDFs Executivos já gerados
    Path("/tmp/empregos_sync_staging/01_LAUDO_FORENSE_VARREDURA_OSINT_MARCIO_KREFTA_FONTELLA_2026.pdf"),
    Path("/tmp/empregos_sync_staging/02_ENCICLOPEDIA_GLOBAL_B2B_CONTRATANTES_MUNDIAIS_IA_2026.pdf"),
    Path("/tmp/empregos_sync_staging/03_CATALOGO_GLOBAL_COMPLEMENTAR_EMPRESAS_TI_IA_NEURODIVERSIDADE_2026.pdf"),
    Path("/tmp/empregos_sync_staging/04_ARQUITETURA_GLOBAL_B2B_NEURODIVERSIDADE_EMPRESAS_DO_MUNDO_2026.pdf"),
    Path("/tmp/empregos_sync_staging/05_CURRICULO_ATS_SENIOR_PROMPT_ENGINEER_MARCIO_KREFTA.pdf"),

    # Currículos Mestres de 1 Página para Envio Imediato
    Path("/home/doido/GoogleDrive/empregos/CURRICULOS/00_CURRICULO_MESTRE_BIGTECH_1PAGINA_ATS99.pdf"),
    Path("/home/doido/GoogleDrive/empregos/CURRICULOS/00_RESUME_GLOBAL_BIGTECH_1PAGE_ATS99.pdf"),
    Path("/home/doido/GoogleDrive/empregos/CURRICULOS/00_CURRICULO_HONESTO_COMPLETO_ATS.pdf"),
    Path("/home/doido/GoogleDrive/empregos/CURRICULOS/CURRICULO_MARCIO_KREFTA_PCD_MASTER_ATS.pdf"),

    # Listas de Leads e Contatos Nacionais/Sul
    Path("/home/doido/GoogleDrive/empregos/florianopolis_tech_companies_extreme.md"),
    Path("/home/doido/GoogleDrive/empregos/florianopolis_tech_companies_extreme.csv"),
    Path("/home/doido/GoogleDrive/empregos/south_brazil_tech_companies_whatsapp_extreme.csv"),
    Path("/home/doido/GoogleDrive/empregos/brazil_national_tech_companies_whatsapp_extreme.csv"),
    Path("/home/doido/GoogleDrive/empregos/empresas_tecnologia_florianopolis.md"),
    Path("/home/doido/GoogleDrive/empregos/empresas_tecnologia_sul_brasil_whatsapp.md"),
    Path("/home/doido/GoogleDrive/empregos/empresas_tecnologia_brasil_whatsapp_nacional.md"),
    Path("/home/doido/GoogleDrive/empregos/LEIAME_EMPREGOS_ACESSO_DIRETO.md")
]

print("\n--- Copiando arquivos para staging da pasta dedicada ---")
for f in FILES_TO_INCLUDE:
    if f.exists():
        dest = STAGING_DIR / f.name
        safe_copy(f, dest)
        print(f"  • {dest.stat().st_size / 1024:>7.1f} KB | {dest.name}")
    else:
        print(f"  ⚠️ Não encontrado: {f}")

# 3. Cria ZIP dedicado
ZIP_NAME = "PACOTE_BIG_TECHS_CONTATO_IMEDIATO_HOJE_2026.zip"
ZIP_PATH = STAGING_DIR / ZIP_NAME
print(f"\n📦 Gerando pacote ZIP: {ZIP_NAME}...")
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
    for item in STAGING_DIR.glob("*"):
        if item.name != ZIP_NAME:
            z.write(item, arcname=item.name)
print(f"   ✅ ZIP Criado: {ZIP_PATH.stat().st_size / 1024:.1f} KB")

# 4. Sincroniza via rclone para gdrive:empregos/BIG_TECHS_CONTATO_IMEDIATO_HOJE
print("\n--- Sincronizando com Google Drive remoto: gdrive:empregos/BIG_TECHS_CONTATO_IMEDIATO_HOJE ---")
cmd_rclone = [
    "rclone", "copy",
    str(STAGING_DIR),
    "gdrive:empregos/BIG_TECHS_CONTATO_IMEDIATO_HOJE",
    "--progress",
    "--update"
]
res_rc = subprocess.run(cmd_rclone, capture_output=True, text=True)
if res_rc.returncode == 0:
    print("✅ Sincronização rclone CONCLUÍDA COM SUCESSO!")
else:
    print(f"⚠️ Aviso rclone: {res_rc.stderr[:200]}")

# 5. Copia para o ponto de montagem local
print("\n--- Atualizando ponto de montagem local ---")
try:
    for item in STAGING_DIR.glob("*"):
        safe_copy(item, LOCAL_DEST / item.name)
    print("✅ Ponto de montagem local /home/doido/GoogleDrive/empregos/BIG_TECHS_CONTATO_IMEDIATO_HOJE atualizado!")
except Exception as e:
    print(f"⚠️ Aviso mount local: {e}")

# 6. Anexa no ClickUp
if CLICKUP_API_KEY:
    print("\n--- Anexando pacote e roteiro no ClickUp ---")
    headers = {"Authorization": CLICKUP_API_KEY}
    for upload_name in ["00_ROTEIRO_DE_CONTATO_IMEDIATO_BIG_TECHS_HOJE.pdf", ZIP_NAME]:
        p = STAGING_DIR / upload_name
        if p.exists():
            url = f"https://api.clickup.com/api/v2/task/{TASK_ID}/attachment"
            with open(p, "rb") as f:
                requests.post(url, headers=headers, files={"attachment": (upload_name, f)})
            print(f"   ✅ Anexado no ClickUp: {upload_name}")

print("\n" + "=" * 70)
print("🎯 TUDO PRONTO PARA VOCÊ ENTRAR EM CONTATO COM AS BIG TECHS HOJE!")
print("=" * 70)
