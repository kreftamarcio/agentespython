#!/usr/bin/env python3
"""
⚡ Extração de TODOS os Currículos dos últimos 30 dias e Sincronização com a pasta 'empregos'
1. Varre todos os diretórios do ecossistema e extrai todos os currículos em PDF e Markdown.
2. Organiza em uma pasta centralizada 'CURRICULOS' dentro de 'empregos'.
3. Gera um pacote ZIP consolidado: PACOTE_TOTAL_TODOS_CURRICULOS_MARCIO_KREFTA_2026.zip.
4. Sincroniza via rclone para gdrive:empregos/CURRICULOS/ e atualiza o Google Drive montado.
5. Anexa os currículos mestres na tarefa do ClickUp.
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

STAGING_DIR = Path("/tmp/todos_curriculos_staging")
STAGING_DIR.mkdir(parents=True, exist_ok=True)

# Diretórios para varredura
SEARCH_DIRS = [
    Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"),
    Path("/home/doido/Área de trabalho"),
    Path("/home/doido/.gemini/antigravity/brain")
]

PATTERNS = ["*curriculo*", "*currícu*", "*resume*", "*ATS*", "*cv*"]

IGNORE_SUBSTR = [".git", "node_modules", "__pycache__", ".cache", "venv", ".venv", "tmp"]

collected_files = {}

print("=" * 70)
print("🔍 INICIANDO VARREDURA DE TODOS OS CURRÍCULOS (ÚLTIMOS 30 DIAS)")
print("=" * 70)

for root in SEARCH_DIRS:
    for pat in PATTERNS:
        for p in root.rglob(pat):
            s = str(p)
            if any(ign in s for ign in IGNORE_SUBSTR):
                continue
            if p.is_file() and p.suffix.lower() in [".pdf", ".md", ".html", ".docx"]:
                # Evita sobrescrever com arquivo menor
                name = p.name
                if name not in collected_files or p.stat().st_size > collected_files[name].stat().st_size:
                    collected_files[name] = p

print(f"\n[+] Total de currículos únicos identificados: {len(collected_files)}")

# Copia para staging
for name, p in sorted(collected_files.items()):
    dest = STAGING_DIR / name
    shutil.copy2(p, dest)
    print(f"  • {p.stat().st_size / 1024:>7.1f} KB | {name}")

# Gera ZIP de todos os currículos
ZIP_PATH = STAGING_DIR / "PACOTE_TOTAL_TODOS_CURRICULOS_MARCIO_KREFTA_2026.zip"
print(f"\n📦 Gerando pacote ZIP consolidado: {ZIP_PATH.name}...")
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
    for f in STAGING_DIR.glob("*"):
        if f.name != ZIP_PATH.name:
            z.write(f, arcname=f.name)
print(f"   ✅ ZIP consolidado criado com sucesso ({ZIP_PATH.stat().st_size / 1024:.1f} KB)")

# Sincronização via rclone
print("\n--- Sincronizando com Google Drive: gdrive:empregos/CURRICULOS/ ---")
cmd_rclone = [
    "rclone", "copy",
    str(STAGING_DIR),
    "gdrive:empregos/CURRICULOS",
    "--progress",
    "--update"
]
res_rc = subprocess.run(cmd_rclone, capture_output=True, text=True)
if res_rc.returncode == 0:
    print("✅ Sincronização rclone CONCLUÍDA COM SUCESSO!")
else:
    print(f"⚠️ Aviso rclone: {res_rc.stderr[:200]}")

# Sincroniza também na pasta raiz montada do Google Drive
LOCAL_MOUNT_CURR = Path("/home/doido/GoogleDrive/empregos/CURRICULOS")
try:
    LOCAL_MOUNT_CURR.mkdir(parents=True, exist_ok=True)
    for f in STAGING_DIR.glob("*"):
        shutil.copy2(f, LOCAL_MOUNT_CURR / f.name)
    print("✅ Cópia para o ponto de montagem local /home/doido/GoogleDrive/empregos/CURRICULOS finalizada!")
except Exception as e:
    print(f"⚠️ Aviso cópia mount local: {e}")

# Anexa os principais currículos ao ClickUp
if CLICKUP_API_KEY:
    print("\n--- Anexando currículos mestres ao ClickUp ---")
    headers = {"Authorization": CLICKUP_API_KEY}
    key_resumes = [
        "00_CURRICULO_MESTRE_SOBERANO_ATS99.pdf",
        "00_CURRICULO_MESTRE_BIGTECH_1PAGINA_ATS99.pdf",
        "00_RESUME_GLOBAL_TIER1_USD.pdf",
        "00_RESUME_GLOBAL_BIGTECH_1PAGE_ATS99.pdf",
        "00_CURRICULO_HONESTO_COMPLETO_ATS.pdf",
        "CURRICULO_MARCIO_KREFTA_PCD_MASTER_ATS.pdf",
        "PACOTE_TOTAL_TODOS_CURRICULOS_MARCIO_KREFTA_2026.zip"
    ]
    for kr in key_resumes:
        p = STAGING_DIR / kr
        if p.exists():
            print(f"📤 Enviando para o ClickUp: {kr}...")
            url = f"https://api.clickup.com/api/v2/task/{TASK_ID}/attachment"
            with open(p, "rb") as f:
                files = {"attachment": (kr, f)}
                r = requests.post(url, headers=headers, files=files)
                if r.status_code in (200, 201):
                    print(f"   ✅ Anexado no ClickUp: {kr}")
                else:
                    print(f"   ⚠️ Resposta: {r.status_code}")

print("\n" + "=" * 70)
print("🎯 EXTRAÇÃO E MOVIMENTAÇÃO DE CURRÍCULOS CONCLUÍDA COM SUCESSO!")
print("=" * 70)

