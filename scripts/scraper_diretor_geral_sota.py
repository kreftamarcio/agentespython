#!/usr/bin/env python3
"""
Scraper Extremo dos Melhores Repositórios do Mundo para o Diretor Geral.
Executa extração cirúrgica de padrões de supervisão multi-agente,
hierarquia, telemetria, detecção de loops e auditoria de execução.
"""

import json
import subprocess
from pathlib import Path

HUB_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
OUTPUT_DIR = HUB_DIR / "data" / "scraped_supervisors"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TOP_REPOS = [
    ("langchain-ai/langgraph", "Supervisor & Multi-Agent Network StateGraph"),
    ("crewAIInc/crewAI", "Hierarchical Manager & Task Delegation"),
    ("microsoft/autogen", "GroupChatManager & Society of Mind"),
    ("geekan/MetaGPT", "Chief Manager & Standard Operating Procedures"),
    ("openai/swarm", "Triage Agent & Dynamic Handoffs")
]

def scrape_repo(repo_slug: str, desc: str):
    slug_clean = repo_slug.replace("/", "_")
    target_md = OUTPUT_DIR / f"{slug_clean}.md"
    print(f"[*] Raspando {repo_slug} ({desc})...")
    
    cmd = [
        "/home/doido/.local/bin/ai-repo-scraper",
        repo_slug,
        "--max-tokens", "3500",
        "-o", str(target_md)
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        if res.returncode == 0 and target_md.exists():
            size_kb = target_md.stat().st_size / 1024
            print(f"    [✓] Sucesso: {target_md.name} ({size_kb:.1f} KB)")
            return True
        else:
            print(f"    [!] Falha no scraper: {res.stderr[:200]}")
    except Exception as exc:
        print(f"    [!] Erro: {exc}")
    return False

def main():
    print("=== INICIANDO SCRAPER EXTREMO DE SUPERVISÃO MULTI-AGENTE SOTA ===")
    results = {}
    for repo, desc in TOP_REPOS:
        ok = scrape_repo(repo, desc)
        results[repo] = {"desc": desc, "success": ok}
        
    summary_file = OUTPUT_DIR / "manifest.json"
    with open(summary_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    print(f"[✓] Manifesto salvo em {summary_file}")

if __name__ == "__main__":
    main()
