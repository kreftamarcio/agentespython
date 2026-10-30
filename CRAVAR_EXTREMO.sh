#!/usr/bin/env bash
# ==============================================================================
# BASH HARD DEV — RUNNER DE CRAVAÇÃO EXTREMA E AUDITORIA SOBERANA
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
cd "$HUB_DIR"

# Ativar venv se existir
if [ -f "$HUB_DIR/.venv/bin/activate" ]; then
    source "$HUB_DIR/.venv/bin/activate"
fi

python3 "$HUB_DIR/scripts/cravacao_extrema_soberana.py"
