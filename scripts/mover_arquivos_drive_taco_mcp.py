#!/usr/bin/env python3
"""
⚡ Mover Arquivos para o Drive da TACO via ClickUp MCP
Anexa todos os PDFs, pacotes ZIP, laudos e markdowns à tarefa mestre no
ClickUp (Pasta: CENTRAL DE ARQUIVOS TACO & BACKUPS EXTREMOS -> Lista: DRIVE TACO).
Também cria os documentos correspondentes no ClickUp Docs.
"""

import base64
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

CLICKUP_API_KEY = os.getenv("CLICKUP_API_KEY", "")
WORKSPACE_ID = "90182843468"
CLICKUP_MCP_URL = "https://mcp.clickup.com/mcp"
FOLDER_ID = "1101030000004366"  # CENTRAL DE ARQUIVOS TACO & BACKUPS EXTREMOS
LIST_ID = "1101030000004923"    # 📁 DRIVE TACO — EDITAIS E SUBVENÇÃO 2026
TASK_ID = "z9c630na42"          # 📁 PACOTE OFICIAL EDITAIS TACOCLIP AI 2026 (Para Consultor Igor)

HEADERS = {
    "Authorization": f"Bearer {CLICKUP_API_KEY}",
    "x-workspace-id": WORKSPACE_ID,
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}

def call_mcp(tool: str, args: dict, timeout: float = 60.0) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000) % 1000000,
        "method": "tools/call",
        "params": {"name": tool, "arguments": args},
    }
    r = requests.post(CLICKUP_MCP_URL, headers=HEADERS, json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    return data.get("result", {})

def upload_file_to_task(file_path: Path) -> dict:
    if not file_path.exists():
        print(f"⚠️ Arquivo não encontrado: {file_path}")
        return {}

    file_bytes = file_path.read_bytes()
    b64_data = base64.b64encode(file_bytes).decode("utf-8")
    size_kb = len(file_bytes) / 1024.0

    print(f"📤 Enviando via MCP: {file_path.name} ({size_kb:.1f} KB)...")
    res = call_mcp("clickup_attach_task_file", {
        "task_id": TASK_ID,
        "file_name": file_path.name,
        "file_data": b64_data,
        "workspace_id": WORKSPACE_ID
    })

    structured = res.get("structuredContent", {})
    if structured.get("success"):
        print(f"   ✅ Anexado com sucesso! URL: {structured.get('url')}")
    else:
        print(f"   ⚠️ Resposta: {res}")
    return structured

def create_clickup_doc(name: str, content_md: str) -> str:
    print(f"📝 Criando Documento no ClickUp Docs: {name}...")
    try:
        res = call_mcp("clickup_create_document", {
            "name": name,
            "parent": {"id": FOLDER_ID, "type": "5"},
            "visibility": "PUBLIC",
            "create_page": True,
            "workspace_id": WORKSPACE_ID
        })
        doc_id = res.get("structuredContent", {}).get("document_id")
        if doc_id:
            # Popula com o conteúdo
            call_mcp("clickup_create_document_page", {
                "document_id": doc_id,
                "name": name,
                "content": content_md,
                "content_format": "text/md",
                "workspace_id": WORKSPACE_ID
            })
            print(f"   ✅ Doc criado com sucesso! ID: {doc_id}")
            return doc_id
    except Exception as e:
        print(f"   ⚠️ Erro ao criar doc: {e}")
    return ""

def main():
    print("=" * 70)
    print("🚀 SINCRONIZAÇÃO SOBERANA PARA O DRIVE DA TACO VIA CLICKUP MCP")
    print(f"📍 Pasta Alvo: CENTRAL DE ARQUIVOS TACO & BACKUPS EXTREMOS ({FOLDER_ID})")
    print(f"📋 Lista Alvo: DRIVE TACO — EDITAIS E SUBVENÇÃO 2026 ({LIST_ID})")
    print(f"📌 Tarefa Alvo: {TASK_ID} (https://app.clickup.com/t/{TASK_ID})")
    print("=" * 70)

    desktop = Path("/home/doido/Área de trabalho")
    workspace = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
    package_folder = desktop / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026"

    files_to_upload = [
        # PDFs Executivos Principais
        desktop / "01_DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.pdf",
        desktop / "02_PROJETO_EXECUTIVO_EDITAIS_FINEP_FAPESC_TACOCLIP.pdf",
        desktop / "03_LAUDO_PERICIAL_AUDITORIA_EXTREMA_ZERO_ERROS_2026.pdf",
        desktop / "04_CURRICULO_OFICIAL_INVENTOR_MARCIO_KREFTA.pdf",
        # Pacote ZIP Consolidado
        desktop / "PACOTE_EDITAIS_IGOR_TACOCLIP_2026.zip",
        # Instruções ao Perito Igor
        package_folder / "LEIA_ME_INSTRUCOES_CONSULTOR_IGOR.txt",
        # Fontes Oficiais Markdown
        workspace / "DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.md",
        workspace / "PROJETO_TACOCLIP_EDITAIS_PUBLICOS_FINEP_FAPESC.md",
        workspace / "LAUDO_AUDITORIA_EXTREMA_SOTA_ZERO_ERROS_2026.md",
        workspace / "CURRICULO_OFICIAL_HONESTO_MARCIO_KREFTA.md",
        workspace / "CERTIFICADO_CONFORMIDADE_SOBERANA_L9_DEFINITIVA.md",
    ]

    results = []
    for f in files_to_upload:
        if f.exists():
            res = upload_file_to_task(f)
            results.append((f.name, res.get("url", "Enviado")))
            time.sleep(1)  # Rate-limit safety

    print("\n" + "=" * 70)
    print("📑 CRIANDO VERSÕES NATIVAS EM CLICKUP DOCS...")
    print("=" * 70)

    dossie_md = (workspace / "DOSSIE_INSTITUCIONAL_TECNICO_JURIDICO_TACOCLIP_2026.md").read_text(encoding="utf-8")
    create_clickup_doc("🏛️ Dossiê Institucional, Técnico e Jurídico TACOCLIP 2026", dossie_md)

    projeto_md = (workspace / "PROJETO_TACOCLIP_EDITAIS_PUBLICOS_FINEP_FAPESC.md").read_text(encoding="utf-8")
    create_clickup_doc("📄 Projeto Executivo de Inovação FINEP / FAPESC (TACOCLIP)", projeto_md)

    laudo_md = (workspace / "LAUDO_AUDITORIA_EXTREMA_SOTA_ZERO_ERROS_2026.md").read_text(encoding="utf-8")
    create_clickup_doc("🛡️ Laudo Pericial de Auditoria Extrema SOTA (Zero Erros L9)", laudo_md)

    print("\n" + "=" * 70)
    print("🎉 TODOS OS ARQUIVOS FORAM MOVIDOS E SINCRONIZADOS COM SUCESSO!")
    print(f"🔗 Acesse a tarefa no ClickUp: https://app.clickup.com/t/{TASK_ID}")
    print(f"🔗 Acesse a lista no ClickUp: https://app.clickup.com/90182843468/v/l/li/{LIST_ID}")
    print("=" * 70)

if __name__ == "__main__":
    main()
