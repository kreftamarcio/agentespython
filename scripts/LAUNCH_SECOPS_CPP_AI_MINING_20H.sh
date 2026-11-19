#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_SECOPS_CPP_AI_MINING_20H.sh
# ==============================================================================
# Daemon Soberano de Mineração Contínua em SecOps C/C++ & Modelos de IA Free Tier
# Operação contínua (while True) até as 20:00:00 de hoje (18/11/2026)
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_secops_cpp_ai_mining_engine.py"
PID_FILE="${HUB_ROOT}/data/copilot_secops_cpp_ai/secops_cpp_ai.pid"
LOG_FILE="${HUB_ROOT}/data/copilot_secops_cpp_ai/secops_cpp_ai_mining.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_secops_cpp_ai_mining.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_secops_cpp_ai/secops_cpp_ai_snapshot_zstd.parquet"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HUB_ROOT}/data/copilot_secops_cpp_ai"

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Engine de Mineração SecOps C++ AI já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🚀 [START] Disparando Mineração Contínua SecOps C/C++ & Free AI até as 20:00:00..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16 --hour 20 --minute 0 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Engine iniciado com PID: $PID operando continuamente até as 20:00:00"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Mineração SecOps C++ AI (PID: $PID)..."
        kill -TERM "$PID" 2>/dev/null || true
        rm -f "$PID_FILE"
        echo "✅ [CONCLUÍDO] Processo finalizado."
    else
        echo "ℹ️ [INFO] Nenhum PID registrado encontrado."
    fi
}

status_daemon() {
    echo "================================================================================"
    echo "🛡️ STATUS DA MINERAÇÃO SECOPS C/C++ & MODELOS IA FREE TIER (META: 20:00)"
    echo "================================================================================"
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            UPTIME=$(ps -o etime= -p "$PID" | tr -d ' ')
            RSS_MEM=$(ps -o rss= -p "$PID" | awk '{printf "%.2f MB", $1/1024}')
            echo "🟢 Status       : EM EXECUÇÃO CONTÍNUA (PID: $PID)"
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
        COUNT_SKILLS=$("$VENV_PYTHON" -c "import duckdb; con=duckdb.connect('$DUCKDB_PATH'); print(con.execute('SELECT COUNT(*) FROM secops_cpp_ai_skills').fetchone()[0]); con.close()" 2>/dev/null || echo "0")
        echo "📁 DuckDB File  : $DUCKDB_PATH ($SIZE_DB)"
        echo "📦 Total Skills : $COUNT_SKILLS catalogadas"
    fi

    if [ -f "$PARQUET_PATH" ]; then
        SIZE_PQ=$(du -h "$PARQUET_PATH" | cut -f1)
        echo "📦 Snapshot Zstd: $PARQUET_PATH ($SIZE_PQ)"
    fi

    if [ -f "${HUB_ROOT}/docs/reports/CHECKPOINT_SECOPS_CPP_AI_20H.md" ]; then
        echo "--------------------------------------------------------------------------------"
        cat "${HUB_ROOT}/docs/reports/CHECKPOINT_SECOPS_CPP_AI_20H.md" | head -n 8
    fi
    echo "================================================================================"
}

run_sample() {
    echo "================================================================================"
    echo "🔍 AMOSTRA DAS ÚLTIMAS 5 SKILLS MINERADAS DE SECOPS C/C++"
    echo "================================================================================"
    "$VENV_PYTHON" -c "
import duckdb
con = duckdb.connect('$DUCKDB_PATH')
rows = con.execute('''
    SELECT id, category, title, free_tier_model, cvss_or_gain
    FROM secops_cpp_ai_skills
    ORDER BY created_at DESC
    LIMIT 5
''').fetchall()
for r in rows:
    print(f'[{r[0]}] CVSS/Ganho: {r[4]} | Modelo: {r[3]}')
    print(f'   -> Categoria: {r[1]} | Título: {r[2]}')
con.close()
"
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
    sample)
        run_sample
        ;;
    test)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --test
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs|sample|test}"
        exit 1
        ;;
esac

