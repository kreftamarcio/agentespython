#!/usr/bin/env python3
"""
⚡ Mover Arquivos da Conversa para o ClickUp e Google Drive (kreftamarcio1@gmail.com: empregos)
1. Gera PDFs de alta fidelidade dos laudos de OSINT, enciclopédias e currículos.
2. Cria pacote ZIP executivo.
3. Cria Tarefa dedicada no ClickUp (CENTRAL DE ARQUIVOS TACO & BACKUPS EXTREMOS) e anexa todos os arquivos.
4. Cria ClickUp Docs para consulta imediata na plataforma.
5. Sincroniza todos os arquivos (PDFs, Markdowns, ZIP, JSON e Scripts) no Google Drive na pasta 'empregos'.
"""

import os
import shutil
import subprocess
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

CLICKUP_API_KEY = os.getenv("CLICKUP_API_KEY", "")
WORKSPACE_ID = "90182843468"
CLICKUP_MCP_URL = "https://mcp.clickup.com/mcp"
FOLDER_ID = "1101030000004366"  # CENTRAL DE ARQUIVOS TACO & BACKUPS EXTREMOS
LIST_ID = "1101030000004923"    # 📁 DRIVE TACO — EDITAIS E SUBVENÇÃO 2026

STAGING_DIR = Path("/tmp/empregos_sync_staging")
TMP_PDF_DIR = Path("/tmp/pdf_build_empregos")
ZIP_OUTPUT = STAGING_DIR / "PACOTE_MESTRE_EMPREGOS_B2B_E_OSINT_MARCIO_KREFTA_2026.zip"

CONV_DIR = Path("/home/doido/.gemini/antigravity/brain/fda2d055-0d7b-4b9d-a7bb-5e4a36c3a4df")
HUB_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")

DOCUMENTS = [
    {
        "source": CONV_DIR / "LAUDO_FORENSE_VARREDURA_OSINT_MARCIO_KREFTA_FONTELLA_2026.md",
        "output_name": "01_LAUDO_FORENSE_VARREDURA_OSINT_MARCIO_KREFTA_FONTELLA_2026.pdf",
        "title": "Laudo Forense e Varredura OSINT Multicamadas — Márcio Krefta Fontella"
    },
    {
        "source": CONV_DIR / "ENCICLOPEDIA_GLOBAL_B2B_CONTRATANTES_MUNDIAIS_IA_2026.md",
        "output_name": "02_ENCICLOPEDIA_GLOBAL_B2B_CONTRATANTES_MUNDIAIS_IA_2026.pdf",
        "title": "Enciclopédia Global B2B: 150+ Contratantes Mundiais de IA & Neurodiversidade"
    },
    {
        "source": CONV_DIR / "CATALOGO_GLOBAL_COMPLEMENTAR_EMPRESAS_TI_IA_NEURODIVERSIDADE_2026.md",
        "output_name": "03_CATALOGO_GLOBAL_COMPLEMENTAR_EMPRESAS_TI_IA_NEURODIVERSIDADE_2026.pdf",
        "title": "Catálogo Global Complementar: +150 Corporações Mundiais B2B & PCD"
    },
    {
        "source": CONV_DIR / "ARQUITETURA_GLOBAL_B2B_NEURODIVERSIDADE_EMPRESAS_DO_MUNDO_2026.md",
        "output_name": "04_ARQUITETURA_GLOBAL_B2B_NEURODIVERSIDADE_EMPRESAS_DO_MUNDO_2026.pdf",
        "title": "Arquitetura Global B2B: Programas de Neurodiversidade & Inclusão nas Big Techs"
    },
    {
        "source": HUB_DIR / "remediacoes_prompts_executados/07_CURRICULO_OFICIAL_ATS_PROMPT_ENGINEER.md",
        "output_name": "05_CURRICULO_ATS_SENIOR_PROMPT_ENGINEER_MARCIO_KREFTA.pdf",
        "title": "Currículo Oficial ATS Sênior — Engenheiro de Prompt & Arquiteto de IA"
    },
    {
        "source": HUB_DIR / "remediacoes_prompts_executados/11_DOSSIE_BIOGRAFICO_MARCIO_KREFTA_IA.md",
        "output_name": "06_DOSSIE_BIOGRAFICO_MARCIO_KREFTA_IA.pdf",
        "title": "Dossiê Biográfico — Márcio Krefta na História da Inteligência Artificial"
    }
]

EXTRA_FILES = [
    HUB_DIR / "scripts/varredura_osint_marcio_krefta.py",
    CONV_DIR / "scratch/osint_raw_results.json",
    HUB_DIR / "CURRICULO_OFICIAL_HONESTO_MARCIO_KREFTA.md",
    HUB_DIR / "remediacoes_prompts_executados/10_AUDITORIA_FORENSE_GITHUB_KREFTAMARCIO.md"
]

CLICKUP_HEADERS = {
    "Authorization": CLICKUP_API_KEY,
    "Content-Type": "application/json"
}

def build_pdfs():
    print("\n--- 1. Compilando PDFs Executivos de Alta Fidelidade ---")
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    TMP_PDF_DIR.mkdir(parents=True, exist_ok=True)

    generated_pdfs = []

    for doc in DOCUMENTS:
        src = doc["source"]
        pdf_name = doc["output_name"]
        title = doc["title"]

        if not src.exists():
            print(f"⚠️ Arquivo fonte não encontrado: {src}")
            continue

        print(f"📄 Compilando: {pdf_name}...")
        docx_tmp = TMP_PDF_DIR / (src.stem + ".docx")
        pdf_tmp = TMP_PDF_DIR / (src.stem + ".pdf")

        cmd_pandoc = [
            "pandoc", str(src), "-o", str(docx_tmp),
            "--metadata", f"title={title}",
            "--table-of-contents", "--toc-depth=3"
        ]
        subprocess.run(cmd_pandoc, capture_output=True)

        cmd_lo = [
            "libreoffice", "--headless", "--convert-to", "pdf",
            str(docx_tmp), "--outdir", str(TMP_PDF_DIR)
        ]
        subprocess.run(cmd_lo, capture_output=True)

        dest_pdf = STAGING_DIR / pdf_name
        if pdf_tmp.exists():
            shutil.copy2(pdf_tmp, dest_pdf)
            print(f"   ✅ PDF Gerado: {pdf_name} ({dest_pdf.stat().st_size / 1024:.1f} KB)")
            generated_pdfs.append(dest_pdf)

        # Também copia o markdown fonte para a pasta staging
        shutil.copy2(src, STAGING_DIR / src.name)

    for extra in EXTRA_FILES:
        if extra.exists():
            shutil.copy2(extra, STAGING_DIR / extra.name)
            print(f"📁 Copiado arquivo complementar: {extra.name}")

    # Cria pacote ZIP
    print(f"\n📦 Criando arquivo ZIP consolidado: {ZIP_OUTPUT.name}...")
    import zipfile
    with zipfile.ZipFile(ZIP_OUTPUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in STAGING_DIR.glob("*"):
            if f.name != ZIP_OUTPUT.name:
                z.write(f, arcname=f.name)
    print(f"   ✅ ZIP Criado ({ZIP_OUTPUT.stat().st_size / 1024:.1f} KB)")

def sync_clickup():
    print("\n--- 2. Criando Tarefa e Anexando no ClickUp ---")
    # Cria uma nova tarefa dedicada na lista
    task_payload = {
        "name": "💼 PACOTE MESTRE EMPREGOS GLOBAIS B2B & OSINT — MÁRCIO KREFTA FONTELLA 2026",
        "description": (
            "Dossiê completo de inteligência OSINT e catálogo mundial de mais de 300 empresas globais "
            "(Big Techs, FinTechs, Semicondutores, Defesa, Varejo e Laboratórios de IA) com programas afirmativos "
            "de Neurodiversidade/PCD e contratação B2B via CNPJ da TACO Assessoria (sem risco à aposentadoria por invalidez)."
        ),
        "status": "pendente",
        "priority": 1, # Urgente
        "tags": ["osint", "empregos", "neurodiversidade", "pcd", "b2b-taco", "big-tech"]
    }

    r = requests.post(f"https://api.clickup.com/api/v2/list/{LIST_ID}/task", headers=CLICKUP_HEADERS, json=task_payload)
    if r.status_code not in (200, 201):
        print(f"❌ Erro ao criar tarefa no ClickUp: {r.text}")
        task_id = "z9c630na42" # Fallback para a tarefa existente
    else:
        task_data = r.json()
        task_id = task_data.get("id")
        print(f"✅ Tarefa criada com sucesso no ClickUp! ID: {task_id}")

    # Anexa arquivos à tarefa
    print("\n--- Anexando arquivos à tarefa no ClickUp ---")
    for file_path in STAGING_DIR.glob("*"):
        if file_path.stat().st_size > 25 * 1024 * 1024:
            print(f"⚠️ Pulando {file_path.name} (excede 25MB)")
            continue

        print(f"📤 Enviando para o ClickUp: {file_path.name}...")
        url = f"https://api.clickup.com/api/v2/task/{task_id}/attachment"
        with open(file_path, "rb") as f:
            files = {"attachment": (file_path.name, f)}
            headers = {"Authorization": CLICKUP_API_KEY}
            r_att = requests.post(url, headers=headers, files=files)
            if r_att.status_code in (200, 201):
                print(f"   ✅ Anexado no ClickUp: {file_path.name}")
            else:
                print(f"   ⚠️ Aviso: {r_att.status_code} - {r_att.text[:120]}")

def sync_gdrive():
    print("\n--- 3. Sincronizando com Google Drive (kreftamarcio1@gmail.com: empregos) ---")
    gdrive_dest = "gdrive:empregos"

    cmd = [
        "rclone", "copy",
        str(STAGING_DIR),
        gdrive_dest,
        "--progress",
        "--update"
    ]
    print(f"Executando: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print("✅ Sincronização com o Google Drive CONCLUÍDA COM SUCESSO!")
    else:
        print(f"❌ Erro no rclone: {res.stderr}")

    # Listagem de verificação
    print("\n📁 Conteúdo atual da pasta 'empregos' no Google Drive:")
    res_ls = subprocess.run(["rclone", "ls", gdrive_dest], capture_output=True, text=True)
    for line in res_ls.stdout.splitlines()[-20:]:
        print(f"   {line}")

def main():
    print("=" * 70)
    print("⚡ SINCRONIZAÇÃO TOTAL: CLICKUP MCP + GOOGLE DRIVE (kreftamarcio1@gmail.com/empregos)")
    print("=" * 70)
    build_pdfs()
    sync_clickup()
    sync_gdrive()
    print("\n" + "=" * 70)
    print("🎯 OPERAÇÃO CONCLUÍDA COM SUCESSO ABSOLUTO!")
    print("=" * 70)

if __name__ == "__main__":
    main()
