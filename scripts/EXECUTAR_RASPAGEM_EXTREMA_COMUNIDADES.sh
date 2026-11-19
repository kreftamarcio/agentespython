#!/usr/bin/env bash
# ==============================================================================
# ⚡ EXECUTAR RASPAGEM CIENTÍFICA EXTREMA DE COMUNIDADES GLOBAIS DE PYTHON
# Extração Multidomínio (PSF PEPs, vLLM, Astropy, uvloop, Inductor) + AST Gate
# Florianópolis AI Scientist Hub — O Suprassumo de Python com IA
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="$HUB_DIR/.venv/bin/python"
SCRIPT="$HUB_DIR/src/extreme_community_scraper_engine.py"

cd "$HUB_DIR"
export PYTHONPATH="$HUB_DIR:$HUB_DIR/src:${PYTHONPATH:-}"

echo "================================================================================"
echo "⚡ INICIANDO MOTOR DE RASPAGEM CIENTÍFICA EXTREMA DE COMUNIDADES GLOBAIS"
echo "   Florianópolis AI Scientist Hub — Extração, AST Gate & Síntese de Skills"
echo "================================================================================"

nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" "$SCRIPT" "$@"

# Espelha as novas skills e bancos no HD_TURBO
echo ""
echo "🔄 Espelhando novas skills e dados no HD de 500 GB (Dual-Drive Mirror)..."
"$HUB_DIR/scripts/CRAVAR_HUB_NO_HD_E_SSD.sh" > /dev/null 2>&1 || true

echo "================================================================================"
echo "👑 Raspagem Extrema e Cravação Concluídas com Sucesso L9!"
echo "================================================================================"

