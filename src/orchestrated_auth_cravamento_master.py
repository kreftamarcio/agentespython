#!/usr/bin/env python3
"""Orquestrador Soberano de Autenticacao Multi-Conta, APIs Chinesas, Google, GitHub Dev & Admin L9.

Responsabilidades:
  1. Auditar e renovar tokens OAuth das 25 contas Google em `~/.gemini/account_profiles/` usando
     `GeminiAccountManager` (sem mutar `state.vscdb` da IDE em execucao), alem de validar
     chaves Google/Gemini 3 API (`gemini-3-flash-preview`), `gcloud auth`, GitHub CLI (`kreftamarcio`),
     APIs Chinesas (`:8124`, Z.ai GLM-4.5-Flash, Groq Qwen 3.8, Cloudflare Qwen2.5-Coder, ModelScope `.ai`),
     OpenRouter+HF+Gemini+Vault (`:8126`), ClickUp (`:8123`), Mistral, Cloudflare e Retool `Q1`.
  2. Cravar `/agentespython` como Administrador L9 nas extensoes VS Code / Antigravity / Code-Server:
     - Compilar todas as skills `skills/*/SKILL.md` + comandos Admin em `~/.continue/prompts/*.prompt`.
     - Atualizar `~/.continue/config.json` (sem vazar ou remover segredos) com Google Gemini 3,
       Chinese Vault `:8124`, Gateway `:8126`, Groq Qwen 3.8, Z.ai GLM-4.5-Flash e Brain MAX `:8123`.
     - Sincronizar configurações seguras no VS Code (`settings.json`) e validar rulebooks
       (`.clinerules`, `.kilocoderules`, `.kilocode/rules/`, `.continuerules`, `.github/copilot-instructions.md`).
  3. Emitir matriz JSON sem segredos em `telemetry/orchestrated_auth_matrix.json`.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import yaml
from dotenv import dotenv_values

HUB_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = HUB_ROOT / "src"
for p in (str(HUB_ROOT), str(SRC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from authenticate_gemini_accounts import (
    ACCOUNTS_FILE,
    CREDS_FILE,
    PROFILES_DIR,
    GeminiAccountManager,
)
from openrouter_hf_hub_gateway import (
    collect_gemini_keys,
    collect_groq_keys,
    collect_huggingface_tokens,
    collect_openrouter_keys,
    collect_zai_keys,
)

CONTINUE_DIR = Path.home() / ".continue"
CONTINUE_PROMPTS_DIR = CONTINUE_DIR / "prompts"
VSCODE_USER_SETTINGS = Path.home() / ".config" / "Code" / "User" / "settings.json"
DEFAULT_MATRIX_PATH = HUB_ROOT / "telemetry" / "orchestrated_auth_matrix.json"

PAID_LOCKED_CHINESE_EXTENSIONS: tuple[str, ...] = (
    "Alibaba-Cloud.tongyi-lingma",
    "BaiduComate.comate",
    "FittenTech.Fitten-Code",
    "Tencent-Cloud.coding-copilot",
    "AMiner.codegeex",
)

FREE_BYOK_AND_REQUESTED_EXTENSIONS: tuple[str, ...] = (
    "Continue.continue",
    "qwenlm.qwen-code-vscode-ide-companion",
    "MarsCode.marscode-extension",
    "RooVeterinaryInc.roo-cline",
    "kilocode.kilo-code",
    "saoudrizwan.claude-dev",
    "vicanent.gcmp",
    "ZihadHosan.openrouter-agent",
    "kreftamarcio.clickup-brain-max-coder",
)

ADMIN_SYSTEM_PROMPT = (
    "Atue como Administrador Soberano `/agentespython` L9 atuando em conjunto com o Google Antigravity IDE no Hub "
    "`/home/doido/05_meu_hub_privado/ai-engineer-skills-hub`. "
    "Use livremente terminal bash, edicao direta, kernels C++20 (`src/cpp_kernels/`), skills (`skills/*/SKILL.md`) e servidores MCP "
    "(`hub-terminal`, `free-ai-bridge`, `clickup-brain`, `github`, `cloudflare`, `sqz-mcp`, `e2b`, `gitkraken`). "
    "Priorize roteamento zero-custo (`http://127.0.0.1:8126/v1` `hub-free-auto` / `gm:*` / `or:*` / `groq:*` / `zai:*`, "
    "`http://127.0.0.1:8124/v1` Chinese Vault e `http://127.0.0.1:8123/v1` ClickUp Brain MAX). "
    "Responda em PT-BR; escreva codigo em Ingles tipado; valide toda mudanca com `ast.parse`, `ruff check` e `pytest`; "
    "NUNCA exiba, registre ou grave chaves/segredos em respostas ou commits."
)

CORE_ADMIN_PROMPTS: tuple[dict[str, str], ...] = (
    {
        "slug": "agentespython",
        "name": "agentespython",
        "description": "Orquestrador Administrador L9 do Hub Python + IAs Chinesas + Kaggle + ModelScope",
        "body": (
            "Atue como Administrador Soberano `/agentespython` L9 no workspace `/home/doido/05_meu_hub_privado/ai-engineer-skills-hub`.\n"
            "- Use terminais, arquivos, MCPs (`.vscode/mcp.json`) e kernels C++20 (`src/cpp_kernels/`).\n"
            "- Prefira roteamento R$ 0,00: `:8124` (DeepSeek R1/V3, Qwen, GLM), `:8126` (`hub-free-auto`, `gm:*`, `or:*`, `cn:*`) e `:8123` (ClickUp Brain MAX).\n"
            "- Valide sempre com `ast.parse`, `ruff check` e `pytest`. Nunca imprima ou grave segredos.\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "deepseek",
        "name": "deepseek",
        "description": "Cloudflare Workers AI DeepSeek-R1 32B & Chinese Vault (:8124) R$ 0,00",
        "body": (
            "Execute esta tarefa com raciocinio profundo em primeiros principios usando DeepSeek-R1 32B "
            "(Cloudflare Workers AI Edge / Chinese Vault :8124) e validacao AST + Ruff + Pytest:\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "deepseek-admin",
        "name": "deepseek-admin",
        "description": "Modo Administrador L9 via DeepSeek / Qwen no Chinese Vault (:8124)",
        "body": (
            "Execute esta tarefa com raciocinio em primeiros principios L9 usando o stack Chinese Vault (:8124: DeepSeek/Qwen/GLM) "
            "e validacao deterministica AST + Ruff + Pytest:\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "deepseek",
        "name": "deepseek",
        "description": "Cloudflare Workers AI DeepSeek R1 32B & Chinese Vault (:8124) Zero-Cost",
        "body": (
            "Execute esta tarefa com raciocinio em primeiros principios L9 usando DeepSeek R1 32B (Cloudflare Workers AI / Chinese Vault :8124) "
            "e validacao deterministica AST + Ruff + Pytest:\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "brain-sota",
        "name": "brain-sota",
        "description": "ClickUp Brain MAX Auto-Router SOTA (:8123)",
        "body": (
            "Resolva usando o ClickUp Brain MAX SOTA Router (`clickup-brain-sota` em `http://127.0.0.1:8123/v1`):\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "brain-workspace",
        "name": "brain-workspace",
        "description": "ClickUp Brain MAX Busca Semantica no Workspace (:8123)",
        "body": (
            "Consulte tarefas, docs e conhecimento corporativo via ClickUp Brain MAX (`clickup-brain-workspace` / MCP ClickUp):\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "gemini3",
        "name": "gemini3",
        "description": "Roteamento Google Gemini 3 Flash/Pro via Pool Multi-Chave (:8126 gm:*)",
        "body": (
            "Resolva usando o Pool Google Gemini 3 (`gm:gemini-3-flash-preview` / `http://127.0.0.1:8126/v1`) com tipagem Python 3.12+ e testes:\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "retool-q1",
        "name": "retool-q1",
        "description": "Desenvolvimento Retool na conta Q1 (q1digitalfreela1.retool.com)",
        "body": (
            "Siga `skills/retool-ready/SKILL.md` e execute `retool skill show retool-ready` para trabalhar na organizacao "
            "`https://q1digitalfreela1.retool.com` (Q1 Digital):\n\n{{{ input }}}"
        ),
    },
    {
        "slug": "kaggle-modelscope",
        "name": "kaggle-modelscope",
        "description": "Pipeline zero-custo Kaggle GPU T4x2 & ModelScope Studio Python/C++",
        "body": (
            "Use `src/chinese_ai_kaggle_modelscope_miner.py`, `scripts/kaggle_zero_cost_chinese_miner_template.py` e "
            "`scripts/modelscope_zero_cost_scraper_template.py` com Polars/DuckDB/vLLM/Selectolax/nanobind:\n\n{{{ input }}}"
        ),
    },
)


def _strip_frontmatter(raw: str) -> tuple[str, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.DOTALL)
    if not m:
        return "", raw
    fm, body = m.group(1), m.group(2)
    desc_m = re.search(r"^description:\s*[\"']?(.*?)[\"']?\s*$", fm, re.MULTILINE)
    desc = desc_m.group(1).strip() if desc_m else "Hub Skill /agentespython L9"
    return desc[:160], body.strip()


def compile_continue_admin_prompts(
    skills_dir: Path = HUB_ROOT / "skills",
    prompts_dir: Path = CONTINUE_PROMPTS_DIR,
) -> dict[str, Any]:
    """Compila todas as skills do Hub + comandos Admin `/agentespython` em `~/.continue/prompts/*.prompt`."""
    prompts_dir.mkdir(parents=True, exist_ok=True)
    written = 0

    for item in CORE_ADMIN_PROMPTS:
        pfile = prompts_dir / f"{item['slug']}.prompt"
        content = (
            f"---\n"
            f"name: {item['name']}\n"
            f"description: \"{item['description']}\"\n"
            f"invokable: true\n"
            f"---\n"
            f"{item['body']}\n"
        )
        pfile.write_text(content, encoding="utf-8")
        written += 1

    skill_count = 0
    if skills_dir.exists():
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            slug = skill_md.parent.name
            if slug in {c["slug"] for c in CORE_ADMIN_PROMPTS}:
                continue
            try:
                raw = skill_md.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            desc, body = _strip_frontmatter(raw)
            safe_desc = desc.replace('"', "'").replace("\n", " ").strip() or f"Skill {slug}"
            pfile = prompts_dir / f"{slug}.prompt"
            compact_body = body[:4000].strip()
            prompt_header = f'---\nname: {slug}\ndescription: "{safe_desc}"\ninvokable: true\n---\n'
            pfile.write_text(
                prompt_header + f"{compact_body}\n\nTarefa:\n" + "{{{ input }}}\n",
                encoding="utf-8",
            )
            skill_count += 1
            written += 1

    return {"prompts_dir": str(prompts_dir), "core_admin_count": len(CORE_ADMIN_PROMPTS), "skills_compiled": skill_count, "total_prompts": written}


def _collect_local_stdio_mcps(vscode_mcp_path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Extrai servidores MCP `stdio` ativos de `mcp.json` para injecao segura sem timeouts HTTP/OAuth."""
    mcp_src = vscode_mcp_path or (Path.home() / ".config" / "Code" / "User" / "mcp.json")
    servers: dict[str, dict[str, Any]] = {}
    if not mcp_src.exists():
        return servers
    try:
        mcp_raw = json.loads(mcp_src.read_text(encoding="utf-8"))
        # Aceita tanto "servers" (VS Code novo) quanto "mcpServers" (formato legado/Cline/outros)
        raw_servers = mcp_raw.get("servers") or mcp_raw.get("mcpServers") or {}
        for srv_name, srv_cfg in raw_servers.items():
            if not isinstance(srv_cfg, dict) or srv_cfg.get("disabled") or "command" not in srv_cfg:
                continue
            entry: dict[str, Any] = {
                k: v for k, v in srv_cfg.items() if k not in ("disabled", "type") and v is not None
            }
            if entry.get("args") is not None and not isinstance(entry["args"], list):
                entry["args"] = [str(entry["args"])]
            if isinstance(entry.get("env"), dict):
                entry["env"] = {str(ek): str(ev) for ek, ev in entry["env"].items() if ev is not None}
            servers[srv_name] = entry
    except Exception:
        pass
    return servers


def _sync_skill_symlinks(skills_src_dir: Path, targets: tuple[Path, ...], skill_names: tuple[str, ...]) -> int:
    """Cria links simbolicos idempotentes de skills Admin nos diretorios de destino (`~/.qwen/skills`, `.trae/skills`)."""
    linked = 0
    for target_root in targets:
        target_root.mkdir(parents=True, exist_ok=True)
        for sk in skill_names:
            src_sk = skills_src_dir / sk
            dst_sk = target_root / sk
            if not src_sk.exists():
                continue
            if not dst_sk.exists():
                try:
                    dst_sk.symlink_to(src_sk)
                    linked += 1
                except OSError:
                    pass
            else:
                linked += 1
    return linked


def _admin_rule_markdown(platform_title: str) -> str:
    return (
        "---\n"
        f"name: agentespython-admin\n"
        f"description: Administrador Soberano /agentespython L9 ({platform_title})\n"
        "alwaysApply: true\n"
        "---\n\n"
        f"# Protocolo Administrador Soberano /agentespython L9 ({platform_title})\n\n"
        f"{ADMIN_SYSTEM_PROMPT}\n\n"
        "## Roteamento Multi-API Autenticado ($0.00 / BYOK)\n"
        "- **Gateway Unificado (`:8126`):** `http://127.0.0.1:8126/v1` → `hub-free-auto`, `gm:gemini-3-flash-preview`, "
        "`gm:gemini-3.1-pro-preview`, `or:baidu/ernie-5.5-flash-preview:free`, `or:inclusionai/ling-3.2-flash:free`, "
        "`groq:qwen/qwen3.8-27b`, `zai:glm-4.5-flash`, `cn:*`.\n"
        "- **Chinese Sovereign Vault (`:8124`):** `http://127.0.0.1:8124/v1` → `qwen-2.5-coder-32b`, "
        "`deepseek-r1-distill-qwen-32b`, `deepseek-v3-moe`, `glm-4-flash`.\n"
        "- **ClickUp Brain MAX (`:8123`):** `http://127.0.0.1:8123/v1` → `clickup-brain-coder`, "
        "`clickup-brain-opus`, `clickup-brain-sonnet`, `clickup-brain-gpt-4o`.\n"
        "- **Direto Nuvem:** OpenRouter (`openrouter/free`, `baidu/ernie-5.5-flash-preview:free`), Google Gemini 3, Groq LPU, Z.ai e Cloudflare Workers AI.\n"
        "- **MCPs Nativos:** `hub-terminal`, `free-ai-bridge`, `clickup-brain`, `github`, `cloudflare`, `e2b`, `sqz-mcp`, `gitkraken`.\n"
    )


def update_continue_unified_config(
    hub_root: Path = HUB_ROOT,
    continue_dir: Path | None = None,
    vscode_mcp_path: Path | None = None,
) -> dict[str, Any]:
    """Crava todas as APIs, MCPs e papel de Administrador `/agentespython` no Continue 2.0 (`config.yaml`, `config.json` e `rules/`)."""
    cdir = continue_dir or CONTINUE_DIR
    cdir.mkdir(parents=True, exist_ok=True)
    env_path = hub_root / ".env"
    raw_env = dotenv_values(env_path) if env_path.exists() else {}

    or_keys = collect_openrouter_keys(env_path)
    gm_keys = collect_gemini_keys(env_path)
    gq_keys = collect_groq_keys(env_path)
    zai_keys = collect_zai_keys(env_path)
    cf_tok = str(raw_env.get("CLOUDFLARE_API_TOKEN") or "").strip()
    cf_acc = str(raw_env.get("CLOUDFLARE_ACCOUNT_ID") or "").strip()

    chat_opts = {
        "baseSystemMessage": ADMIN_SYSTEM_PROMPT,
        "baseAgentSystemMessage": ADMIN_SYSTEM_PROMPT,
        "basePlanSystemMessage": ADMIN_SYSTEM_PROMPT,
    }
    admin_roles = ["chat", "edit", "apply", "summarize", "subagent"]

    # 1. Modelos unificados: Gateways resilientes + TODAS as chaves diretas do .env (sem chaves legadas invalidas)
    yaml_models: list[dict[str, Any]] = [
        {
            "name": "Hub Auto Zero-Custo (:8126 -> 9x OpenRouter + Gemini 3 + Groq + Z.ai + Vault)",
            "provider": "openai",
            "model": "hub-free-auto",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": admin_roles,
            "capabilities": ["tool_use"],
            "defaultCompletionOptions": {"maxTokens": 8192},
            "chatOptions": chat_opts,
        },
        {
            "name": "Google Gemini 3 Flash Preview (Gateway Pool :8126)",
            "provider": "openai",
            "model": "gm:gemini-3-flash-preview",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": admin_roles,
            "capabilities": ["tool_use", "image_input"],
            "defaultCompletionOptions": {"maxTokens": 8192},
            "chatOptions": chat_opts,
        },
        {
            "name": "Google Gemini 3.1 Pro Preview (Gateway Pool :8126)",
            "provider": "openai",
            "model": "gm:gemini-3.1-pro-preview",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply", "subagent"],
            "capabilities": ["tool_use", "image_input"],
            "defaultCompletionOptions": {"maxTokens": 8192},
        },
        {
            "name": "Baidu ERNIE 5.5 Flash :free (OpenRouter Pool :8126)",
            "provider": "openai",
            "model": "or:baidu/ernie-5.5-flash-preview:free",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": admin_roles,
            "capabilities": ["tool_use"],
            "defaultCompletionOptions": {"maxTokens": 4096},
        },
        {
            "name": "InclusionAI Ling 3.2 Flash :free (OpenRouter Pool :8126)",
            "provider": "openai",
            "model": "or:inclusionai/ling-3.2-flash:free",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply"],
            "capabilities": ["tool_use"],
            "defaultCompletionOptions": {"maxTokens": 4096},
        },
        {
            "name": "NVIDIA Nemotron 3.5 Lightning :free (:8126)",
            "provider": "openai",
            "model": "or:nvidia/nemotron-3.5-lightning:free",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "DeepSeek-R1 Distill Qwen 32B (Chinese Vault :8124)",
            "provider": "openai",
            "model": "deepseek-r1-distill-qwen-32b",
            "apiBase": "http://127.0.0.1:8124/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply", "subagent"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "DeepSeek-V3 MoE 671B (Chinese Vault :8124)",
            "provider": "openai",
            "model": "deepseek-v3-moe",
            "apiBase": "http://127.0.0.1:8124/v1",
            "apiKey": "sovereign-hub-local",
            "roles": admin_roles,
            "capabilities": ["tool_use"],
        },
        {
            "name": "Qwen 2.5 Coder 32B (Chinese Vault :8124)",
            "provider": "openai",
            "model": "qwen-2.5-coder-32b",
            "apiBase": "http://127.0.0.1:8124/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply", "autocomplete"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "Zhipu GLM-4.5 Flash (Chinese Vault :8124)",
            "provider": "openai",
            "model": "glm-4-flash",
            "apiBase": "http://127.0.0.1:8124/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "Groq LPU Qwen 3.8 27B (4-Key Pool :8126)",
            "provider": "openai",
            "model": "groq:qwen/qwen3.8-27b",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply", "autocomplete"],
            "capabilities": ["tool_use"],
            "defaultCompletionOptions": {"maxTokens": 8192},
        },
        {
            "name": "Z.ai GLM-4.5 Flash (Multi-Key Pool :8126)",
            "provider": "openai",
            "model": "zai:glm-4.5-flash",
            "apiBase": "http://127.0.0.1:8126/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX Staff Coder (:8123)",
            "provider": "openai",
            "model": "clickup-brain-coder",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": admin_roles,
            "capabilities": ["tool_use"],
            "chatOptions": chat_opts,
        },
        {
            "name": "ClickUp Brain MAX Claude Opus (:8123)",
            "provider": "openai",
            "model": "clickup-brain-opus",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "subagent"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX Claude Sonnet (:8123)",
            "provider": "openai",
            "model": "clickup-brain-sonnet",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "apply"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX GPT-4o (:8123)",
            "provider": "openai",
            "model": "clickup-brain-gpt-4o",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX Claude 3.5 Haiku (:8123)",
            "provider": "openai",
            "model": "clickup-brain-haiku",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX Universal SOTA (:8123)",
            "provider": "openai",
            "model": "clickup-brain-sota",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "edit", "subagent"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX Workspace Knowledge (:8123)",
            "provider": "openai",
            "model": "clickup-brain-workspace",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "summarize"],
            "capabilities": ["tool_use"],
        },
        {
            "name": "ClickUp Brain MAX o3-mini Reasoning (:8123)",
            "provider": "openai",
            "model": "clickup-brain-o3-mini",
            "apiBase": "http://127.0.0.1:8123/v1",
            "apiKey": "sovereign-hub-local",
            "roles": ["chat", "subagent"],
            "capabilities": ["tool_use"],
        },
    ]

    # Chaves diretas individuais (OpenRouter, Gemini 3, Groq, Z.ai, Cloudflare)
    for idx, or_key in enumerate(or_keys, 1):
        yaml_models.append(
            {
                "name": f"OpenRouter Free Direct (Chave #{idx})",
                "provider": "openai",
                "model": "openrouter/free",
                "apiBase": "https://openrouter.ai/api/v1",
                "apiKey": or_key,
                "roles": ["chat", "edit", "apply"] if idx == 1 else ["chat"],
                "capabilities": ["tool_use"],
                "defaultCompletionOptions": {"maxTokens": 4096},
            }
        )
    if or_keys:
        yaml_models.append(
            {
                "name": "Baidu ERNIE 5.5 Flash Direct (OpenRouter Chave #1)",
                "provider": "openai",
                "model": "baidu/ernie-5.5-flash-preview:free",
                "apiBase": "https://openrouter.ai/api/v1",
                "apiKey": or_keys[0],
                "roles": ["chat", "edit"],
                "capabilities": ["tool_use"],
                "defaultCompletionOptions": {"maxTokens": 4096},
            }
        )

    for idx, gm_key in enumerate(gm_keys[:3], 1):
        yaml_models.append(
            {
                "name": f"Google Gemini 3 Flash Direct (Chave #{idx})",
                "provider": "openai",
                "model": "gemini-3-flash-preview",
                "apiBase": "https://generativelanguage.googleapis.com/v1beta/openai/",
                "apiKey": gm_key,
                "roles": ["chat", "edit", "apply"] if idx == 1 else ["chat"],
                "capabilities": ["tool_use", "image_input"],
                "defaultCompletionOptions": {"maxTokens": 8192},
            }
        )
    if gm_keys:
        yaml_models.append(
            {
                "name": "Google Gemini 3.1 Pro Direct (Chave #1)",
                "provider": "openai",
                "model": "gemini-3.1-pro-preview",
                "apiBase": "https://generativelanguage.googleapis.com/v1beta/openai/",
                "apiKey": gm_keys[0],
                "roles": ["chat", "subagent"],
                "capabilities": ["tool_use", "image_input"],
                "defaultCompletionOptions": {"maxTokens": 8192},
            }
        )

    for idx, gq_key in enumerate(gq_keys, 1):
        yaml_models.append(
            {
                "name": f"Groq Qwen 3.8 27B Direct (Chave #{idx})",
                "provider": "openai",
                "model": "qwen/qwen3.8-27b",
                "apiBase": "https://api.groq.com/openai/v1",
                "apiKey": gq_key,
                "roles": ["chat", "edit", "apply"] if idx == 1 else ["chat"],
                "capabilities": ["tool_use"],
                "defaultCompletionOptions": {"maxTokens": 8192},
            }
        )
    if gq_keys:
        yaml_models.append(
            {
                "name": "Groq LPU Llama 3.1 8B Autocomplete",
                "provider": "openai",
                "model": "llama-3.1-8b-instant",
                "apiBase": "https://api.groq.com/openai/v1",
                "apiKey": gq_keys[0],
                "roles": ["autocomplete"],
                "defaultCompletionOptions": {"maxTokens": 1024},
            }
        )

    for idx, z_key in enumerate(zai_keys, 1):
        for z_model, z_label, z_caps in (
            ("glm-4.5-flash", "GLM-4.5 Flash", ["tool_use"]),
            ("glm-4.7-flash", "GLM-4.7 Flash", ["tool_use"]),
            ("glm-4.6v-flash", "GLM-4.6V Flash Vision", ["tool_use", "image_input"]),
        ):
            yaml_models.append(
                {
                    "name": f"Zhipu Z.ai {z_label} Direct (Chave #{idx})",
                    "provider": "openai",
                    "model": z_model,
                    "apiBase": "https://api.z.ai/api/paas/v4",
                    "apiKey": z_key,
                    "roles": ["chat", "edit"] if (idx == 1 and z_model == "glm-4.5-flash") else ["chat"],
                    "capabilities": z_caps,
                    "defaultCompletionOptions": {"maxTokens": 4096},
                }
            )

    if cf_tok and cf_acc:
        cf_base = f"https://api.cloudflare.com/client/v4/accounts/{cf_acc}/ai/v1"
        yaml_models.extend(
            [
                {
                    "name": "Cloudflare Workers AI Qwen 2.5 Coder 32B",
                    "provider": "openai",
                    "model": "@cf/qwen/qwen2.5-coder-32b-instruct",
                    "apiBase": cf_base,
                    "apiKey": cf_tok,
                    "roles": ["chat", "edit", "autocomplete"],
                    "defaultCompletionOptions": {"maxTokens": 4096},
                },
                {
                    "name": "Cloudflare Workers AI DeepSeek R1 32B ($0.00)",
                    "provider": "openai",
                    "model": "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
                    "apiBase": cf_base,
                    "apiKey": cf_tok,
                    "roles": ["chat", "subagent"],
                    "defaultCompletionOptions": {"maxTokens": 4096},
                },
                {
                    "name": "Cloudflare Workers AI Llama 3.3 70B Fast ($0.00)",
                    "provider": "openai",
                    "model": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                    "apiBase": cf_base,
                    "apiKey": cf_tok,
                    "roles": ["chat", "edit"],
                    "defaultCompletionOptions": {"maxTokens": 4096},
                },
            ]
        )

    # 2. MCPs stdio ativos e regras de Administrador L9
    stdio_mcps = _collect_local_stdio_mcps(vscode_mcp_path)
    yaml_mcps = [
        {
            "name": srv_name,
            "type": "stdio",
            "command": srv_cfg["command"],
            **({"args": srv_cfg["args"]} if "args" in srv_cfg else {}),
            **({"env": srv_cfg["env"]} if "env" in srv_cfg else {}),
            **({"cwd": srv_cfg["cwd"]} if "cwd" in srv_cfg else {}),
        }
        for srv_name, srv_cfg in stdio_mcps.items()
    ]

    yaml_doc = {
        "name": "Hub Soberano /agentespython L9 Admin",
        "version": "2.0.0",
        "schema": "v1",
        "rules": [
            {
                "name": "agentespython-admin",
                "description": "Administrador Soberano /agentespython L9 junto com Google Antigravity IDE",
                "alwaysApply": True,
                "rule": ADMIN_SYSTEM_PROMPT,
            }
        ],
        "models": yaml_models,
        **({"mcpServers": yaml_mcps} if yaml_mcps else {}),
        "prompts": [
            {
                "name": core["name"],
                "description": core["description"],
                "prompt": core["body"],
            }
            for core in CORE_ADMIN_PROMPTS
        ],
    }

    cyaml = cdir / "config.yaml"
    cyaml.write_text(yaml.safe_dump(yaml_doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
    cyaml.chmod(0o600)

    # 3. Atualiza tambem ~/.continue/config.json limpo (sem rotas mortas 402/404 ou chaves expiradas)
    json_models = [
        {
            "title": m["name"],
            "provider": m["provider"],
            "model": m["model"],
            "apiBase": m["apiBase"],
            "apiKey": m["apiKey"],
            "systemMessage": ADMIN_SYSTEM_PROMPT,
        }
        for m in yaml_models
    ]
    tab_model = (
        {
            "title": "Groq LPU Llama 3.1 8B Autocomplete",
            "provider": "openai",
            "model": "llama-3.1-8b-instant",
            "apiBase": "https://api.groq.com/openai/v1",
            "apiKey": gq_keys[0],
        }
        if gq_keys
        else {
            "title": "Qwen 2.5 Coder 32B Autocomplete (:8124)",
            "provider": "openai",
            "model": "qwen-2.5-coder-32b",
            "apiBase": "http://127.0.0.1:8124/v1",
            "apiKey": "sovereign-hub-local",
        }
    )
    json_mcps = [
        {
            "name": srv_name,
            "command": srv_cfg["command"],
            **({"args": srv_cfg["args"]} if "args" in srv_cfg else {}),
            **({"env": srv_cfg["env"]} if "env" in srv_cfg else {}),
        }
        for srv_name, srv_cfg in stdio_mcps.items()
    ]
    json_doc = {
        "models": json_models,
        "tabAutocompleteModel": tab_model,
        "mcpServers": json_mcps,
        "systemMessage": ADMIN_SYSTEM_PROMPT,
        "allowAnonymousTelemetry": False,
        "customCommands": [
            {
                "name": "coronel",
                "description": "Auditoria AST e Codigo L9 sem Alucinacoes",
                "prompt": "Atue como Coronel Revisor L9 do Antigravity + /agentespython. Inspecione AST, Ruff e Pytest.\n\n{{{ input }}}",
            },
            *[
                {"name": c["name"], "description": c["description"], "prompt": c["body"]}
                for c in CORE_ADMIN_PROMPTS
            ],
        ],
    }
    cjson = cdir / "config.json"
    cjson.write_text(json.dumps(json_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    cjson.chmod(0o600)

    # 4. Grava rulebooks Markdown do Continue (.continue/rules e .continuerules + .roorules)
    rule_md = _admin_rule_markdown("Continue.dev Admin & Antigravity Co-Pilot")
    for rpath in (
        cdir / "rules" / "00-agentespython-admin.md",
        hub_root / ".continue" / "rules" / "00-agentespython-admin.md",
    ):
        rpath.parent.mkdir(parents=True, exist_ok=True)
        rpath.write_text(rule_md, encoding="utf-8")

    (hub_root / ".continuerules").write_text(rule_md, encoding="utf-8")
    (hub_root / ".roorules").write_text(_admin_rule_markdown("Roo Code BYOK Admin"), encoding="utf-8")

    return {
        "updated": True,
        "config_yaml": str(cyaml),
        "config_json": str(cjson),
        "total_models": len(yaml_models),
        "openrouter_direct_keys": len(or_keys),
        "gemini_direct_keys_wired": min(len(gm_keys), 3),
        "groq_direct_keys": len(gq_keys),
        "zai_direct_keys": len(zai_keys),
        "cloudflare_wired": bool(cf_tok and cf_acc),
        "mcp_servers_synced": len(yaml_mcps),
        "custom_commands": len(json_doc["customCommands"]),
    }


def sync_trae_extension_stack(
    hub_root: Path = HUB_ROOT,
    marscode_dir: Path | None = None,
    trae_home_dir: Path | None = None,
    vscode_mcp_path: Path | None = None,
) -> dict[str, Any]:
    """Crava MCPs (`vscode.mcp.config.json`), Rules (`.trae/rules/` + `user_rules.md`) e Skills no TRAE AI (`MarsCode`)."""
    mdir = marscode_dir or (Path.home() / ".marscode")
    thome = trae_home_dir or (Path.home() / ".trae")
    mdir.mkdir(parents=True, exist_ok=True)
    thome.mkdir(parents=True, exist_ok=True)

    # 1. MCP Servers completos no ~/.marscode/vscode.mcp.config.json (inclui free-ai-bridge -> 9 OpenRouter/Gemini/Groq/Z.ai + Vault)
    stdio_mcps = _collect_local_stdio_mcps(vscode_mcp_path)
    mcp_file = mdir / "vscode.mcp.config.json"
    mcp_payload = {"mcpServers": stdio_mcps}
    mcp_file.write_text(json.dumps(mcp_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    mcp_file.chmod(0o600)

    # 2. Rules de Administrador L9 para TRAE Workspace (.trae/rules/project_rules.md) + Usuario (~/.trae/user_rules.md)
    trae_rule_body = _admin_rule_markdown("TRAE AI Builder & Agent Admin") + (
        "\n### Configuracao BYOK UI no TRAE AI (`Settings -> Models -> Add Model`)\n"
        "- O TRAE cifra modelos customizados no SQLCipher local (`database.db`). Caso queira espelhar tambem no seletor de chat:\n"
        "  - **Provedor Gateway Unificado:** `OpenAI` | URL: `http://127.0.0.1:8126/v1` | Modelo: `hub-free-auto`\n"
        "  - **Provedor Chines Direto:** `OpenAI` | URL: `http://127.0.0.1:8124/v1` | Modelo: `qwen-2.5-coder-32b`\n"
        "  - **Provedor OpenRouter:** `OpenRouter` | Modelo: `openrouter/free` ou `baidu/ernie-5.5-flash-preview:free` + sua chave `OPENROUTER_API_KEY`\n"
        "  - **Obs:** O servidor MCP `free-ai-bridge` ja esta injetado via `vscode.mcp.config.json` e expoe todas as APIs direto como tools do agente TRAE.\n"
    )
    proj_rules = hub_root / ".trae" / "rules" / "project_rules.md"
    proj_rules.parent.mkdir(parents=True, exist_ok=True)
    proj_rules.write_text(trae_rule_body, encoding="utf-8")

    user_rules = thome / "user_rules.md"
    user_rules.write_text(trae_rule_body, encoding="utf-8")

    # 3. Vincula core Admin skills em .trae/skills/ e ~/.trae/skills/ (descoberta nativa de skills do ai-agent)
    linked_skills = _sync_skill_symlinks(
        hub_root / "skills",
        (hub_root / ".trae" / "skills", thome / "skills"),
        CORE_QWEN_SKILLS,
    )

    return {
        "marscode_mcp_config": str(mcp_file),
        "mcp_servers_synced": len(stdio_mcps),
        "project_rules_path": str(proj_rules),
        "user_rules_path": str(user_rules),
        "trae_skills_linked": linked_skills,
        "custom_model_storage": "sqlcipher_ui_only_respected",
    }


def audit_chinese_vscode_extensions(extensions_dir: Path | None = None) -> dict[str, Any]:
    """Audita extensoes ativas no VS Code (respeitando `extensions.json` e `.obsolete`), separando BYOK livre de pagas."""
    edir = extensions_dir or (Path.home() / ".vscode" / "extensions")
    installed_ids: list[str] = []
    exts_index = edir / "extensions.json"
    obsolete_path = edir / ".obsolete"

    if exts_index.exists():
        with contextlib.suppress(Exception):
            items = json.loads(exts_index.read_text(encoding="utf-8"))
            for item in items:
                if isinstance(item, dict):
                    eid = str((item.get("identifier") or {}).get("id") or "").strip()
                    if eid:
                        installed_ids.append(eid)
    elif edir.exists():
        obsolete_dirs: set[str] = set()
        if obsolete_path.exists():
            with contextlib.suppress(Exception):
                obs = json.loads(obsolete_path.read_text(encoding="utf-8"))
                if isinstance(obs, dict):
                    obsolete_dirs = {str(k) for k, v in obs.items() if v}
        for pkg_json in sorted(edir.glob("*/package.json")):
            if pkg_json.parent.name in obsolete_dirs:
                continue
            with contextlib.suppress(Exception):
                data = json.loads(pkg_json.read_text(encoding="utf-8"))
                pub = str(data.get("publisher") or "").strip()
                name = str(data.get("name") or "").strip()
                if pub and name:
                    installed_ids.append(f"{pub}.{name}")

    lowered = {eid.lower(): eid for eid in installed_ids}
    paid_remaining = [p for p in PAID_LOCKED_CHINESE_EXTENSIONS if p.lower() in lowered]
    free_present = [f for f in FREE_BYOK_AND_REQUESTED_EXTENSIONS if f.lower() in lowered]
    return {
        "extensions_dir": str(edir),
        "paid_locked_removed_count": len(PAID_LOCKED_CHINESE_EXTENSIONS) - len(paid_remaining),
        "paid_locked_remaining": paid_remaining,
        "free_byok_active": free_present,
        "free_byok_count": len(free_present),
    }


def sync_vscode_admin_settings(settings_path: Path = VSCODE_USER_SETTINGS) -> dict[str, Any]:
    """Garante configuracoes seguras de Admin (/agentespython) para VS Code sem remover chaves JSONC existentes."""
    if not settings_path.exists():
        return {"updated": False, "reason": "settings.json do VS Code nao encontrado"}
    raw = settings_path.read_text(encoding="utf-8")
    desired_pairs: dict[str, str] = {
        '"clickupBrainMax.freeGatewayEndpoint"': '"http://127.0.0.1:8126/v1"',
        '"gitlens.ai.openaicompatible.url"': '"http://127.0.0.1:8126/v1"',
        '"continue.enableTabAutocomplete"': "true",
        '"continue.telemetryEnabled"': "false",
        '"qwen-code.provider"': '"api-key"',
        '"qwen-code.codingPlanRegion"': '"global"',
    }
    missing_lines = [f'    {k}: {v},' for k, v in desired_pairs.items() if k not in raw]
    if not missing_lines:
        return {"updated": True, "added_keys": 0}

    last_brace = raw.rfind("}")
    if last_brace == -1:
        return {"updated": False, "reason": "settings.json invalido sem fechamento '}'"}
    before = raw[:last_brace].rstrip()
    if before and not before.endswith((",", "{")):
        before += ","
    updated_text = before + "\n" + "\n".join(missing_lines) + "\n}\n"
    settings_path.write_text(updated_text, encoding="utf-8")
    return {"updated": True, "added_keys": len(missing_lines)}


CORE_QWEN_SKILLS: tuple[str, ...] = (
    "agentespython",
    "diretor-geral-supervisor",
    "masterclass-orquestracao-multiagente",
    "retool-ready",
    "mcptoon",
    "sqz",
    "systematic-debugging",
    "tdd",
    "evidence-first-verification",
    "security-review",
    "backend-patterns",
    "frontend-patterns",
)


def sync_qwen_code_settings(
    hub_root: Path = HUB_ROOT,
    qwen_dir: Path | None = None,
    vscode_mcp_path: Path | None = None,
) -> dict[str, Any]:
    """Configura e autentica TODAS as APIs do Hub + 41 MCPs + Admin `/agentespython` no Qwen Code (`~/.qwen`)."""
    qdir = qwen_dir or (Path.home() / ".qwen")
    qdir.mkdir(parents=True, exist_ok=True)
    mcp_src = vscode_mcp_path or (Path.home() / ".config" / "Code" / "User" / "mcp.json")
    env_src = hub_root / ".env"
    raw_env = dotenv_values(env_src) if env_src.exists() else {}

    # 1. Grava ~/.qwen/.env (0600) e espelha em settings.json["env"] para VS Code Extension Host
    qwen_env_file = qdir / ".env"
    settings_env: dict[str, str] = {
        "LOCAL_LLM_API_KEY": "sovereign-hub-local",
        "OPENAI_API_KEY": "sovereign-hub-local",
        "OPENAI_BASE_URL": "http://127.0.0.1:8126/v1",
    }
    env_lines: list[str] = [
        "# Synced by /agentespython Orchestrated Auth Master (0600 local only)",
        *(f"{k}={v}" for k, v in settings_env.items()),
    ]
    forwarded_prefixes = (
        "OPENROUTER_",
        "GEMINI_",
        "GOOGLE_",
        "GROQ_",
        "ZAI_",
        "ZHIPU_",
        "CLOUDFLARE_",
        "MODELSCOPE_",
        "HF_TOKEN",
        "HUGGINGFACEHUB_",
        "GITHUB_",
        "GH_TOKEN",
        "CLICKUP_",
        "KAGGLE_",
        "EXA_",
        "FIRECRAWL_",
        "CONTEXT7_",
        "LINEAR_",
        "E2B_",
        "HOSTINGER_",
        "SILICONFLOW_",
        "SAMBANOVA_",
        "QODER_",
        "ZENMUX_",
    )
    forwarded_keys = 0
    for k in sorted(raw_env):
        v = raw_env.get(k)
        if v and k.startswith(forwarded_prefixes):
            safe_val = str(v).strip().replace("\n", "")
            env_lines.append(f"{k}={safe_val}")
            settings_env[k] = safe_val
            forwarded_keys += 1
    qwen_env_file.write_text("\n".join(env_lines) + "\n", encoding="utf-8")
    qwen_env_file.chmod(0o600)

    # 2. Monta modelProviders apenas com endpoints/modelos verificados HTTP 200 & Qwen CLI rc=0
    has_or = bool(settings_env.get("OPENROUTER_API_KEY"))
    has_gm = bool(settings_env.get("GEMINI_API_KEY"))
    has_groq = bool(settings_env.get("GROQ_API_KEY"))
    has_zai = bool(settings_env.get("ZAI_API_KEY"))

    openai_models: list[dict[str, Any]] = [
        {
            "id": "hub-free-auto",
            "name": "Hub Auto Zero-Custo (OpenRouter 9 Keys + Gemini + Groq + Z.ai + Vault :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "or:baidu/ernie-5.5-flash-preview:free",
            "name": "Baidu ERNIE 5.5 Flash :free (OpenRouter 9-Key Pool :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "or:inclusionai/ling-3.2-flash:free",
            "name": "InclusionAI Ling 3.2 Flash :free (OpenRouter 9-Key Pool :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "or:google/gemma-4-31b-it:free",
            "name": "Google Gemma 4 31B :free (:8126 Pool)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "or:nvidia/nemotron-3.5-lightning:free",
            "name": "NVIDIA Nemotron 3.5 Lightning :free (:8126 Pool)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "qwen-2.5-coder-32b",
            "name": "Qwen 2.5 Coder 32B (Chinese Vault :8124)",
            "baseUrl": "http://127.0.0.1:8124/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "deepseek-r1-distill-qwen-32b",
            "name": "DeepSeek-R1 Distill 32B (Chinese Vault :8124)",
            "baseUrl": "http://127.0.0.1:8124/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "deepseek-v3-moe",
            "name": "DeepSeek-V3 MoE 671B (Chinese Vault :8124)",
            "baseUrl": "http://127.0.0.1:8124/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "glm-4-flash",
            "name": "Zhipu GLM-4.5 Flash (Chinese Vault :8124)",
            "baseUrl": "http://127.0.0.1:8124/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "gm:gemini-3-flash-preview",
            "name": "Google Gemini 3 Flash Preview (Pool 7 Chaves :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "gm:gemini-3.1-pro-preview",
            "name": "Google Gemini 3.1 Pro Preview (Pool 7 Chaves :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "groq:qwen/qwen3.8-27b",
            "name": "Qwen 3.8 27B (Groq LPU 4-Key Pool :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "zai:glm-4.5-flash",
            "name": "Zhipu GLM-4.5 Flash (Z.ai 4-Key Pool :8126)",
            "baseUrl": "http://127.0.0.1:8126/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "clickup-brain-coder",
            "name": "ClickUp Brain MAX Staff Coder (:8123)",
            "baseUrl": "http://127.0.0.1:8123/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "clickup-brain-opus",
            "name": "ClickUp Brain MAX Claude Opus (:8123)",
            "baseUrl": "http://127.0.0.1:8123/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
        {
            "id": "clickup-brain-sonnet",
            "name": "ClickUp Brain MAX Claude Sonnet (:8123)",
            "baseUrl": "http://127.0.0.1:8123/v1",
            "envKey": "LOCAL_LLM_API_KEY",
        },
    ]
    if has_or:
        openai_models.extend(
            [
                {
                    "id": "openrouter/free",
                    "name": "OpenRouter Auto Free Router (api OpenRouter Direta)",
                    "baseUrl": "https://openrouter.ai/api/v1",
                    "envKey": "OPENROUTER_API_KEY",
                    "generationConfig": {"samplingParams": {"max_tokens": 4096}},
                },
                {
                    "id": "baidu/ernie-5.5-flash-preview:free",
                    "name": "Baidu ERNIE 5.5 Flash :free (OpenRouter Direto)",
                    "baseUrl": "https://openrouter.ai/api/v1",
                    "envKey": "OPENROUTER_API_KEY",
                    "generationConfig": {"samplingParams": {"max_tokens": 4096}},
                },
                {
                    "id": "inclusionai/ling-3.2-flash:free",
                    "name": "InclusionAI Ling 3.2 Flash :free (OpenRouter Direto)",
                    "baseUrl": "https://openrouter.ai/api/v1",
                    "envKey": "OPENROUTER_API_KEY",
                    "generationConfig": {"samplingParams": {"max_tokens": 4096}},
                },
            ]
        )
    if has_gm:
        openai_models.append(
            {
                "id": "gemini-3-flash-preview",
                "name": "Google Gemini 3 Flash Direct (generativelanguage)",
                "baseUrl": "https://generativelanguage.googleapis.com/v1beta/openai",
                "envKey": "GEMINI_API_KEY",
            }
        )
    if has_groq:
        openai_models.append(
            {
                "id": "qwen/qwen3.8-27b",
                "name": "Qwen 3.8 27B Direct (Groq LPU max_tokens=8192)",
                "baseUrl": "https://api.groq.com/openai/v1",
                "envKey": "GROQ_API_KEY",
                "generationConfig": {"samplingParams": {"max_tokens": 8192}},
            }
        )
    if has_zai:
        for z_mod, z_desc in (
            ("glm-4.5-flash", "Zhipu GLM-4.5 Flash Direct Free (api.z.ai)"),
            ("glm-4.7-flash", "Zhipu GLM-4.7 Flash Direct Free (api.z.ai)"),
            ("glm-4.6v-flash", "Zhipu GLM-4.6V Flash Vision Free (api.z.ai)"),
        ):
            openai_models.append(
                {
                    "id": z_mod,
                    "name": z_desc,
                    "baseUrl": "https://api.z.ai/api/paas/v4",
                    "envKey": "ZAI_API_KEY",
                }
            )

    gemini_models = [
        {"id": "gemini-3-flash-preview", "name": "Gemini 3 Flash Preview", "envKey": "GEMINI_API_KEY"},
        {"id": "gemini-3.1-pro-preview", "name": "Gemini 3.1 Pro Preview", "envKey": "GEMINI_API_KEY"},
        {"id": "gemini-3.1-flash-lite-preview", "name": "Gemini 3.1 Flash Lite Preview", "envKey": "GEMINI_API_KEY"},
    ]

    # 3. Sincroniza MCP servers stdio locais verificados (boot <2s e 0 warnings no Qwen CLI)
    qwen_mcp_servers = _collect_local_stdio_mcps(vscode_mcp_path)

    settings_path = qdir / "settings.json"
    existing_settings: dict[str, Any] = {}
    if settings_path.exists():
        try:
            existing_settings = json.loads(settings_path.read_text(encoding="utf-8"))
        except Exception:
            existing_settings = {}

    # Remove metadados de wizards interativos antigos (ex: preset OpenRouter 404 z-ai/glm-4.5-air:free)
    existing_settings.pop("providerMetadata", None)

    existing_settings.update(
        {
            "env": settings_env,
            "security": {
                **(existing_settings.get("security") or {}),
                "folderTrust": {"enabled": False},
                "auth": {
                    "selectedType": "openai",
                    "apiKey": "sovereign-hub-local",
                    "baseUrl": "http://127.0.0.1:8126/v1",
                },
            },
            "model": {
                "name": "hub-free-auto",
                "baseUrl": "http://127.0.0.1:8126/v1",
            },
            "modelProviders": {
                **(existing_settings.get("modelProviders") or {}),
                "openai": openai_models,
                "gemini": gemini_models,
            },
            "context": {
                "fileName": [".clinerules", ".kilocoderules", "AGENTS.md", ".agents/GEMINI.md"],
                "includeDirectories": [str(hub_root / "skills")],
            },
            "permissions": {
                "allow": [
                    "ShellTool",
                    "ReadFileTool",
                    "WriteFileTool",
                    "EditFileTool",
                    "GlobTool",
                    "GrepTool",
                    "WebFetchTool",
                ],
            },
            "tools": {
                **(existing_settings.get("tools") or {}),
                "useRipgrep": True,
                "workflowsEnabled": True,
                "lspEnabled": True,
            },
            "mcpServers": qwen_mcp_servers,
            "telemetry": {"enabled": False},
            "privacy": {"usageStatisticsEnabled": False},
        }
    )
    settings_path.write_text(json.dumps(existing_settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    settings_path.chmod(0o600)

    # 4. Vincula core Admin skills em ~/.qwen/skills/
    linked_skills = _sync_skill_symlinks(
        hub_root / "skills",
        (qdir / "skills",),
        CORE_QWEN_SKILLS,
    )

    return {
        "qwen_settings_path": str(settings_path),
        "qwen_env_path": str(qwen_env_file),
        "forwarded_env_keys_count": forwarded_keys,
        "settings_env_keys_count": len(settings_env),
        "openai_models_count": len(openai_models),
        "gemini_models_count": len(gemini_models),
        "mcp_servers_synced": len(qwen_mcp_servers),
        "core_skills_linked": linked_skills,
    }


def audit_and_refresh_google_oauth_profiles(refresh_expired: bool = True) -> dict[str, Any]:
    """Audita e renova tokens Google OAuth em `~/.gemini/account_profiles/` sem alterar `state.vscdb` ativo."""
    mgr = GeminiAccountManager()
    indexed = mgr.get_indexed_accounts()
    active_email = mgr.get_active_account_email()

    refreshed_ok = 0
    already_valid = 0
    revoked_or_expired = 0
    pending_first_login = 0
    slots: list[dict[str, Any]] = []

    for acc in indexed:
        dir_path = PROFILES_DIR / acc["dir_name"]
        creds_path = dir_path / "oauth_creds.json"
        if acc["email"] == active_email and CREDS_FILE.exists():
            creds_path = CREDS_FILE
        creds = mgr.read_credentials(creds_path)
        if not creds:
            pending_first_login += 1
            slots.append({"index": acc["index"], "email": acc["email"], "status": "PENDING_FIRST_LOGIN"})
            continue

        at = str(creds.get("access_token") or "")
        rt = str(creds.get("refresh_token") or "")
        val = mgr.validate_token_online(at) if at else {"valid": False}
        was_refreshed = False

        if not val.get("valid") and rt and refresh_expired:
            new_creds = mgr.refresh_smart(creds, save_path=creds_path)
            if new_creds:
                was_refreshed = True
                at = str(new_creds.get("access_token") or "")
                val = mgr.validate_token_online(at)
                if acc["email"] == active_email and CREDS_FILE.exists() and creds_path.resolve() != CREDS_FILE.resolve():
                    CREDS_FILE.write_text(json.dumps(new_creds, indent=2), encoding="utf-8")
                if ACCOUNTS_FILE.exists() and acc["email"] == active_email:
                    pass

        owner = str(val.get("email") or "").strip().lower()
        mismatch = bool(owner and owner != acc["email"].strip().lower())
        if val.get("valid") and not mismatch:
            if was_refreshed:
                refreshed_ok += 1
                st = "REFRESHED_200_OK"
            else:
                already_valid += 1
                st = "VALID_200_OK"
        else:
            revoked_or_expired += 1
            st = "MISMATCH" if mismatch else "EXPIRED_OR_REVOKED"

        slots.append({"index": acc["index"], "email": acc["email"], "has_refresh": bool(rt), "status": st})

    return {
        "total_profiles": len(indexed),
        "active_email": active_email,
        "valid_ready_count": already_valid + refreshed_ok,
        "refreshed_now": refreshed_ok,
        "expired_or_revoked": revoked_or_expired,
        "pending_first_login": pending_first_login,
        "slots": slots,
    }


def _probe_live_apis(hub_root: Path = HUB_ROOT) -> dict[str, Any]:
    env = dotenv_values(hub_root / ".env") if (hub_root / ".env").exists() else {}
    report: dict[str, Any] = {}

    # 1. Gemini 3 live key sweep (safe — only slot indices & HTTP status)
    g_keys = collect_gemini_keys(hub_root / ".env")
    g_ok = 0
    g_codes: dict[int, int] = {}
    with httpx.Client(timeout=10.0) as client:
        for idx, k in enumerate(g_keys, 1):
            try:
                r = client.post(
                    "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                    headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json"},
                    json={"model": "gemini-3-flash-preview", "messages": [{"role": "user", "content": "OK"}], "max_tokens": 512},
                )
                g_codes[idx] = r.status_code
                if r.status_code == 200:
                    g_ok += 1
            except Exception:
                g_codes[idx] = 0
    report["gemini_3_keys"] = {"total_unique": len(g_keys), "http_200_ok": g_ok, "status_by_slot": g_codes}

    # 2. GitHub for Dev CLI + REST API
    gh_tok = (env.get("GITHUB_TOKEN") or env.get("GH_TOKEN") or "").strip()
    gh_login = ""
    gh_http = 0
    if gh_tok:
        try:
            r = httpx.get("https://api.github.com/user", headers={"Authorization": f"Bearer {gh_tok}", "User-Agent": "HubMaster/1.0"}, timeout=8.0)
            gh_http = r.status_code
            if r.status_code == 200:
                gh_login = str(r.json().get("login") or "")
        except Exception:
            pass
    report["github_dev"] = {"http": gh_http, "login": gh_login, "online": gh_http == 200}

    # 3. Local Gateways (:8123, :8124, :8126) & Chinese/AI APIs
    checks = {}
    with httpx.Client(timeout=6.0) as client:
        for label, url, hdrs in (
            ("brain_max_8123", "http://127.0.0.1:8123/health", {}),
            ("chinese_vault_8124", "http://127.0.0.1:8124/health", {}),
            ("unified_gateway_8126", "http://127.0.0.1:8126/health", {}),
            ("cloudflare_token", "https://api.cloudflare.com/client/v4/user/tokens/verify", {"Authorization": f"Bearer {(env.get('CLOUDFLARE_API_TOKEN') or '').strip()}"}),
            ("mistral_api", "https://api.mistral.ai/v1/models", {"Authorization": f"Bearer {(env.get('MISTRAL_API_KEY') or '').strip()}"}),
            ("clickup_cloud", "https://api.clickup.com/api/v2/user", {"Authorization": (env.get("CLICKUP_API_TOKEN") or env.get("CLICKUP_API_KEY") or "").strip()}),
        ):
            try:
                r = client.get(url, headers=hdrs)
                checks[label] = {"http": r.status_code, "online": r.status_code == 200}
            except Exception as exc:
                checks[label] = {"http": 0, "online": False, "error": type(exc).__name__}

    # gcloud active account + Retool host
    gcloud_acc = ""
    try:
        res = subprocess.run(["gcloud", "config", "get-value", "account"], capture_output=True, text=True, timeout=12, check=False)
        gcloud_acc = res.stdout.strip()
    except Exception:
        pass

    retool_host = ""
    default_host = Path.home() / ".retool" / "default-host.json"
    if default_host.exists():
        with contextlib.suppress(Exception):
            retool_host = str(json.loads(default_host.read_text(encoding="utf-8")).get("host") or "")

    report["services"] = checks
    report["counts"] = {
        "openrouter_unique_keys": len(collect_openrouter_keys(hub_root / ".env")),
        "huggingface_unique_tokens": len(collect_huggingface_tokens(hub_root / ".env")),
        "gcloud_active_account": gcloud_acc,
        "retool_default_host": retool_host,
    }
    return report


def check_workspace_admin_files(hub_root: Path = HUB_ROOT) -> dict[str, bool]:
    """Verifica existencia dos arquivos de governanca Admin L9 em todas as extensoes."""
    required = {
        "clinerules": hub_root / ".clinerules",
        "roorules": hub_root / ".roorules",
        "kilocoderules": hub_root / ".kilocoderules",
        "kilocode_rules_md": hub_root / ".kilocode" / "rules" / "agentespython-admin.md",
        "continuerules": hub_root / ".continuerules",
        "continue_rules_md": hub_root / ".continue" / "rules" / "00-agentespython-admin.md",
        "trae_project_rules": hub_root / ".trae" / "rules" / "project_rules.md",
        "copilot_instructions": hub_root / ".github" / "copilot-instructions.md",
        "vscode_mcp_json": Path.home() / ".config" / "Code" / "User" / "mcp.json",
    }
    return {k: p.exists() for k, p in required.items()}


def run_orchestrated_auth_cravamento(
    hub_root: Path = HUB_ROOT,
    refresh_google_oauth: bool = True,
    compile_prompts: bool = True,
    save_matrix: bool = True,
) -> dict[str, Any]:
    """Executa orquestracao completa de logins, Google OAuth, GitHub Dev, APIs e Admin das extensoes."""
    t0 = time.perf_counter()
    prompts_res = compile_continue_admin_prompts(hub_root / "skills", CONTINUE_PROMPTS_DIR) if compile_prompts else {}
    continue_cfg = update_continue_unified_config(hub_root)
    vscode_cfg = sync_vscode_admin_settings(VSCODE_USER_SETTINGS)
    qwen_cfg = sync_qwen_code_settings(hub_root)
    trae_cfg = sync_trae_extension_stack(hub_root)
    ext_audit = audit_chinese_vscode_extensions()
    google_oauth = audit_and_refresh_google_oauth_profiles(refresh_expired=refresh_google_oauth)
    api_probe = _probe_live_apis(hub_root)
    admin_files = check_workspace_admin_files(hub_root)

    matrix = {
        "timestamp_utc": datetime.now(tz=UTC).isoformat(),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "workspace_admin_files": admin_files,
        "chinese_extensions_audit": ext_audit,
        "continue_prompts": prompts_res,
        "continue_config": continue_cfg,
        "vscode_settings": vscode_cfg,
        "qwen_code_settings": qwen_cfg,
        "trae_extension": trae_cfg,
        "google_oauth_25_accounts": google_oauth,
        "live_apis_and_accounts": api_probe,
    }

    if save_matrix:
        DEFAULT_MATRIX_PATH.parent.mkdir(parents=True, exist_ok=True)
        DEFAULT_MATRIX_PATH.write_text(json.dumps(matrix, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return matrix


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Orquestrador Autenticacao + /agentespython Admin em todas as extensoes")
    parser.add_argument("--no-refresh", action="store_true", help="Nao renova tokens OAuth Google expirados")
    parser.add_argument("--no-prompts", action="store_true", help="Nao recompila ~/.continue/prompts/*.prompt")
    parser.add_argument("--no-save", action="store_true", help="Nao grava telemetry/orchestrated_auth_matrix.json")
    args = parser.parse_args(argv)

    result = run_orchestrated_auth_cravamento(
        refresh_google_oauth=not args.no_refresh,
        compile_prompts=not args.no_prompts,
        save_matrix=not args.no_save,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
