#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_GEMINI_ADK_CYBERSECURITY_23H.sh
# ==============================================================================
# Daemon Soberano de Mineração Contínua (while True): Google ADK & Cibersegurança
# Governança: Coronel Revisor L9 / Antigravity Hub Soberano
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_gemini_adk_cybersecurity_engine.py"
PID_FILE="${HUB_ROOT}/telemetry/gemini_adk_cyber.pid"
LOG_FILE="${HUB_ROOT}/telemetry/gemini_adk_cyber.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_gemini_adk_cybersecurity.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_adk_cybersecurity/adk_cybersecurity_snapshot_zstd.parquet"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HUB_ROOT}/data/copilot_adk_cybersecurity"

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Engine Google ADK & Cibersegurança já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🚀 [START] Iniciando Engine Google ADK & Cibersegurança em background (while True)..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Engine iniciado com PID: $PID"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Engine Google ADK & Cibersegurança (PID: $PID)..."
        kill -TERM "$PID" 2>/dev/null || true
        sleep 2
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ Forçando encerramento (SIGKILL)..."
            kill -9 "$PID" 2>/dev/null || true
        fi
        rm -f "$PID_FILE"
        echo "✅ [SUCESSO] Processo encerrado."
    else
        echo "ℹ️ Nenhum processo ativo encontrado no PID file."
    fi
}

status_daemon() {
    echo "================================================================================"
    echo "📊 STATUS DO ENGINE GOOGLE ADK & CIBERSEGURANÇA DE FRONTEIRA"
    echo "================================================================================"
    if [ -f "$PID_FILE" ] && ps -p "$(cat "$PID_FILE")" > /dev/null 2>&1; then
        echo "🟢 Status: EM EXECUÇÃO (PID: $(cat "$PID_FILE"))"
    else
        echo "⚪ Status: PARADO"
    fi

    if [ -f "$DUCKDB_PATH" ]; then
        "$VENV_PYTHON" -c "
import duckdb, os
con = duckdb.connect('$DUCKDB_PATH', read_only=True)
count = con.execute('SELECT count(*) FROM gemini_adk_cyber_skills').fetchone()[0]
domains = con.execute('SELECT domain, count(*) FROM gemini_adk_cyber_skills GROUP BY domain').fetchall()
print(f'📦 Total de Skills Mineradas: {count}')
for d in domains:
    print(f'  • {d[0]:32}: {d[1]} skills')
con.close()
if os.path.exists('$PARQUET_PATH'):
    print(f'📁 Snapshot Parquet Zstd L19: {os.path.getsize(\"$PARQUET_PATH\")} bytes')
" 2>/dev/null || true
    fi
    echo "================================================================================"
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
    test)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --test
        ;;
    run)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs|test|run}"
        exit 1
        ;;
esac

