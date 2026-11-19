#!/usr/bin/env python3
"""
skills_registry.py
==================
⚡ REGISTRO MESTRE E EXECUTOR DE 425+ SKILLS, 40 MCPS E SCRAPERS — AGENTES PYTHON
Indexação Dinâmica, Injeção de Contexto SOTA e Execução Soberana em Python 100%.

Permite que todo o ecossistema (skills de IA, Git, Cloudflare, Multiagentes,
Anti-Alucinação, MCPs, Scrapers, Discos e Nuvens) seja invocado, consultado
e afunilado diretamente sob a governança estrita do Coronel Revisor L9.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
SKILLS_DIR = HUB_ROOT / "skills"
ALT_SKILLS_DIR = Path("/home/doido/.gemini/config/skills")
PLUGINS_DIR = Path("/home/doido/.gemini/config/plugins")
MCP_CONFIG_PATH = Path("/home/doido/.gemini/antigravity/mcp_config.json")


@dataclass
class SkillDefinition:
    name: str
    description: str
    path: Path
    skill_file: Path
    category: str
    origin: str = "hub"
    has_scripts: bool = False
    scripts: list[str] = field(default_factory=list)
    instructions: str | None = None

    def get_full_instructions(self) -> str:
        """Lê o conteúdo do SKILL.md com cache em memória."""
        if self.instructions is None:
            if self.skill_file.exists():
                try:
                    self.instructions = self.skill_file.read_text(encoding="utf-8")
                except Exception as e:
                    self.instructions = f"Erro ao ler SKILL.md: {e}"
            else:
                self.instructions = "SKILL.md não encontrado."
        return self.instructions


class SkillRegistry:
    """Registro e Catalogador Soberano das 425+ Skills, 40 MCPs e Scrapers do Ecossistema."""

    CATEGORY_MAP = {
        "security": [
            "adversarial", "canary", "suffix", "jailbreak", "injection",
            "threat", "safety", "cyber", "auditor", "auth",
        ],
        "anti-hallucination": [
            "anti-hallucination", "evidence", "groundedness", "factual",
            "calibration", "brier", "dag", "claim", "reflection", "drift",
        ],
        "cloudflare": [
            "cf-", "cloudflare", "workers", "durable-objects", "k2",
            "turnstile", "sandbox", "basin", "wrangler",
        ],
        "multiagent": [
            "subagent", "swarm", "consensus", "director", "agentes",
            "moa", "orchestrat", "team", "supervisor",
        ],
        "git-mastery": [
            "git-", "worktree", "sparse-checkout", "bisect", "cherry-pick",
            "submodule", "tag", "amend", "stash",
        ],
        "mcp-protocol": [
            "mcp-", "jsonrpc", "backpressure", "stdio", "sse",
            "circuit-breaker", "framing", "drain", "schema",
        ],
        "evaluation": [
            "eval", "score", "judge", "benchmark", "promptfoo",
            "rubric", "nli", "contrastive",
        ],
        "optimization": [
            "context-caching", "compression", "token-budget", "sqz",
            "entropy", "pruning", "auto-cpufreq", "ananicy", "gamemode", "token-economy",
        ],
        "science-cheminformatics": [
            "chem", "protein", "biomolecular", "foldseek", "alphafold",
            "pubchem", "pdb", "rna", "gtex", "blast", "uniref", "uniprot",
            "dbsnp", "clinvar", "embl", "reactome", "jaspar", "opentargets",
            "europepmc", "pubmed",
        ],
        "cloud-data-gcp": [
            "gcp", "bigquery", "spark", "dataflow", "dataform",
            "dbt", "firebase", "neon", "postgres", "cloud-database", "google-cloud",
        ],
        "frontend-design": [
            "react", "nextjs", "stitch", "a11y", "design", "color",
            "visual", "accessibility", "generative_ui",
        ],
        "engineering": [
            "antigravity", "backend", "frontend", "tdd", "review",
            "verification", "speckit", "fast-api", "python", "scrapling", "crawl4ai",
        ],
    }

    def __init__(self) -> None:
        self.skills_dir = SKILLS_DIR if SKILLS_DIR.exists() else ALT_SKILLS_DIR
        self.plugins_dir = PLUGINS_DIR
        self._skills_cache: dict[str, SkillDefinition] = {}
        self._is_indexed = False

    @property
    def skills(self) -> dict[str, SkillDefinition]:
        """Acesso direto indexado ao dicionário mestre de skills."""
        if not self._is_indexed:
            self.index_skills()
        return self._skills_cache

    def index_skills(self, force_reload: bool = False) -> dict[str, SkillDefinition]:
        """Varre o diretório de skills e plugins construindo o índice mestre de 425+ skills."""
        if self._is_indexed and not force_reload:
            return self._skills_cache

        self._skills_cache.clear()

        # 1. Indexação das Skills do Hub Raiz (~322 skills)
        if self.skills_dir.exists():
            for entry in self.skills_dir.iterdir():
                if not entry.is_dir():
                    continue
                skill_file = entry / "SKILL.md"
                if not skill_file.exists():
                    continue
                self._register_skill(entry, skill_file, origin="hub")

        # 2. Indexação Ultrarrápida das Skills de Plugins (~145 skills em subpastas skills/ e skills.all/)
        if self.plugins_dir.exists():
            for plugin_entry in self.plugins_dir.iterdir():
                if not plugin_entry.is_dir() or plugin_entry.name.startswith("."):
                    continue
                plugin_name = plugin_entry.name
                origin = f"plugin:{plugin_name}"
                for s_dir_name in ("skills", "skills.all"):
                    s_dir = plugin_entry / s_dir_name
                    if not s_dir.exists() or not s_dir.is_dir():
                        continue
                    for sk_entry in s_dir.iterdir():
                        if sk_entry.is_dir():
                            sk_file = sk_entry / "SKILL.md"
                            if sk_file.exists():
                                self._register_skill(sk_entry, sk_file, origin=origin)
                        elif sk_entry.is_file() and sk_entry.name == "SKILL.md":
                            self._register_skill(s_dir, sk_entry, origin=origin)

        self._is_indexed = True
        return self._skills_cache

    def _register_skill(self, entry: Path, skill_file: Path, origin: str) -> None:
        """Extrai metadados e cataloga uma skill no cache."""
        name = entry.name
        desc = ""
        try:
            head = skill_file.read_text(encoding="utf-8", errors="ignore")[:1200]
            m_desc = re.search(r'description:\s*["\']?(.*?)["\']?\s*\n---', head, re.DOTALL)
            if m_desc:
                desc = m_desc.group(1).replace('\n', ' ').strip()
            else:
                m_desc_simple = re.search(r'description:\s*(.*?)\n', head)
                if m_desc_simple:
                    desc = m_desc_simple.group(1).strip().strip('"\'')
            if not desc:
                desc = f"Skill operacional {name} do ecossistema soberano."
        except Exception:
            desc = f"Skill operacional {name}."

        # Detecção de scripts auxiliares
        scripts_dir = entry / "scripts"
        scripts_list: list[str] = []
        if scripts_dir.exists() and scripts_dir.is_dir():
            try:
                scripts_list = [f.name for f in scripts_dir.iterdir() if f.is_file()]
            except Exception:
                scripts_list = []

        # Determinação da categoria
        cat = "general-engineering"
        lname = name.lower()
        for c_key, keywords in self.CATEGORY_MAP.items():
            if any(kw in lname for kw in keywords):
                cat = c_key
                break

        # Refinamento de categoria por plugin
        if origin.startswith("plugin:science") and cat == "general-engineering":
            cat = "science-cheminformatics"
        elif (origin.startswith("plugin:firebase") or origin.startswith("plugin:google-cloud")) and cat == "general-engineering":
            cat = "cloud-data-gcp"

        skill_def = SkillDefinition(
            name=name,
            description=desc,
            path=entry,
            skill_file=skill_file,
            category=cat,
            origin=origin,
            has_scripts=len(scripts_list) > 0,
            scripts=scripts_list,
        )

        # Se já existir do hub e estivermos no plugin, mantemos o hub com chave padrão e salvamos alias qualificado
        if name in self._skills_cache:
            qualified_name = f"{origin}:{name}"
            self._skills_cache[qualified_name] = skill_def
        else:
            self._skills_cache[name] = skill_def

    def get_skill(self, name: str) -> SkillDefinition | None:
        """Obtém definição de skill por nome exato ou alias qualificado."""
        if not self._is_indexed:
            self.index_skills()

        if name in self._skills_cache:
            return self._skills_cache[name]

        # Tenta buscar por sufixo caso tenha sido qualificado
        for k, v in self._skills_cache.items():
            if k.endswith(f":{name}") or v.name == name:
                return v
        return None

    def search_skills(self, query: str) -> list[SkillDefinition]:
        """
        Busca skills por correspondência exata ou classificação probabilística BM25/Token-Frequency.
        Afunila automaticamente queries complexas em linguagem natural para as skills mais relevantes.
        """
        if not self._is_indexed:
            self.index_skills()

        q = query.lower().strip()
        if not q:
            return []

        # 1. Correspondência exata por substring
        exact_results: list[SkillDefinition] = []
        for s in self._skills_cache.values():
            if (
                q in s.name.lower()
                or q in s.category.lower()
                or q in s.description.lower()
                or q in s.origin.lower()
            ):
                exact_results.append(s)

        if exact_results:
            return exact_results

        # 2. Afunilamento Multi-termo Ponderado (Token-Frequency / BM25)
        stopwords = {
            "para", "com", "uma", "das", "dos", "que", "propor", "este", "esta", "sobre",
            "pelo", "pela", "onde", "qual", "como", "quando", "todos", "todas", "nosso", "nossa",
        }
        tokens = [w for w in re.findall(r"\b\w{3,}\b", q) if w not in stopwords]
        if not tokens:
            return []

        scored: list[tuple[int, SkillDefinition]] = []
        for s in self._skills_cache.values():
            score = 0
            lname = s.name.lower()
            lcat = s.category.lower()
            ldesc = s.description.lower()
            for t in tokens:
                if t in lname:
                    score += 6
                if t in lcat:
                    score += 3
                if t in ldesc:
                    score += 1
            if score > 0:
                scored.append((score, s))

        scored.sort(key=lambda x: x[0], reverse=True)
        seen = set()
        ranked_results: list[SkillDefinition] = []
        for _, s in scored:
            if s.name not in seen:
                seen.add(s.name)
                ranked_results.append(s)
        return ranked_results

    def list_by_category(self) -> dict[str, list[SkillDefinition]]:
        """Agrupa todas as skills cadastradas por categoria soberana."""
        if not self._is_indexed:
            self.index_skills()

        grouped: dict[str, list[SkillDefinition]] = {}
        for s in self._skills_cache.values():
            grouped.setdefault(s.category, []).append(s)
        return grouped

    def list_all_mcps(self) -> dict[str, dict[str, Any]]:
        """Mapeia os 40 MCP Servers configurados em mcp_config.json."""
        if not MCP_CONFIG_PATH.exists():
            return {}

        try:
            data = json.loads(MCP_CONFIG_PATH.read_text(encoding="utf-8"))
            raw_servers = data.get("mcpServers", {})
        except Exception:
            return {}

        categorized_mcps: dict[str, dict[str, Any]] = {}
        for name, cfg in raw_servers.items():
            cmd = cfg.get("command", "")
            args = cfg.get("args", [])
            env_keys = list(cfg.get("env", {}).keys())

            # Tipo de runtime
            if "python" in cmd or any(".py" in a for a in args):
                runtime = "python"
            elif "node" in cmd or "npx" in cmd or "-mcp" in cmd:
                runtime = "node"
            elif "gk" in cmd:
                runtime = "binary_cli"
            else:
                runtime = "cloud_or_remote"

            # Categoria MCP
            lname = name.lower()
            if any(k in lname for k in ["crawl", "exa", "tavily", "apify", "search", "rapidapi", "scrape", "linkedin"]):
                cat = "scraping_and_search"
            elif any(k in lname for k in ["clickup", "linear", "gitkraken", "github", "context7"]):
                cat = "developer_and_task"
            elif any(k in lname for k in ["modelscope", "mistral", "e2b", "perplexity", "hf-mcp"]):
                cat = "ai_and_compute"
            elif any(k in lname for k in ["hostinger", "cloudflare"]):
                cat = "hosting_and_cloud"
            else:
                cat = "security_and_system"

            categorized_mcps[name] = {
                "name": name,
                "command": cmd,
                "args_count": len(args),
                "runtime": runtime,
                "category": cat,
                "env_keys": env_keys,
            }

        return categorized_mcps

    def list_scrapers(self) -> dict[str, dict[str, Any]]:
        """Retorna o arsenal de APIs e motores de raspagem web integrados."""
        return {
            "firecrawl": {
                "name": "Firecrawl SOTA Web Crawler & Scraper",
                "instances": ["firecrawl", "firecrawl-alt", "firecrawl-backup"],
                "capabilities": ["llm_extraction", "deep_crawl", "anti_bot_bypass", "clean_markdown"],
                "status": "active",
            },
            "exa": {
                "name": "Exa Neural Web Search & Fetcher",
                "instances": ["exa"],
                "capabilities": ["semantic_search", "similarity_search", "full_text_fetch", "date_filtering"],
                "status": "active",
            },
            "tavily": {
                "name": "Tavily AI Research & Search Engine",
                "instances": ["tavily", "tavily-remote"],
                "capabilities": ["qna_search", "deep_research", "topic_mapping", "citation_extract"],
                "status": "active",
            },
            "apify": {
                "name": "Apify Cloud Scraper Fleet",
                "instances": ["apify"],
                "capabilities": ["actor_cloud_execution", "social_media_scraping", "e_commerce_monitoring"],
                "status": "active",
            },
            "jsearch_rapidapi": {
                "name": "JSearch & RapidAPI Global Intelligence",
                "instances": ["jsearch", "rapidapi"],
                "capabilities": ["global_jobs_scraping", "salary_telemetry", "recruiter_intelligence"],
                "status": "active",
            },
            "crawl4ai": {
                "name": "Crawl4AI Asynchronous Engine (Python)",
                "instances": ["local_engine"],
                "capabilities": ["headless_browser", "markdown_conversion", "structured_chunking"],
                "status": "active",
            },
            "scrapling": {
                "name": "Scrapling Adaptive Undetectable Scraper",
                "instances": ["local_engine"],
                "capabilities": ["stealth_http", "tls_fingerprint_bypass", "cf_clearance_emulation"],
                "status": "active",
            },
            "selectolax_lexbor": {
                "name": "Selectolax Lexbor C-Powered Parser",
                "instances": ["local_engine"],
                "capabilities": ["sub_millisecond_css_selection", "html5_compliant_tree", "memory_efficiency"],
                "status": "active",
            },
            "curl_cffi": {
                "name": "curl_cffi TLS/JA3/JA4 Impersonator",
                "instances": ["local_engine"],
                "capabilities": ["chrome_safari_tls_mimic", "http2_multiplexing", "antibot_evasion"],
                "status": "active",
            },
            "trafilatura": {
                "name": "Trafilatura Main Text Extraction",
                "instances": ["local_engine"],
                "capabilities": ["boilerplate_removal", "article_extraction", "zero_noise_text"],
                "status": "active",
            },
        }

    def list_storage_and_clouds(self) -> dict[str, dict[str, Any]]:
        """Mapeia toda a infraestrutura física de discos, nuvens e cluster Android."""
        return {
            "cloudflare_r2": {
                "name": "Cloudflare R2 Object Storage",
                "buckets": ["antigravity-brain-backup", "ide-offload"],
                "tools": ["cloudflare_r2_ide_backup", "cloudflare_r2_ide_offload", "cloudflare_r2_list", "cloudflare_r2_upload"],
                "cost": "$0.00 (Egress Free)",
            },
            "google_drive": {
                "name": "Google Drive Cloud Vault",
                "scripts": ["scripts/export_clickup_to_drive.py", "scripts/upload_to_gdrive_kreftamarcio.py"],
                "purpose": "Backup de laudos periciais, dossiês consolidados e telemetria",
            },
            "hostinger_vps": {
                "name": "Hostinger Cloud Hosting & Domains",
                "mcp_servers": 7,
                "services": ["hosting", "wordpress", "agency-hosting", "domains", "dns", "billing", "reach"],
                "purpose": "Deploy de SaaS, landing pages e gestão de zonas DNS",
            },
            "ssd_sata_500gb_vault": {
                "name": "SSD SATA 500GB Local AI Servers Vault",
                "path": "/media/doido/DADOS/05_SSD_OFFLOAD/ai_servers_vault",
                "engines": [
                    "vLLM", "SGLang", "llama.cpp", "LocalAI", "TGI", "Ollama",
                    "Tabby", "Aphrodite-engine", "Xinference", "FastChat", "OpenLLM", "TensorRT-LLM",
                ],
                "purpose": "Hospedagem e offload de pesos LLM locais e servidores self-hosted",
            },
            "motorola_android_adb_bridge": {
                "name": "Motorola Android ADB Multi-Device Cluster",
                "scripts": ["src/adb_utils.py", "scripts/motorola_adb_daemon_forcer.py", "src/mcp_jio_cluster.py"],
                "devices": ["Motorola Edge 60 Neo"],
                "transport": "ADB over TCP/IP (:5555) + USB Daemons",
                "purpose": "Automação mobile nativa, bots Android, gestão remota e espelhamento",
            },
        }

    def get_ecosystem_stats(self) -> dict[str, Any]:
        """Calcula métricas consolidadas do ecossistema inteiro."""
        if not self._is_indexed:
            self.index_skills()

        mcps = self.list_all_mcps()
        scrapers = self.list_scrapers()
        clouds = self.list_storage_and_clouds()
        cats = self.list_by_category()

        hub_count = sum(1 for s in self._skills_cache.values() if s.origin == "hub")
        plugin_count = sum(1 for s in self._skills_cache.values() if s.origin.startswith("plugin:"))

        return {
            "total_skills_cataloged": len(self._skills_cache),
            "hub_skills": hub_count,
            "plugin_skills": plugin_count,
            "total_mcp_servers": len(mcps),
            "total_scrapers": len(scrapers),
            "total_storage_and_clouds": len(clouds),
            "categories": {k: len(v) for k, v in cats.items()},
        }

    def build_skill_prompt(self, skill_name: str, task: str) -> str:
        """Constrói o prompt enriquecido com as diretrizes formais da skill."""
        skill = self.get_skill(skill_name)
        if not skill:
            return task

        instructions = skill.get_full_instructions()
        return (
            f"### DIRETRIZES DA SKILL ESPECIALIZADA: '{skill.name}' (Origem: {skill.origin})\n"
            f"Categoria: {skill.category.upper()}\n"
            f"Descrição: {skill.description}\n\n"
            f"--- INSTRUÇÕES FORMAIS DA SKILL ---\n"
            f"{instructions[:3500]}\n"
            f"--- FIM DAS INSTRUÇÕES ---\n\n"
            f"### TAREFA A EXECUTAR SOB AS REGRAS DA SKILL:\n"
            f"{task}\n\n"
            f"Execute estritamente segundo as regras, convenções e restrições da skill acima. "
            f"Código 100% completo, sem placeholders e validável via ast.parse."
        )

    def build_sovereign_phd_prompt(
        self,
        task: str,
        skills_needed: list[str] | None = None,
        mcps_needed: list[str] | None = None,
    ) -> str:
        """
        Gera o SUPER PROMPT PHD DE AFUNILAMENTO UNIVERSAL.
        Afunila 425+ skills, 40 MCPs, scrapers e infraestrutura sob governança L9.
        """
        stats = self.get_ecosystem_stats()
        skills_section = ""
        if skills_needed:
            skills_section = "\n### SKILLS SELECIONADAS PARA INJEÇÃO IMEDIATA:\n"
            for sname in skills_needed:
                sk = self.get_skill(sname)
                if sk:
                    skills_section += f"- **{sk.name}** ({sk.category} | {sk.origin}): {sk.description[:120]}\n"

        mcp_section = ""
        if mcps_needed:
            mcp_section = "\n### SERVIDORES MCP REQUISITADOS PARA EXECUÇÃO:\n"
            for mname in mcps_needed:
                mcp_section += f"- **{mname}** (Invocar via call_mcp_tool ou CLI correspondente)\n"

        return f"""# 🧠 PROMPT PHD DE AFUNILAMENTO SOBERANO — /agentespython
**GOVERNANÇA DO CORONEL REVISOR L9 (ZERO-HALLUCINATION EVIDENCE GATE)**
**ECOSSISTEMA INTEGRADO:** {stats['total_skills_cataloged']} Skills | {stats['total_mcp_servers']} MCPs | {stats['total_scrapers']} Motores de Raspagem | 5 Nuvens/Discos

---

## 🎯 MANDATO OPERACIONAL
Você está atuando como o **Motor Central Soberano de IA em Python** sob o comando `/agentespython`.
Sua missão é executar a tarefa abaixo com rigor acadêmico de nível PhD, sem preâmbulos superficiais, com tipagem estrita (`from __future__ import annotations`), validação sintática AST imediata e total imunidade a alucinações.

### 🛡️ DIRETRIZES INVIOLÁVEIS DO CORONEL REVISOR:
1. **Evidence-First Gate:** Nenhuma afirmação ou código é aceito sem prova determinística. O código gerado DEVE compilar com `ast.parse` e passar no linter `ruff check`.
2. **Zero Placeholders:** Proibido o uso de `# TODO`, `pass`, `...` ou código truncado. Todo algoritmo deve estar implementado de ponta a ponta.
3. **Imunidade a Vazamento de Segredos:** Jamais expor chaves de API, tokens JWT ou senhas em texto puro. Sempre utilizar variáveis de ambiente seguras via `os.getenv()`.
4. **Governança de Token:** Máxima densidade informacional. Eliminar prolixidade e focar na solução computacional funcional.
{skills_section}{mcp_section}
---

## 📋 TAREFA DO USUÁRIO A AFUNILAR:
{task}

---

## ⚡ PROTOCOLO DE RESPOSTA ESPERADO:
- Apresente a arquitetura e formulação matemática/lógica em Português Brasileiro (PT-BR).
- Apresente o código de engenharia em Python 3.12+ (Pydantic v2, Dataclasses, AsyncIO).
- Adicione o bloco de auto-validação sintática ao final do script para homologação imediata.
"""

    def export_masterclass_catalog(self) -> dict[str, Any]:
        """Exporta o catálogo integral para síntese da Masterclass Soberana."""
        return {
            "stats": self.get_ecosystem_stats(),
            "categories": {cat: [s.name for s in skills] for cat, skills in self.list_by_category().items()},
            "mcps": self.list_all_mcps(),
            "scrapers": self.list_scrapers(),
            "clouds_and_storage": self.list_storage_and_clouds(),
        }


# Singleton Global do Registro
_GLOBAL_REGISTRY: SkillRegistry | None = None


def get_skill_registry() -> SkillRegistry:
    global _GLOBAL_REGISTRY
    if _GLOBAL_REGISTRY is None:
        _GLOBAL_REGISTRY = SkillRegistry()
        _GLOBAL_REGISTRY.index_skills()
    return _GLOBAL_REGISTRY
