#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_CONTINUOUS_SCIENTIFIC_MINING.sh
# ==============================================================================
# 🚀 DAEMON SOBERANO DE MINERAÇÃO CIENTÍFICA CONTÍNUA EM LOOP INFINITO (while True)
# Governança: Diretor Geral Supervisor & Coronel Revisor L9
# Custo: R$ 0,00 Reais | Persistência: DuckDB + Parquet Zstd L19
# ==============================================================================

set -euo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
SCRIPT_PATH="${HUB_ROOT}/src/masterclass_phd_extreme_scientific_extractor.py"
PID_FILE="${HUB_ROOT}/telemetry/continuous_mining.pid"
LOG_FILE="${HUB_ROOT}/telemetry/continuous_mining.log"

mkdir -p "${HUB_ROOT}/telemetry"

usage() {
    echo "Uso: $0 {start|stop|restart|status|logs|run}"
    echo "  start   : Inicia o daemon de mineração em background com while True"
    echo "  stop    : Encerra com sinal gracioso SIGTERM"
    echo "  restart : Reinicia o daemon"
    echo "  status  : Verifica se o processo está ativo e o tamanho da telemetria"
    echo "  logs    : Acompanha os logs em tempo real (tail -f)"
    echo "  run     : Executa em primeiro plano no terminal interativo"
    exit 1
}

start() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "⚠️ Daemon de mineração contínua já está em execução (PID: $(cat "$PID_FILE"))."
        exit 0
    fi

    echo "🚀 Iniciando Mineração Científica Contínua em Background (while True)..."
    nohup "$VENV_PYTHON" "$SCRIPT_PATH" --continuous --interval 2.0 >> "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ Daemon iniciado com sucesso! PID: $PID"
    echo "📜 Logs gravados em: $LOG_FILE"
}

stop() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        PID="$(cat "$PID_FILE")"
        echo "🛑 Enviando sinal gracioso de parada (SIGTERM) para o PID: $PID..."
        kill -15 "$PID"
        for _ in {1..10}; do
            if ! kill -0 "$PID" 2>/dev/null; then
                break
            fi
            sleep 0.5
        done
        rm -f "$PID_FILE"
        echo "✅ Daemon encerrado com segurança."
    else
        echo "ℹ️ Nenhum daemon de mineração ativo encontrado."
        rm -f "$PID_FILE"
    fi
}

status() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "🟢 Daemon de Mineração Contínua está ATIVO (PID: $(cat "$PID_FILE"))."
    else
        echo "🔴 Daemon de Mineração Contínua está PARADO."
    fi

    echo "📊 Telemetria do Hub:"
    if [ -f "${HUB_ROOT}/telemetry/extreme_scientific_hub.duckdb" ]; then
        echo "  • DuckDB: $(ls -lh "${HUB_ROOT}/telemetry/extreme_scientific_hub.duckdb" | awk '{print $5}')"
    fi
    if [ -f "${HUB_ROOT}/data/copilot_18h/extreme_scientific_python_ai_zstd.parquet" ]; then
        echo "  • Parquet: $(ls -lh "${HUB_ROOT}/data/copilot_18h/extreme_scientific_python_ai_zstd.parquet" | awk '{print $5}')"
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
    echo "🔬 Executando Mineração Científica em Primeiro Plano..."
    "$VENV_PYTHON" "$SCRIPT_PATH" --continuous --interval 1.0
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

