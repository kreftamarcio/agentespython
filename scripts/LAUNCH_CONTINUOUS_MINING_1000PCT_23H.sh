#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_CONTINUOUS_MINING_1000PCT_23H.sh
# ==============================================================================
# 🚀 DAEMON DE HIPER-MINERAÇÃO CIENTÍFICA +1000% (while True) ATÉ AS 23:00:00
# Governança: Diretor Geral Supervisor & Coronel Revisor L9
# Vazão: Micro-Batching de 10x Skills por Iteração | Custo: R$ 0,00 Reais
# ==============================================================================

set -euo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
SCRIPT_PATH="${HUB_ROOT}/src/masterclass_phd_continuous_mining_1000pct_23h_engine.py"
DATA_DIR="${HUB_ROOT}/data/copilot_23h_1000pct"
PID_FILE="${DATA_DIR}/continuous_mining_1000pct_23h.pid"
LOG_FILE="${DATA_DIR}/continuous_mining_1000pct_23h.log"

mkdir -p "$DATA_DIR" "${HUB_ROOT}/telemetry"

usage() {
    echo "Uso: $0 {start|stop|restart|status|logs|run}"
    echo "  start   : Inicia o daemon de hiper-mineração +1000% em background até as 23:00"
    echo "  stop    : Encerra graciosamente com SIGTERM"
    echo "  restart : Reinicia o daemon"
    echo "  status  : Verifica se o processo está ativo e o estado da base"
    echo "  logs    : Acompanha os logs em tempo real (tail -f)"
    echo "  run     : Executa em primeiro plano"
    exit 1
}

start() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "⚠️ Daemon de mineração +1000% já está em execução (PID: $(cat "$PID_FILE"))."
        exit 0
    fi

    echo "🚀 Iniciando Hiper-Mineração Científica +1000% até as 23:00:00 em Background..."
    nohup "$VENV_PYTHON" "$SCRIPT_PATH" --interval 10.0 --batch-size 10 >> "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ Daemon +1000% iniciado com sucesso! PID: $PID"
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
        echo "✅ Daemon +1000% encerrado com segurança."
    else
        echo "ℹ️ Nenhum daemon ativo encontrado."
        rm -f "$PID_FILE"
    fi
}

status() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "🟢 Daemon de Hiper-Mineração +1000% está ATIVO (PID: $(cat "$PID_FILE"))."
    else
        echo "🔴 Daemon de Hiper-Mineração +1000% está PARADO."
    fi

    echo "📊 Telemetria +1000%:"
    if [ -f "${HUB_ROOT}/telemetry/hub_continuous_mining_1000pct_23h.duckdb" ]; then
        echo "  • DuckDB 1000%: $(ls -lh "${HUB_ROOT}/telemetry/hub_continuous_mining_1000pct_23h.duckdb" | awk '{print $5}')"
    fi
    if [ -f "${DATA_DIR}/scientific_mining_snapshot_1000pct_zstd.parquet" ]; then
        echo "  • Parquet 1000%: $(ls -lh "${DATA_DIR}/scientific_mining_snapshot_1000pct_zstd.parquet" | awk '{print $5}')"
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
    echo "🔬 Executando Hiper-Mineração Científica +1000% em Primeiro Plano..."
    "$VENV_PYTHON" "$SCRIPT_PATH" --interval 5.0 --batch-size 10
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

