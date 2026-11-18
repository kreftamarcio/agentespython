#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_CONTINUOUS_MINING_CPP_23H.sh
# ==============================================================================
# 🚀 DAEMON DE MINERAÇÃO C/C++ COM IA EM LOOP INFINITO (while True) ATÉ AS 23:00:00
# Governança: Diretor Geral Supervisor & Coronel Revisor L9
# Especialização: llama.cpp, TensorRT-LLM, nanobind, SIMDJSON, ISO C++, LLVM
# ==============================================================================

set -euo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
SCRIPT_PATH="${HUB_ROOT}/src/masterclass_phd_cpp_c_ai_extreme_mining_engine.py"
DATA_DIR="${HUB_ROOT}/data/copilot_23h_cpp"
PID_FILE="${DATA_DIR}/continuous_mining_cpp_23h.pid"
LOG_FILE="${DATA_DIR}/continuous_mining_cpp_23h.log"

mkdir -p "$DATA_DIR" "${HUB_ROOT}/telemetry"

usage() {
    echo "Uso: $0 {start|stop|restart|status|logs|run}"
    echo "  start   : Inicia o daemon de mineração C/C++ com IA até as 23:00"
    echo "  stop    : Encerra graciosamente com SIGTERM"
    echo "  restart : Reinicia o daemon"
    echo "  status  : Verifica se o processo está ativo e o estado da base"
    echo "  logs    : Acompanha os logs em tempo real (tail -f)"
    echo "  run     : Executa em primeiro plano"
    exit 1
}

start() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "⚠️ Daemon de mineração C/C++ já está em execução (PID: $(cat "$PID_FILE"))."
        exit 0
    fi

    echo "🚀 Iniciando Mineração C/C++ com IA até as 23:00:00 em Background..."
    nohup "$VENV_PYTHON" "$SCRIPT_PATH" --interval 10.0 >> "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ Daemon C/C++ iniciado com sucesso! PID: $PID"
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
        echo "✅ Daemon C/C++ encerrado com segurança."
    else
        echo "ℹ️ Nenhum daemon ativo encontrado."
        rm -f "$PID_FILE"
    fi
}

status() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "🟢 Daemon de Mineração C/C++ com IA está ATIVO (PID: $(cat "$PID_FILE"))."
    else
        echo "🔴 Daemon de Mineração C/C++ com IA está PARADO."
    fi

    echo "📊 Telemetria C/C++:"
    if [ -f "${HUB_ROOT}/telemetry/hub_cpp_c_ai_mining.duckdb" ]; then
        echo "  • DuckDB C/C++ : $(ls -lh "${HUB_ROOT}/telemetry/hub_cpp_c_ai_mining.duckdb" | awk '{print $5}')"
    fi
    if [ -f "${DATA_DIR}/cpp_c_ai_mining_snapshot_zstd.parquet" ]; then
        echo "  • Parquet C/C++: $(ls -lh "${DATA_DIR}/cpp_c_ai_mining_snapshot_zstd.parquet" | awk '{print $5}')"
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
    echo "🔬 Executando Mineração C/C++ com IA em Primeiro Plano..."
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

