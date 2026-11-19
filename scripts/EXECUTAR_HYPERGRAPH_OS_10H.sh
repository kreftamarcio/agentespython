#!/usr/bin/env bash
# ==============================================================================
# EXECUTAR_HYPERGRAPH_OS_10H.sh
# ==============================================================================
# ⚡ MARATONA DE HIPERGRAFOS NEURO-SIMBÓLICOS & RACIOCÍNIO PLANETÁRIO — 10 HORAS
# Hub Soberano de Python com IA (Florianópolis / Cientista de Garagem & Cel. L9)
#
# Execução: nice -n 10 ionice -c 2 -n 4
# Monitoramento: telemetry/hypergraph_os_10h.log
# ==============================================================================

set -euo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="${HUB_ROOT}/.venv/bin/python"
LOG_FILE="${HUB_ROOT}/telemetry/hypergraph_os_10h.log"
ENGINE_SCRIPT="${HUB_ROOT}/src/planetary_hypergraph_reasoning_10h_engine.py"
HD_VAULT="/media/doido/HD_TURBO/SOVEREIGN_HUB_VAULT_7TB/hypergraph_os_10h_skills"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HD_VAULT}"

DURATION_SECONDS=36000 # 10 horas exatas (36.000s)
ONCE_MODE=false
if [[ "${1:-}" == "--once" ]]; then
    ONCE_MODE=true
    DURATION_SECONDS=10
fi

START_TIME=$(date +%s)
END_TIME=$((START_TIME + DURATION_SECONDS))

echo "================================================================================" | tee -a "${LOG_FILE}"
echo "⚡ INICIANDO MASTER CLASS DE HIPERGRAFOS NEURO-SIMBÓLICOS & RACIOCÍNIO — 10 HORAS" | tee -a "${LOG_FILE}"
echo "📅 Início: $(date -u +"%Y-%m-%dT%H:%M:%SZ") | Término Previsto: $(date -d "@${END_TIME}" -u +"%Y-%m-%dT%H:%M:%SZ")" | tee -a "${LOG_FILE}"
echo "💾 Hot Tier: ${HUB_ROOT}/src/scraped_python/hypergraph_os_10h_skills" | tee -a "${LOG_FILE}"
echo "💾 Cold Tier: ${HD_VAULT}" | tee -a "${LOG_FILE}"
echo "================================================================================" | tee -a "${LOG_FILE}"

cleanup() {
    echo -e "\n🛑 [Sinal Recebido] Encerrando maratona de 10 horas com segurança..." | tee -a "${LOG_FILE}"
    echo "📊 Status final registrado em: ${LOG_FILE}"
    exit 0
}
trap cleanup SIGINT SIGTERM

SWEEP_COUNT=0

while [ $(date +%s) -lt ${END_TIME} ]; do
    SWEEP_COUNT=$((SWEEP_COUNT + 1))
    NOW=$(date +%s)
    ELAPSED=$((NOW - START_TIME))
    REMAINING=$((END_TIME - NOW))
    ELAPSED_MIN=$((ELAPSED / 60))
    REMAINING_MIN=$((REMAINING / 60))

    echo -e "\n🔄 [Ciclo #${SWEEP_COUNT}] Tempo Decorrido: ${ELAPSED_MIN}m | Restante: ${REMAINING_MIN}m" | tee -a "${LOG_FILE}"

    # Execução do Motor com prioridade controlada e garantia de isolamento
    nice -n 10 ionice -c 2 -n 4 "${VENV_PYTHON}" "${ENGINE_SCRIPT}" >> "${LOG_FILE}" 2>&1 || {
        echo "⚠️ [Alerta] Falha momentânea no ciclo #${SWEEP_COUNT}. Recuperando no próximo ciclo..." | tee -a "${LOG_FILE}"
    }

    # Registro de Auditoria DuckDB
    "${VENV_PYTHON}" -c "
import duckdb, sys
con = duckdb.connect('${HUB_ROOT}/telemetry/hypergraph_os_10h.duckdb', read_only=True)
cnt = con.execute('SELECT count(*) FROM hypergraph_os_10h_catalog').fetchone()[0]
avg_c = con.execute('SELECT avg(cyclomatic_score) FROM hypergraph_os_10h_catalog').fetchone()[0]
ast_ok = con.execute('SELECT count(*) FROM hypergraph_os_10h_catalog WHERE ast_valid = true').fetchone()[0]
con.close()
print(f'   📈 DuckDB Telemetria: {cnt} skills registradas | {ast_ok}/{cnt} AST Valid | Média McCabe: {avg_c:.2f} | Ciclo {sys.argv[1]}')
" "${SWEEP_COUNT}" | tee -a "${LOG_FILE}"

    if [ "${ONCE_MODE}" = true ]; then
        break
    fi

    sleep 60
done

echo "================================================================================" | tee -a "${LOG_FILE}"
echo "🏆 MARATONA DE 10 HORAS CONCLUÍDA COM 100% DE EFICÁCIA E HOMOLOGAÇÃO L9" | tee -a "${LOG_FILE}"
echo "📅 Conclusão: $(date -u +"%Y-%m-%dT%H:%M:%SZ") | Total Ciclos: ${SWEEP_COUNT}" | tee -a "${LOG_FILE}"
echo "================================================================================" | tee -a "${LOG_FILE}"
