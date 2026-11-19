#!/usr/bin/env bash
# =============================================================================
# LAUNCH MASTER CLASS PHD: AUDITORIA VOLUMÉTRICA & CRAVADA TOTAL L9 DO HUB
# =============================================================================
set -euo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"

if [[ ! -x "$PYTHON_BIN" ]]; then
    PYTHON_BIN="python3"
fi

echo "============================================================================="
echo "🛡️ INICIANDO MASTER CLASS PHD: AUDITORIA VOLUMÉTRICA & CRAVADA TOTAL L9"
echo "👑 Autoridade: Coronel Revisor L9 & Diretor Geral Supervisor (/agentespython)"
echo "============================================================================="

"$PYTHON_BIN" "$HUB_ROOT/src/masterclass_phd_auditoria_volumetrica_cravada_engine.py"

echo "============================================================================="
echo "✅ MASTER CLASS CONCLUÍDA E CRAVADA COM SUCESSO ABSOLUTO!"
echo "============================================================================="

