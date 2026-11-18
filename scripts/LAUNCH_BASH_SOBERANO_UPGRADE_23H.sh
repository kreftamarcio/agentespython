#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_BASH_SOBERANO_UPGRADE_23H.sh
# ==============================================================================
# Daemon Soberano de Upgrade do Bash Soberano (+200%) & Mineração Contínua (while True)
# Topologia: Ext4 Flash-Tuned, POSIX Strict Mode, AST L9 Gate, Zero-Latency
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_bash_soberano_upgrade_engine.py"
PID_FILE="${HUB_ROOT}/telemetry/bash_soberano_upgrade.pid"
LOG_FILE="${HUB_ROOT}/telemetry/bash_soberano_upgrade.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_bash_soberano_upgrade.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_bash_soberano"
SANDISK_MOUNT="/media/doido/SANDISK_TURBO_SSD"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${PARQUET_PATH}"

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Engine de Upgrade do Bash Soberano já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🚀 [START] Iniciando Engine de Upgrade do Bash Soberano (+200%) em background (while True)..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Engine iniciado com PID: $PID"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Engine de Upgrade do Bash Soberano (PID: $PID)..."
        kill -TERM "$PID" 2>/dev/null || true
        rm -f "$PID_FILE"
        echo "✅ [CONCLUÍDO] Processo finalizado."
    else
        echo "ℹ️ [INFO] Nenhum PID registrado encontrado."
    fi
}

status_daemon() {
    echo "================================================================================"
    echo "📊 STATUS DO UPGRADE DO BASH SOBERANO (+200%) & MINERAÇÃO CONTÍNUA"
    echo "================================================================================"
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            UPTIME=$(ps -o etime= -p "$PID" | tr -d ' ')
            RSS_MEM=$(ps -o rss= -p "$PID" | awk '{printf "%.2f MB", $1/1024}')
            echo "🟢 Status       : ATIVO (PID: $PID)"
            echo "⏱️ Tempo Rodando: $UPTIME"
            echo "🧠 Uso de RAM   : $RSS_MEM"
        else
            echo "🔴 Status       : MORTO (Lock órfão PID $PID)"
        fi
    else
        echo "⚪ Status       : PARADO"
    fi

    echo "--------------------------------------------------------------------------------"
    echo "📊 TELEMETRIA ANALÍTICA DUCKDB & PARQUET:"
    if [ -f "$DUCKDB_PATH" ]; then
        SIZE_DB=$(du -h "$DUCKDB_PATH" | cut -f1)
        COUNT_SKILLS=$("$VENV_PYTHON" -c "import duckdb; con=duckdb.connect('$DUCKDB_PATH'); print(con.execute('SELECT COUNT(*) FROM bash_soberano_upgrade_skills').fetchone()[0]); con.close()" 2>/dev/null || echo "0")
        echo "📁 DuckDB File  : $DUCKDB_PATH ($SIZE_DB)"
        echo "📦 Total Skills : $COUNT_SKILLS registradas"
    fi
    echo "================================================================================"
}

cravar_atualizacoes() {
    echo "================================================================================"
    echo "👑 DISPARANDO CRAVAMENTO ATÔMICO NO BASH SOBERANO VIA /AGENTESPYTHON"
    echo "================================================================================"
    "$VENV_PYTHON" "$HUB_ROOT/src/agentes_python_hub.py" --cravar-bash
}

case "$1" in
    start)
        start_daemon
        ;;
    stop)
        stop_daemon
        ;;
    restart)
        stop_daemon
        sleep 1
        start_daemon
        ;;
    status)
        status_daemon
        ;;
    logs)
        tail -n 50 -f "$LOG_FILE"
        ;;
    cravar)
        cravar_atualizacoes
        ;;
    test)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --test
        ;;
    run)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs|cravar|test|run}"
        exit 1
        ;;
esac

