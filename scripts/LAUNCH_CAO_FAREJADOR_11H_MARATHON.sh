#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_CAO_FAREJADOR_11H_MARATHON.sh
# ==============================================================================
# Daemon Soberano da Maratona Cão Farejador Extremo até as 11:00 da Manhã (while True)
# Fonte Chat: https://share.gemini.google/mjhUnBtKrYrm | OWASP Top 10 | Google ADK
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_cao_farejador_11h_marathon_engine.py"
PID_FILE="${HUB_ROOT}/data/copilot_cao_farejador_11h/cao_farejador_11h.pid"
LOG_FILE="${HUB_ROOT}/data/copilot_cao_farejador_11h/cao_farejador_11h_marathon.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_cao_farejador_11h.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_cao_farejador_11h/cao_farejador_11h_snapshot_zstd.parquet"
SANDISK_MOUNT="/media/doido/SANDISK_TURBO_SSD"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HUB_ROOT}/data/copilot_cao_farejador_11h"

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Maratona do Cão Farejador 11H já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🐕 [START] Disparando Maratona Cão Farejador Extremo até as 11:00 da Manhã (while True)..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Maratona iniciada com PID: $PID operando continuamente até as 11:00:00"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Maratona Cão Farejador 11H (PID: $PID)..."
        kill -TERM "$PID" 2>/dev/null || true
        rm -f "$PID_FILE"
        echo "✅ [CONCLUÍDO] Processo finalizado."
    else
        echo "ℹ️ [INFO] Nenhum PID registrado encontrado."
    fi
}

status_daemon() {
    echo "================================================================================"
    echo "🐕 STATUS DA MARATONA CÃO FAREJADOR EXTREMO (META: 11:00 DA MANHÃ)"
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
        COUNT_SKILLS=$("$VENV_PYTHON" -c "import duckdb; con=duckdb.connect('$DUCKDB_PATH'); print(con.execute('SELECT COUNT(*) FROM cao_farejador_11h_threat_skills').fetchone()[0]); con.close()" 2>/dev/null || echo "0")
        echo "📁 DuckDB File  : $DUCKDB_PATH ($SIZE_DB)"
        echo "📦 Total Ameaças: $COUNT_SKILLS farejadas"
    fi

    if [ -f "$PARQUET_PATH" ]; then
        SIZE_PQ=$(du -h "$PARQUET_PATH" | cut -f1)
        echo "📦 Snapshot Zstd: $PARQUET_PATH ($SIZE_PQ)"
    fi

    if [ -f "${HUB_ROOT}/docs/reports/CHECKPOINT_MARATONA_CAO_FAREJADOR_11H.md" ]; then
        echo "--------------------------------------------------------------------------------"
        cat "${HUB_ROOT}/docs/reports/CHECKPOINT_MARATONA_CAO_FAREJADOR_11H.md" | head -n 8
    fi
    echo "================================================================================"
}

run_sniff_sample() {
    echo "================================================================================"
    echo "🔍 AMOSTRA DA MARATONA 11H (ÚLTIMAS 5 AMEAÇAS/SKILLS FAREJADAS)"
    echo "================================================================================"
    "$VENV_PYTHON" -c "
import duckdb
con = duckdb.connect('$DUCKDB_PATH')
rows = con.execute('''
    SELECT id, category, title, cvss_score, target_layer
    FROM cao_farejador_11h_threat_skills
    ORDER BY created_at DESC
    LIMIT 5
''').fetchall()
for r in rows:
    print(f'[{r[0]}] CVSS: {r[3]} | Camada: {r[4]} | Categoria: {r[1]}')
    print(f'   -> Título: {r[2]}')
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
    sniff)
        run_sniff_sample
        ;;
    test)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --test
        ;;
    run)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs|sniff|test|run}"
        exit 1
        ;;
esac

