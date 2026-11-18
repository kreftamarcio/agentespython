#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_CONTINUOUS_MINING_23H.sh
# ==============================================================================
# 🚀 DAEMON DE MINERAÇÃO CIENTÍFICA CONTÍNUA (while True) ATÉ AS 23:00:00
# Governança: Diretor Geral Supervisor & Coronel Revisor L9
# Custo: R$ 0,00 Reais | DuckDB + Parquet Zstd L19
# ==============================================================================

set -euo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
SCRIPT_PATH="${HUB_ROOT}/src/masterclass_phd_continuous_mining_23h_engine.py"
DATA_DIR="${HUB_ROOT}/data/copilot_23h"
PID_FILE="${DATA_DIR}/continuous_mining_23h.pid"
LOG_FILE="${DATA_DIR}/continuous_mining_23h.log"

mkdir -p "$DATA_DIR" "${HUB_ROOT}/telemetry"

usage() {
    echo "Uso: $0 {start|stop|restart|status|logs|run}"
    echo "  start   : Inicia o daemon de mineração intermitente em background até as 23:00"
    echo "  stop    : Encerra graciosamente com SIGTERM"
    echo "  restart : Reinicia o daemon"
    echo "  status  : Verifica se o processo está ativo e o estado da base"
    echo "  logs    : Acompanha os logs em tempo real (tail -f)"
    echo "  run     : Executa em primeiro plano"
    exit 1
}

start() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "⚠️ Daemon de mineração 23h já está em execução (PID: $(cat "$PID_FILE"))."
        exit 0
    fi

    echo "🚀 Iniciando Mineração Científica Contínua até as 23:00:00 em Background..."
    nohup "$VENV_PYTHON" "$SCRIPT_PATH" --interval 15.0 >> "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ Daemon iniciado com sucesso! PID: $PID"
    echo "📜 Logs gravados em: $LOG_FILE"
}

stop() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        PID="$(cat "$PID_FILE")"
        echo "🛑 Enviando sinal de parada para o PID: $PID..."
        kill -15 "$PID"
        for _ in {1..10}; do
            if ! kill -0 "$PID" 2>/dev/null; then
                break
            fi
            sleep 0.5
        done
        rm -f "$PID_FILE"
        echo "✅ Daemon 23h encerrado com segurança."
    else
        echo "ℹ️ Nenhum daemon ativo encontrado."
        rm -f "$PID_FILE"
    fi
}

status() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "🟢 Daemon de Mineração 23h está ATIVO (PID: $(cat "$PID_FILE"))."
    else
        echo "🔴 Daemon de Mineração 23h está PARADO."
    fi

    echo "📊 Telemetria:"
    if [ -f "${HUB_ROOT}/telemetry/hub_continuous_mining_23h.duckdb" ]; then
        echo "  • DuckDB 23h : $(ls -lh "${HUB_ROOT}/telemetry/hub_continuous_mining_23h.duckdb" | awk '{print $5}')"
    fi
    if [ -f "${DATA_DIR}/scientific_mining_snapshot_23h_zstd.parquet" ]; then
        echo "  • Parquet 23h: $(ls -lh "${DATA_DIR}/scientific_mining_snapshot_23h_zstd.parquet" | awk '{print $5}')"
    fi
}

logs() {
    if [ -f "$LOG_FILE" ]; then
        tail -n 50 -f "$LOG_FILE"
    else
        echo "ℹ️ Arquivo de log ainda não criado."
    fi
}

run() {
    echo "🔬 Executando Mineração Científica 23h em Primeiro Plano..."
    "$VENV_PYTHON" "$SCRIPT_PATH" --interval 5.0
}

case "${1:-}" in
    start) start ;;
    stop) stop ;;
    restart) stop; sleep 1; start ;;
    status) status ;;
    logs) logs ;;
    run) run ;;
    *) usage ;;
esac

