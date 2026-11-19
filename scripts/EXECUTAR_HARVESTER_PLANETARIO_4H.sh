#!/usr/bin/env bash
# ==============================================================================
# 🪐 EXECUTAR HARVESTER PLANETÁRIO DE SKILLS DE PYTHON COM IA (MODO 4 HORAS)
# Coleta, Validação AST & Síntese Contínua dos 7 Clusters Tecnológicos de Elite
# Florianópolis AI Scientist Hub — O Maior Hub de Skills de Python do Mundo
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="$HUB_DIR/.venv/bin/python"
SCRIPT="$HUB_DIR/src/planetary_skills_harvester_engine.py"
LOG_FILE="$HUB_DIR/telemetry/planetary_harvester_4h.log"

cd "$HUB_DIR"
export PYTHONPATH="$HUB_DIR:$HUB_DIR/src:${PYTHONPATH:-}"

echo "================================================================================"
echo "🪐 INICIANDO HARVESTER PLANETÁRIO DE SKILLS (MODO CIENTISTA INESGOTÁVEL)"
echo "   Florianópolis AI Scientist Hub — 7 Clusters Tecnológicos Globais"
echo "================================================================================"

MODE="${1:---single}"

case "$MODE" in
    --marathon|marathon)
        echo "🚀 [Modo Maratona] Executando 10 ciclos sucessivos de revalidação e auditoria..."
        nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" -c "
from planetary_skills_harvester_engine import PlanetarySkillsHarvesterEngine
engine = PlanetarySkillsHarvesterEngine()
receipts = engine.run_continuous_harvest_marathon(max_cycles=10, delay_between_cycles_sec=1.5)
print(f'Concluídos {len(receipts)} ciclos de harvesting!')
" | tee -a "$LOG_FILE"
        ;;
    --continuous|continuous|--4h)
        echo "🔄 [Modo Contínuo 4 Horas] Executando loop autônomo com verificação periódica..."
        echo "Pressione Ctrl+C para interromper a qualquer momento."
        CYCLES=1
        while [ $CYCLES -le 240 ]; do
            echo "[$(date -u +%FT%TZ)] Iniciando ciclo #$CYCLES de coleta e auditoria..."
            nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" "$SCRIPT" | tee -a "$LOG_FILE"
            # Espelha alterações no HD_TURBO
            "$HUB_DIR/scripts/CRAVAR_HUB_NO_HD_E_SSD.sh" > /dev/null 2>&1 || true
            CYCLES=$((CYCLES + 1))
            sleep 60
        done
        ;;
    --single|single|*)
        echo "⚡ [Modo Síntese] Executando 1 ciclo completo dos 7 Clusters Tecnológicos..."
        nice -n 10 ionice -c 2 -n 4 "$PYTHON_BIN" "$SCRIPT" | tee -a "$LOG_FILE"
        ;;
esac

# Espelhamento final no HD de 500 GB
echo ""
echo "💾 Garantindo espelhamento Dual-Drive no HD de 500 GB..."
"$HUB_DIR/scripts/CRAVAR_HUB_NO_HD_E_SSD.sh" > /dev/null 2>&1 || true

echo "================================================================================"
echo "👑 Harvester Planetário Finalizado e Homologado pelo Coronel Cientista L9!"
echo "================================================================================"

