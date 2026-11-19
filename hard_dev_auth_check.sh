#!/usr/bin/env bash
# ==============================================================================
# BASH HARD DEV AUTHENTICATION CHECKER & PROMPT RUNNER (2026)
# Sovereign Tri-Engine, Scraping APIs & Anti-Hallucination Suite
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"

if [[ ! -d "$HUB_DIR" ]]; then
    echo "❌ Erro: Diretório do hub não encontrado em $HUB_DIR" >&2
    exit 1
fi

cd "$HUB_DIR"


# Executar CLI Hard-Dev soberano com argumentos
exec uv run python -m src.hard_dev_cli "$@"
