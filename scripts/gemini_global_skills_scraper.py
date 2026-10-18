#!/usr/bin/env python3
"""
Gemini Global Skills Scraper & Harvester
----------------------------------------
Specialized engine for Google Antigravity & Google Gemini Pro.
Discovers, extracts, compresses and installs the highest-rated Gemini
and Antigravity agent skills directly into the private hub with maximum
token economy.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HUB_ROOT = Path("/home/doido/ai-skills-workspace/05_meu_hub_privado/ai-engineer-skills-hub")
HUB_SKILLS = HUB_ROOT / "skills"
AGENTS_SKILLS = HUB_ROOT / ".agents" / "skills"
WORKSPACE_ROOT = Path("/home/doido/ai-skills-workspace")

# Top Curated Gemini & Antigravity Repositories
CURATED_GEMINI_REPOS = [
    ("rominirani/antigravity-skills", "Antigravity & Gemini CLI skills por Google Dev Advocate"),
    ("rmyndharis/antigravity-skills", "Curated Agent Skills para Google Antigravity IDE"),
    ("google-labs-code/stitch-skills", "Google Labs Stitch Design & UI Skills"),
    ("google/skills", "Google Official Agent Skills (Identity, Cloud, Ads)"),
    ("compnew2006/Spec-Kit-Antigravity-Skills", "Spec-Driven Development para Antigravity"),
    ("nroadley/Creating-Oneshot-Hero-Landing-Pages", "Omni Visual Parallax Landing Page Skill"),
    ("WilkoMarketing/antigravity-n8n-skills", "Antigravity n8n Automation Skills")
]


def clean_markdown_bloat(text: str) -> str:
    """Strips badges, HTML comments, repetitive links and empty blocks for token savings."""
    text = re.sub(r'<!--[\s\S]*?-->', '', text)
    text = re.sub(r'\[!\[.*?\]\(.*?\)\]\(.*?\)', '', text)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'<div align="center">[\s\S]*?<\/div>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<p align="center">[\s\S]*?<\/p>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<img\s+[^>]*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def sanitize_skill_name(name: str) -> str:
    """Sanitizes skill directory and frontmatter name."""
    clean = re.sub(r'[^a-zA-Z0-9_-]', '-', name.strip().lower())
    return re.sub(r'-+', '-', clean).strip('-')


def extract_or_build_frontmatter(content: str, fallback_name: str, fallback_desc: str) -> Tuple[dict, str]:
    """Ensures valid YAML frontmatter exists with name and description."""
    frontmatter = {"name": fallback_name, "description": fallback_desc}
    body = content

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            raw_fm = parts[1]
            body = parts[2].strip()
            name_m = re.search(r'^name:\s*(.+)$', raw_fm, re.MULTILINE)
            desc_m = re.search(r'^description:\s*(.+)$', raw_fm, re.MULTILINE)
            if name_m:
                frontmatter["name"] = name_m.group(1).strip().strip('"\'')
            if desc_m:
                frontmatter["description"] = desc_m.group(1).strip().strip('"\'')

    # Ensure description is concise and high density
    desc = frontmatter.get("description", fallback_desc)
    if not desc or desc.lower() == "none":
        first_line = [l for l in body.split('\n') if l.strip() and not l.startswith('#')]
        desc = (first_line[0][:150] if first_line else f"Skill de alta performance para Gemini: {fallback_name}")
    frontmatter["description"] = desc.strip()
    return frontmatter, body


def install_skill(skill_name: str, skill_content: str, description: str = "") -> Path:
    """Installs a skill in the hub and links it into .agents/skills."""
    clean_name = sanitize_skill_name(skill_name)
    target_dir = HUB_SKILLS / clean_name
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "SKILL.md"

    fm, body = extract_or_build_frontmatter(skill_content, clean_name, description or f"Skill otimizada para Google Gemini: {clean_name}")
    cleaned_body = clean_markdown_bloat(body)

    final_content = f"""---
name: {fm['name']}
description: {fm['description']}
---

{cleaned_body}
"""
    target_file.write_text(final_content, encoding='utf-8')

    # Maintain link in .agents/skills
    AGENTS_SKILLS.mkdir(parents=True, exist_ok=True)
    link_path = AGENTS_SKILLS / clean_name
    if not link_path.exists():
        rel_target = Path(f"../../skills/{clean_name}")
        link_path.symlink_to(rel_target)

    return target_file


def harvest_local_source(source_path: Path, prefix: str = "") -> int:
    """Harvests skills from a local directory."""
    count = 0
    if not source_path.exists():
        return 0

    print(f"[*] Inspecionando fonte local: {source_path.name}...")
    for root, _, files in os.walk(source_path):
        for f in files:
            if f.lower() == "skill.md":
                skill_file = Path(root) / f
                parent_name = skill_file.parent.name
                skill_name = f"{prefix}-{parent_name}" if prefix else parent_name
                try:
                    content = skill_file.read_text(encoding='utf-8', errors='replace')
                    install_skill(skill_name, content)
                    print(f"  [✓] Instalada: {sanitize_skill_name(skill_name)}")
                    count += 1
                except Exception as e:
                    print(f"  [!] Erro ao instalar {skill_name}: {e}")
    return count


def harvest_github_repo(repo: str, max_skills: int = 15) -> int:
    """Clones shallowly and extracts all SKILL.md files from a GitHub repository."""
    print(f"\n[*] Conectando ao repositório GitHub: {repo}...")
    count = 0
    with tempfile.TemporaryDirectory() as tmpdir:
        cmd = ["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", tmpdir]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            print(f"[!] Falha ao clonar {repo}: {res.stderr.strip()[:100]}")
            return 0

        repo_slug = sanitize_skill_name(repo.split('/')[-1])
        tmp_path = Path(tmpdir)
        for root, _, files in os.walk(tmp_path):
            if count >= max_skills:
                break
            for f in files:
                if f.lower() == "skill.md":
                    skill_file = Path(root) / f
                    parent_name = skill_file.parent.name
                    skill_name = f"{repo_slug}-{parent_name}" if parent_name != "skills" else f"{repo_slug}-core"
                    try:
                        content = skill_file.read_text(encoding='utf-8', errors='replace')
                        install_skill(skill_name, content)
                        print(f"  [✓] Skill importada com sucesso: {sanitize_skill_name(skill_name)}")
                        count += 1
                        if count >= max_skills:
                            break
                    except Exception as e:
                        print(f"  [!] Erro ao processar {skill_file}: {e}")

    return count


def search_and_harvest_github(query: str, limit_repos: int = 3, skills_per_repo: int = 5) -> int:
    """Searches GitHub for top skills repos and harvests them."""
    print(f"[*] Buscando repositórios no GitHub para a query: '{query}'...")
    cmd = [
        "gh", "search", "repos", query,
        "--sort", "stars",
        "--order", "desc",
        "--limit", str(limit_repos),
        "--json", "fullName,stargazersCount,description"
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"[!] Erro ao buscar no GitHub: {res.stderr}")
        return 0

    try:
        repos = json.loads(res.stdout)
    except Exception:
        return 0

    total_harvested = 0
    for r in repos:
        name = r.get("fullName")
        stars = r.get("stargazersCount", 0)
        desc = r.get("description", "")
        print(f"\n[★] Repositório encontrado: {name} (⭐ {stars}) — {desc[:80]}")
        total_harvested += harvest_github_repo(name, max_skills=skills_per_repo)

    return total_harvested


def sync_all_agents_symlinks() -> int:
    """Ensures every skill in skills/ is linked into .agents/skills."""
    AGENTS_SKILLS.mkdir(parents=True, exist_ok=True)
    count = 0
    for d in HUB_SKILLS.iterdir():
        if d.is_dir() and (d / "SKILL.md").exists():
            link = AGENTS_SKILLS / d.name
            if not link.exists():
                link.symlink_to(Path(f"../../skills/{d.name}"))
            count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description="Gemini Global Skills Scraper & Harvester para Antigravity")
    parser.add_argument("--all", action="store_true", help="Importa o acervo global completo de skills para Gemini e Antigravity")
    parser.add_argument("--google-official", action="store_true", help="Importa skills oficiais do ecossistema Google")
    parser.add_argument("--antigravity-top", action="store_true", help="Importa top skills da comunidade Antigravity IDE")
    parser.add_argument("--repo", help="Importa skills de um repositório GitHub específico (ex: 'owner/repo')")
    parser.add_argument("--local", help="Importa skills de um diretório local")
    parser.add_argument("--search", help="Busca repositórios no GitHub e extrai as melhores skills")
    parser.add_argument("--sync", action="store_true", help="Sincroniza todos os symlinks em .agents/skills")
    parser.add_argument("--list", action="store_true", help="Lista todas as skills atualmente instaladas no hub")

    args = parser.parse_args()

    print("╔══════════════════════════════════════════════════════════╗")
    print("║     🧙 GEMINI GLOBAL SKILLS SCRAPER & HARVESTER         ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    total = 0

    if args.google_official or args.all:
        print("═══ IMPORTANDO SKILLS OFICIAIS DO GOOGLE & STITCH ═══")
        # Local Google Skills
        local_google = WORKSPACE_ROOT / "02_agent_skills_e_harnesses" / "google-skills"
        total += harvest_local_source(local_google, prefix="google")
        
        # Local Stitch Skills (Google Labs)
        local_stitch = WORKSPACE_ROOT / "02_agent_skills_e_harnesses" / "stitch-skills"
        total += harvest_local_source(local_stitch, prefix="stitch")

    if args.antigravity_top or args.all:
        print("\n═══ IMPORTANDO SKILLS DE ALTA PERFORMANCE DO ANTIGRAVITY ═══")
        # Local Everything Antigravity
        local_antigravity = WORKSPACE_ROOT / "02_agent_skills_e_harnesses" / "everything-antigravity"
        total += harvest_local_source(local_antigravity, prefix="antigravity")

        # GitHub Repos
        for r_name, r_desc in [
            ("rominirani/antigravity-skills", "Google Dev Advocate Skills"),
            ("compnew2006/Spec-Kit-Antigravity-Skills", "Antigravity Spec-Kit")
        ]:
            total += harvest_github_repo(r_name, max_skills=6)

    if args.repo:
        total += harvest_github_repo(args.repo)

    if args.local:
        total += harvest_local_source(Path(args.local))

    if args.search:
        total += search_and_harvest_github(args.search)

    # Always ensure symlinks are synced
    synced = sync_all_agents_symlinks()

    if args.list or total > 0 or len(sys.argv) == 1:
        print(f"\n[✓] Operação concluída. Total de skills ativas no Hub: {synced}")
        print("\n=== SKILLS DO GEMINI REGISTRADAS NO HUB ===")
        for d in sorted(HUB_SKILLS.iterdir()):
            if d.is_dir() and (d / "SKILL.md").exists():
                name = d.name
                desc = "Sem descrição"
                for line in (d / "SKILL.md").read_text(encoding='utf-8', errors='ignore').split('\n')[:8]:
                    if line.startswith("description:"):
                        desc = line.replace("description:", "").strip()
                        break
                print(f"  • \033[1;36m{name:<38}\033[0m {desc[:75]}")


if __name__ == "__main__":
    main()
