#!/usr/bin/env bash
# ==============================================================================
# 🎖️ EXECUTAR MASTER CLASS SUPREMA DO CORONEL CIENTISTA REVISOR L9
# Arquitetura de Prompts Spec-Driven, Radix KV-Cache & Portão Anti-Alucinação
# Florianópolis AI Scientist Hub — O Suprassumo de Python com IA
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="$HUB_DIR/.venv/bin/python"
SCRIPT="$HUB_DIR/src/coronel_prompt_science_masterclass.py"

cd "$HUB_DIR"
export PYTHONPATH="$HUB_DIR:$HUB_DIR/src:${PYTHONPATH:-}"

echo "================================================================================"
echo "🎖️ INICIANDO MASTER CLASS DO SENHOR CORONEL CIENTISTA REVISOR L9"
echo "   Florianópolis AI Scientist Hub — O Suprassumo de Python com IA"
echo "================================================================================"

nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" "$SCRIPT" "$@"

echo "================================================================================"
echo "👑 Master Class Executada e Homologada com Veredito Soberano L9!"
echo "================================================================================"

