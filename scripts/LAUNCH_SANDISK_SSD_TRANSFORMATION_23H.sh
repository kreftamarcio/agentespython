#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_SANDISK_SSD_TRANSFORMATION_23H.sh
# ==============================================================================
# Daemon Soberano de Transformação SanDisk USB em SSD Flash & Zero Gargalo de IDEs
# Topologia: SanDisk Cruzer Blade 16GB Flash NAND -> /media/doido/SANDISK_TURBO_SSD
# Otimizações: Ext4 stride=1024,stripe_width=1024, noatime,commit=120,barrier=0,writeback
# Scheduler: [none] Lockless Direct Submission | read_ahead_kb: 2048 KB (2MB)
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_sandisk_ssd_transformer_engine.py"
PID_FILE="${HUB_ROOT}/telemetry/sandisk_ssd_transformer.pid"
LOG_FILE="${HUB_ROOT}/telemetry/sandisk_ssd_transformer.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_sandisk_ssd_transformation.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_sandisk_ssd/sandisk_ssd_snapshot_zstd.parquet"
SANDISK_MOUNT="/media/doido/SANDISK_TURBO_SSD"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HUB_ROOT}/data/copilot_sandisk_ssd"
mkdir -p "${SANDISK_MOUNT}/snapshots" 2>/dev/null || true
mkdir -p "${SANDISK_MOUNT}/ide_scratch" 2>/dev/null || true
mkdir -p "${SANDISK_MOUNT}/ide_logs" 2>/dev/null || true

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Engine SanDisk SSD Transformer já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🚀 [START] Iniciando Engine SanDisk SSD Transformer em background (while True)..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 16 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Engine iniciado com PID: $PID"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Engine SanDisk SSD Transformer (PID: $PID)..."
        kill -TERM "$PID" 2>/dev/null || true
        rm -f "$PID_FILE"
        echo "✅ [CONCLUÍDO] Processo finalizado."
    else
        echo "ℹ️ [INFO] Nenhum PID registrado encontrado."
    fi
}

status_daemon() {
    echo "================================================================================"
    echo "📊 STATUS DO DAEMON SANDISK FLASH SSD & DESGARGALAMENTO DE IDES"
    echo "================================================================================"
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            UPTIME=$(ps -o etime= -p "$PID" | tr -d ' ')
            RSS_MEM=$(ps -o rss= -p "$PID" | awk '{printf "%.2f MB", $1/1024}')
            echo "🟢 Status    : ATIVO (PID: $PID)"
            echo "⏱️ Tempo Rodando: $UPTIME"
            echo "🧠 Uso de RAM: $RSS_MEM"
        else
            echo "🔴 Status    : MORTO (PID $PID não encontrado, arquivo de lock órfão)"
        fi
    else
        echo "⚪ Status    : PARADO (Nenhum daemon ativo)"
    fi

    echo "--------------------------------------------------------------------------------"
    echo "💾 PONTO DE MONTAGEM FLASH SANDISK:"
    if mountpoint -q "$SANDISK_MOUNT"; then
        df -h "$SANDISK_MOUNT"
        echo "⚡ Flags de Montagem: $(findmnt -no OPTIONS "$SANDISK_MOUNT")"
        if [ -d "/sys/block/sdd/queue" ]; then
            echo "⚡ Scheduler I/O   : $(cat /sys/block/sdd/queue/scheduler)"
            echo "⚡ Read-Ahead      : $(cat /sys/block/sdd/queue/read_ahead_kb) KB"
        fi
    else
        echo "⚠️ Atenção: $SANDISK_MOUNT não está montado!"
    fi

    echo "--------------------------------------------------------------------------------"
    echo "📊 TELEMETRIA ANALÍTICA DUCKDB & PARQUET:"
    if [ -f "$DUCKDB_PATH" ]; then
        SIZE_DB=$(du -h "$DUCKDB_PATH" | cut -f1)
        COUNT_SKILLS=$("$VENV_PYTHON" -c "import duckdb; con=duckdb.connect('$DUCKDB_PATH'); print(con.execute('SELECT COUNT(*) FROM sandisk_ssd_transformation_skills').fetchone()[0]); con.close()" 2>/dev/null || echo "0")
        echo "📁 DuckDB File: $DUCKDB_PATH ($SIZE_DB)"
        echo "📦 Total Skills Mineradas: $COUNT_SKILLS"
    else
        echo "📁 DuckDB File: Ainda não criado"
    fi

    if [ -f "$PARQUET_PATH" ]; then
        SIZE_PQ=$(du -h "$PARQUET_PATH" | cut -f1)
        echo "📦 Snapshot Zstd: $PARQUET_PATH ($SIZE_PQ)"
    fi
    echo "================================================================================"
}

audit_hardware() {
    echo "================================================================================"
    echo "🔬 AUDITORIA L9 DO CORONEL REVISOR: SANDISK FLASH SSD HARDWARE"
    echo "================================================================================"
    "$VENV_PYTHON" -c "
import os, sys, subprocess

print('1. Dispositivo Flash Block: /dev/sdd')
try:
    with open('/sys/block/sdd/queue/scheduler') as f:
        print(f'   -> Scheduler: {f.read().strip()}')
    with open('/sys/block/sdd/queue/read_ahead_kb') as f:
        print(f'   -> Read Ahead: {f.read().strip()} KB')
    with open('/proc/sys/vm/dirty_ratio') as f:
        print(f'   -> VM Dirty Ratio: {f.read().strip()}%')
    with open('/proc/sys/vm/dirty_background_ratio') as f:
        print(f'   -> VM Dirty Background Ratio: {f.read().strip()}%')
except Exception as e:
    print(f'   -> Erro lendo sysfs: {e}')

mount_p = '$SANDISK_MOUNT'
if os.path.ismount(mount_p):
    st = os.statvfs(mount_p)
    free_gb = (st.f_bavail * st.f_frsize) / (1024**3)
    total_gb = (st.f_blocks * st.f_frsize) / (1024**3)
    print(f'2. Ponto de Montagem: {mount_p} ({free_gb:.2f} GB livres de {total_gb:.2f} GB)')
else:
    print(f'2. Ponto de Montagem {mount_p} NÃO está montado.')
"
    echo "================================================================================"
}

run_benchmarks() {
    echo "================================================================================"
    echo "⚡ BENCHMARK FLASH NAND WRITE & READ THROUGHPUT"
    echo "================================================================================"
    "$VENV_PYTHON" -c "
import time, os

mount_p = '$SANDISK_MOUNT'
if not os.path.exists(mount_p):
    print(f'Ponto de montagem {mount_p} inacessível.')
    sys.exit(1)

test_file = os.path.join(mount_p, 'ide_scratch', 'bench_16mb.bin')
data = b'X' * (16 * 1024 * 1024)

# Teste Escrita com fsync
t0 = time.perf_counter()
with open(test_file, 'wb') as f:
    f.write(data)
    f.flush()
    os.fsync(f.fileno())
t_write = time.perf_counter() - t0
speed_w = 16.0 / t_write
print(f'1. Escrita Sequencial 16MB com FSYNC: {speed_w:.2f} MB/s (Tempo: {t_write:.2f}s)')

# Teste Leitura
t0 = time.perf_counter()
with open(test_file, 'rb') as f:
    _ = f.read()
t_read = time.perf_counter() - t0
speed_r = 16.0 / t_read
print(f'2. Leitura Sequencial 16MB          : {speed_r:.2f} MB/s (Tempo: {t_read:.2f}s)')

if os.path.exists(test_file):
    os.remove(test_file)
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
    audit)
        audit_hardware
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
        echo "Uso: $0 {start|stop|restart|status|logs|audit|bench|test|run}"
        exit 1
        ;;
esac

