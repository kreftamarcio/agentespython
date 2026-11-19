#!/usr/bin/env bash
# ==============================================================================
# 💾 CRAVAR HUB NO HD E NO SSD — ARQUITETURA DUAL-DRIVE SOBERANA L9
# Sincroniza e Espelha o Hub do SSD (HP_SSD) para o HD (HD_TURBO) com SHA-256
# Florianópolis AI Scientist Hub — O Suprassumo de Python com IA
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="$HUB_DIR/.venv/bin/python"
SCRIPT="$HUB_DIR/src/dual_drive_hub_synchronizer.py"

cd "$HUB_DIR"
export PYTHONPATH="$HUB_DIR:$HUB_DIR/src:${PYTHONPATH:-}"

echo "================================================================================"
echo "💾 CRAVAÇÃO DUAL-DRIVE SOBERANA: SSD (500 GB) + HD (500 GB)"
echo "   Florianópolis AI Scientist Hub — Espelhamento e Preservação L9"
echo "================================================================================"

nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" "$SCRIPT" "$@"

echo "================================================================================"
echo "👑 Cravação Dual-Drive Concluída: Hub Registrado no SSD e no HD!"
echo "================================================================================"

