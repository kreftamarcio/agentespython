#!/usr/bin/env python3
"""⚡ Zindi Competition CLI & SOTA Automation Bridge (Agentes Power 2026).

Gerencia competições, download de datasets, submissões e telemetria na plataforma Zindi:
1. Autenticação via ZINDI_AUTH_TOKEN ou credenciais (Username/Password)
2. Listagem de desafios ativos com premiação em dinheiro e pontos
3. Download automatizado de datasets de treino/teste
4. Consulta de Leaderboard e cotas diárias
5. Submissão direta ao Leaderboard
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
ENV_PATH = HUB_ROOT / ".env"
DATASETS_DIR = HUB_ROOT / "datasets"
API_BASE_URL = "http://127.0.0.1:8125"


def get_zindi_credentials() -> dict[str, str]:
    token = os.environ.get("ZINDI_AUTH_TOKEN", "")
    username = os.environ.get("ZINDI_USERNAME", "")
    password = os.environ.get("ZINDI_PASSWORD", "")

    if ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                if line.startswith("ZINDI_AUTH_TOKEN="):
                    token = line.split("=", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("ZINDI_USERNAME="):
                    username = line.split("=", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("ZINDI_PASSWORD="):
                    password = line.split("=", 1)[1].strip().strip('"').strip("'")

    return {"auth_token": token, "username": username, "password": password}


def save_zindi_token(token: str):
    token = token.strip()
    lines = []
    found = False
    if ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                if line.startswith("ZINDI_AUTH_TOKEN="):
                    lines.append(f'ZINDI_AUTH_TOKEN="{token}"\n')
                    found = True
                else:
                    lines.append(line)
    if not found:
        lines.append(f'ZINDI_AUTH_TOKEN="{token}"\n')

    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("✅ Token Zindi salvo com sucesso no .env!")


def list_competitions(reward_type: str | None = None):
    url = f"{API_BASE_URL}/v1/competitions"
    params = {}
    if reward_type:
        params["prize"] = reward_type

    print("=" * 78)
    print("🌍 ZINDI AFRICA — RADAR DE COMPETIÇÕES & PREMIAÇÕES ATIVAS")
    print("=" * 78)

    try:
        res = requests.get(url, params=params, timeout=15)
        if res.ok:
            data = res.json().get("competitions", [])
            print(f"Total de Desafios Listados: {len(data)}\n")
            for c in data:
                cid = c.get("id")
                title = c.get("title")
                reward = c.get("reward", "N/A")
                end_date = c.get("end_time") or "Ativo"
                part = " [Inscrito]" if c.get("is_participant") else ""
                print(f"🏆 \033[1;36m{title}\033[0m{part}")
                print(f"   • ID (Slug): \033[1;33m{cid}\033[0m")
                print(f"   • Premiação : \033[1;32m{reward}\033[0m | Término: {end_date}")
                print(f"   • Link: https://zindi.africa/competitions/{cid}")
                print("-" * 78)
        else:
            print(f"❌ Erro na API: {res.status_code} - {res.text}")
    except Exception as exc:
        print(f"❌ Erro de conexão com a API Zindi local (:8125): {exc}")


def show_details(challenge_id: str):
    url = f"{API_BASE_URL}/v1/competitions/{challenge_id}"
    try:
        res = requests.get(url, timeout=15)
        if not res.ok:
            print(f"❌ Erro ao buscar desafio: {res.status_code}")
            return
        comp = res.json().get("competition", {})
        print("=" * 78)
        print(f"🏆 DETALHES: {comp.get('title')}")
        print("=" * 78)
        print(f"• ID: {comp.get('id')}")
        print(f"• Premiação: {comp.get('reward')}")
        print(f"• Participantes: {comp.get('participations_count')}")
        print(f"• Inscrito: {'SIM' if comp.get('is_participant') else 'NÃO'}")
        print("\n📦 ARQUIVOS DE DADOS (DATAFILES):")
        for df in comp.get("datafiles", []):
            size_mb = df.get("filesize", 0) / (1024 * 1024)
            print(f"  - {df.get('filename')} ({size_mb:.2f} MB)")
            if df.get("description"):
                print(f"    Descrição: {df.get('description')}")
        print("-" * 78)
    except Exception as exc:
        print(f"❌ Erro: {exc}")


def download_files(challenge_id: str, filename: str | None = None):
    if filename:
        url = f"{API_BASE_URL}/v1/competitions/{challenge_id}/download/{filename}"
        print(f"⏳ Baixando {filename} da competição {challenge_id}...")
        try:
            res = requests.get(url, timeout=120)
            if res.ok:
                data = res.json()
                print(f"✅ Concluído! Arquivo salvo em: {data.get('filepath')} ({data.get('size_bytes')} bytes)")
            else:
                print(f"❌ Erro ao baixar: {res.status_code} - {res.text}")
        except Exception as exc:
            print(f"❌ Erro: {exc}")
    else:
        # Fetch details to get all file names
        details_url = f"{API_BASE_URL}/v1/competitions/{challenge_id}"
        r = requests.get(details_url, timeout=15)
        if not r.ok:
            print("❌ Erro ao obter lista de arquivos da competição.")
            return
        datafiles = r.json().get("competition", {}).get("datafiles", [])
        if not datafiles:
            print("⚠️ Nenhum arquivo encontrado nesta competição.")
            return

        print(f"📦 Baixando {len(datafiles)} arquivos de '{challenge_id}'...")
        for df in datafiles:
            fn = df.get("filename")
            if fn:
                download_files(challenge_id, fn)


def show_leaderboard(challenge_id: str, limit: int = 10):
    url = f"{API_BASE_URL}/v1/competitions/{challenge_id}/leaderboard"
    try:
        res = requests.get(url, params={"per_page": limit}, timeout=15)
        if res.ok:
            lb = res.json().get("leaderboard", [])
            print("=" * 78)
            print(f"📊 TOP LEADERBOARD — {challenge_id}")
            print("=" * 78)
            for idx, entry in enumerate(lb[:limit], 1):
                user = entry.get("user", {}).get("username") or entry.get("team", {}).get("title") or "Anônimo"
                score = entry.get("best_public_score") or entry.get("score") or "N/A"
                print(f"#{idx:02d} | Usuário/Time: {user:<25} | Score: {score}")
            print("-" * 78)
        else:
            print(f"❌ Erro ao buscar leaderboard: {res.status_code}")
    except Exception as exc:
        print(f"❌ Erro: {exc}")


def submit_prediction(challenge_id: str, filepath: str, comment: str = "Agentes Power Submission"):
    url = f"{API_BASE_URL}/v1/competitions/{challenge_id}/submit"
    payload = {"filepath": os.path.abspath(filepath), "comment": comment}
    print(f"🚀 Despachando submissão {filepath} para {challenge_id}...")
    try:
        res = requests.post(url, json=payload, timeout=60)
        if res.ok:
            print("🎉 Submissão realizada com sucesso!")
            print(json.dumps(res.json(), indent=2))
        else:
            print(f"❌ Erro na submissão: {res.status_code} - {res.text}")
    except Exception as exc:
        print(f"❌ Erro: {exc}")


def show_status():
    creds = get_zindi_credentials()
    print("=" * 78)
    print("🌍 ZINDI SOTA BRIDGE — STATUS DE CONECTIVIDADE & API")
    print("=" * 78)
    print("🌐 Portal Oficial: https://zindi.africa | https://zindi.world")
    print(f"🚀 Microserviço Soberano: {API_BASE_URL} (Docs: {API_BASE_URL}/docs)")
    has_token = bool(creds["auth_token"])
    tok_display = f"\033[1;32mAtivo ({creds['auth_token'][:8]}...)\033[0m" if has_token else "\033[1;33mPendente de Token\033[0m"
    print(f"🔑 Auth Token: {tok_display}")
    print("-" * 78)
    print("💡 Comandos Rápidos:")
    print("   • zindi list                        (Lista os desafios e premiações)")
    print("   • zindi details <slug>              (Ver detalhes e arquivos do desafio)")
    print("   • zindi download <slug> [arquivo]   (Baixa datasets para datasets/<slug>/)")
    print("   • zindi leaderboard <slug>          (Ver o ranking em tempo real)")
    print("   • zindi submit <slug> <arquivo.csv> (Submete para o ranking)")
    print("=" * 78)


def main():
    parser = argparse.ArgumentParser(description="Zindi SOTA CLI Bridge")
    subparsers = parser.add_subparsers(dest="action", help="Ação a executar")

    subparsers.add_parser("status", help="Exibe status de conexão e API")
    subparsers.add_parser("list", help="Lista competições ativas na Zindi")

    p_det = subparsers.add_parser("details", help="Ver detalhes de um desafio")
    p_det.add_argument("slug", help="ID/Slug do desafio")

    p_dl = subparsers.add_parser("download", help="Baixar arquivos de dataset")
    p_dl.add_argument("slug", help="ID/Slug do desafio")
    p_dl.add_argument("filename", nargs="?", default=None, help="Nome do arquivo específico")

    p_lb = subparsers.add_parser("leaderboard", help="Consultar ranking do desafio")
    p_lb.add_argument("slug", help="ID/Slug do desafio")
    p_lb.add_argument("--limit", type=int, default=10, help="Limite de participantes")

    p_sub = subparsers.add_parser("submit", help="Submeter arquivo CSV de predições")
    p_sub.add_argument("slug", help="ID/Slug do desafio")
    p_sub.add_argument("filepath", help="Caminho do arquivo CSV")
    p_sub.add_argument("--comment", default="SOTA Agentes Power", help="Comentário da submissão")

    p_tok = subparsers.add_parser("set-token", help="Salva o auth_token da Zindi no .env")
    p_tok.add_argument("token", help="Seu auth_token Zindi")

    args = parser.parse_args()

    if args.action == "status":
        show_status()
    elif args.action == "list":
        list_competitions()
    elif args.action == "details":
        show_details(args.slug)
    elif args.action == "download":
        download_files(args.slug, args.filename)
    elif args.action == "leaderboard":
        show_leaderboard(args.slug, args.limit)
    elif args.action == "submit":
        submit_prediction(args.slug, args.filepath, args.comment)
    elif args.action == "set-token":
        save_zindi_token(args.token)
    else:
        show_status()


if __name__ == "__main__":
    main()
