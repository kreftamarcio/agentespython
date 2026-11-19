#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_DESKTOP_HYPER_SPEED_23H.sh
# ==============================================================================
# Daemon Soberano de Hiper-Velocidade & Mineração do Desktop Ryzen (while True)
# Hardware: AMD Ryzen 5 1600 (12T) | 8GB RAM + 11.5GB ZRAM (Zstd) | Tri-Storage
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_desktop_hyper_speed_engine.py"
PID_FILE="${HUB_ROOT}/telemetry/desktop_hyper_speed.pid"
LOG_FILE="${HUB_ROOT}/telemetry/desktop_hyper_speed.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_desktop_hyper_speed.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_desktop_speed/desktop_hyper_speed_snapshot_zstd.parquet"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HUB_ROOT}/data/copilot_desktop_speed"

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Engine de Hiper-Velocidade já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🚀 [START] Iniciando Engine Desktop Hyper-Speed em background (while True)..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Engine iniciado com PID: $PID"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Engine Desktop Hyper-Speed (PID: $PID)..."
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
    echo "📊 STATUS DO ENGINE DESKTOP RYZEN HYPER-SPEED"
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
count = con.execute('SELECT count(*) FROM desktop_optimization_skills').fetchone()[0]
samples = con.execute('SELECT count(*) FROM hardware_empirical_telemetry').fetchone()[0]
recent_hw = con.execute('SELECT cpu_usage_pct, ram_used_mb, io_write_speed_mbs FROM hardware_empirical_telemetry ORDER BY sample_id DESC LIMIT 1').fetchone()
print(f'📦 Skills de Otimização   : {count}')
print(f'⚡ Amostras de Telemetria : {samples}')
if recent_hw:
    print(f'🖥️ CPU: {recent_hw[0]}% | RAM: {recent_hw[1]:.0f} MB | I/O Write: {recent_hw[2]:.1f} MB/s')
con.close()
if os.path.exists('$PARQUET_PATH'):
    print(f'📁 Snapshot Parquet Zstd L19: {os.path.getsize(\"$PARQUET_PATH\")} bytes')
" 2>/dev/null || true
    fi
    echo "================================================================================"
}

run_benchmarks() {
    echo "⚡ [HARDWARE BENCHMARK] Executando medição de latência de RAM e I/O SSD..."
    "$VENV_PYTHON" -c "
import time, os, psutil
print('1. CPU Info: 12 Threads (AMD Ryzen 5 1600)')
print(f'2. RAM: {psutil.virtual_memory().total / (1024**3):.2f} GB (Livre: {psutil.virtual_memory().available / (1024**3):.2f} GB)')
print(f'3. ZRAM: {psutil.swap_memory().total / (1024**3):.2f} GB (Usado: {psutil.swap_memory().used / (1024**3):.2f} GB)')

# RAM Latency Benchmark
t0 = time.perf_counter()
arr = [i for i in range(1_000_000)]
s = sum(arr)
t_ram = (time.perf_counter() - t0) * 1000
print(f'4. Micro-Benchmark RAM Latência (1M inteiros): {t_ram:.2f} ms')
"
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
    bench)
        run_benchmarks
        ;;
    test)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --test
        ;;
    run)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs|bench|test|run}"
        exit 1
        ;;
esac

