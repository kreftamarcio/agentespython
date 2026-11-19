#!/usr/bin/env bash
# ==============================================================================
# 🚀 EXECUTAR INGESTÃO MASSIVA CIENTÍFICA (PADRÃO NASA 80 GB BRUTOS)
# Hub Científico Soberano de Florianópolis — "Cientista de Garagem de IA"
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="$HUB_DIR/.venv/bin/python"
SCRIPT="$HUB_DIR/src/massive_scientific_ingestion_pipeline.py"

cd "$HUB_DIR"
export PYTHONPATH="$HUB_DIR:$HUB_DIR/src:${PYTHONPATH:-}"

echo "================================================================================"
echo "🪐 INICIANDO PIPELINE DE INGESTÃO MASSIVA CIENTÍFICA (PADRÃO NASA PDS4)"
echo "   Florianópolis AI Scientist Hub — 100% Legal, Conforme e Otimizado"
echo "================================================================================"

# Executa com prioridade equilibrada (nice 10) e prioridade de E/S (ionice -c2 -n4)
nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" "$SCRIPT" "$@"

