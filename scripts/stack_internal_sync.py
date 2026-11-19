#!/usr/bin/env python3
"""⚡ Stack Internal CLI & Knowledge Synchronizer (Agentes Power 2026 SOTA).

Workspace: marciokreftafontella (https://stackinternal.com/workspaces/marciokreftafontella)
Gerenciamento executivo e sincronização de conhecimento institucional:
1. Inspeção de status e telemetria do workspace
2. Publicação automatizada de Artigos e Decisões de Arquitetura (ADRs)
3. Pesquisa de conhecimento verificado
4. Ativação de integrações (GitHub App, IDEs e MCP)
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT))

from src.mcp_stack_internal import StackInternalClient, get_stack_config


def show_status():
    cfg = get_stack_config()
    print("=" * 72)
    print("🏛️ STACK INTERNAL — PAINEL EXECUTIVO DO CEO (MARCIO KREFTA)")
    print("=" * 72)
    print(f"🏢 Workspace: \033[1;36m{cfg['workspace']}\033[0m")
    print(f"🌐 URL do Workspace: https://stackinternal.com/workspaces/{cfg['workspace']}")
    print(f"⚙️  Control Center:  https://stackinternal.com/workspaces/{cfg['workspace']}/control-center")
    print(f"👥 Gestão de Usuários: https://stackinternal.com/workspaces/{cfg['workspace']}/control-center/users")
    print("-" * 72)
    has_token = bool(cfg["token"])
    tok_status = "\033[1;32mConfigurado & Ativo\033[0m" if has_token else "\033[1;33mPendente de PAT (Personal Access Token)\033[0m"
    print(f"🔑 Token de API (PAT): {tok_status}")
    if not has_token:
        print("\n💡 Como Ativar a API e Escrita no Workspace:")
        print(f"   1. Acesse: https://stackinternal.com/workspaces/{cfg['workspace']}/control-center")
        print("   2. Clique no seu perfil -> Account Settings -> Personal Access Tokens.")
        print("   3. Gere um PAT com permissão de leitura/escrita e adicione ao .env:")
        print("      STACK_INTERNAL_TOKEN=\"seu_token_gerado_aqui\"")
    print("=" * 72)


def search_knowledge(query: str, tags: list[str] | None = None):
    client = StackInternalClient()
    print(f"🔍 Pesquisando na Memória Institucional por: '{query}'...")
    res = client.search_knowledge(query, tags)
    if res.get("success"):
        items = res.get("results", [])
        print(f"✅ Encontrados {len(items)} itens:")
        for item in items:
            print(f"   • [{item.get('title')}]({item.get('link')}) - Score: {item.get('score', 0)}")
    else:
        print(f"⚠️ {res.get('error')}")
        if "guide" in res:
            print(res["guide"])


def publish_file(md_path: Path, title: str | None = None, tags: str = "agentes-power,arquitetura"):
    if not md_path.exists():
        print(f"❌ Arquivo não encontrado: {md_path}")
        return

    content = md_path.read_text(encoding="utf-8")
    actual_title = title or md_path.stem.replace("_", " ").title()
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]

    client = StackInternalClient()
    print(f"🚀 Publicando artigo '{actual_title}' com tags {tag_list} na Stack Internal...")
    res = client.publish_article(actual_title, content, tag_list)
    if res.get("success"):
        print("✅ Artigo publicado com sucesso no workspace!")
    else:
        print(f"⚠️ Erro ao publicar: {res.get('error')}")


def open_url(url: str):
    print(f"🌐 Abrindo no Google Chrome: {url}")
    subprocess.Popen([
        "flatpak", "run", "com.google.Chrome",
        "--profile-directory=Profile 1",
        url
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description="Stack Internal Sovereign CLI")
    subparsers = parser.add_subparsers(dest="action", help="Ação a executar")

    # Status
    subparsers.add_parser("status", help="Exibe status executivo do workspace")

    # Open
    parser_open = subparsers.add_parser("open", help="Abre página do workspace no Chrome")
    parser_open.add_argument("target", nargs="?", default="users", choices=["users", "control-center", "workspace"], help="Destino")

    # Search
    parser_search = subparsers.add_parser("search", help="Pesquisa conhecimento no workspace")
    parser_search.add_argument("query", help="Termo de pesquisa")
    parser_search.add_argument("-t", "--tags", nargs="*", default=None, help="Tags de filtro")

    # Publish
    parser_pub = subparsers.add_parser("publish", help="Publica arquivo Markdown como Artigo Oficial")
    parser_pub.add_argument("file", type=Path, help="Caminho do arquivo Markdown")
    parser_pub.add_argument("--title", default=None, help="Título do artigo")
    parser_pub.add_argument("--tags", default="agentes-power,arquitetura,sota", help="Tags separadas por vírgula")

    args = parser.parse_args()

    if args.action == "status":
        show_status()
    elif args.action == "open":
        cfg = get_stack_config()
        if args.target == "users":
            open_url(f"https://stackinternal.com/workspaces/{cfg['workspace']}/control-center/users")
        elif args.target == "control-center":
            open_url(f"https://stackinternal.com/workspaces/{cfg['workspace']}/control-center")
        else:
            open_url(f"https://stackinternal.com/workspaces/{cfg['workspace']}")
    elif args.action == "search":
        search_knowledge(args.query, args.tags)
    elif args.action == "publish":
        publish_file(args.file, args.title, args.tags)
    else:
        show_status()


if __name__ == "__main__":
    main()
