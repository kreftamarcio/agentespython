#!/usr/bin/env bash
# ==============================================================================
# LAUNCH_EXTREME_CPP_NANOBIND_DUCKDB.sh
# ==============================================================================
# Daemon Soberano de Mineração Contínua C++ & Nanobind Interop + DuckDB Analytics
# Governança: Coronel Revisor L9 / Antigravity Hub Soberano
# ==============================================================================

set -eo pipefail

HUB_ROOT="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
VENV_PYTHON="/media/doido/DADOS/05_SSD_OFFLOAD/skills_hub_venv/bin/python3"
ENGINE_SCRIPT="${HUB_ROOT}/src/masterclass_phd_cpp_nanobind_duckdb_extreme_engine.py"
PID_FILE="${HUB_ROOT}/telemetry/extreme_cpp_nanobind.pid"
LOG_FILE="${HUB_ROOT}/telemetry/extreme_cpp_nanobind.log"
DUCKDB_PATH="${HUB_ROOT}/telemetry/hub_cpp_nanobind_extreme_mining.duckdb"
PARQUET_PATH="${HUB_ROOT}/data/copilot_cpp_extreme/cpp_nanobind_extreme_snapshot_zstd.parquet"

mkdir -p "${HUB_ROOT}/telemetry"
mkdir -p "${HUB_ROOT}/data/copilot_cpp_extreme"

start_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "⚠️ [AVISO] Engine C++ Nanobind já em execução (PID: $PID)."
            exit 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    echo "🚀 [START] Iniciando Engine C++ Nanobind & DuckDB Analytics em background (while True)..."
    nohup "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 15 > "$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    echo "✅ [SUCESSO] Engine C++ iniciado com PID: $PID"
    echo "📄 Logs: $LOG_FILE"
}

stop_daemon() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "🛑 [STOP] Encerrando Engine C++ Nanobind (PID: $PID)..."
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
    echo "📊 STATUS DO ENGINE C++ NANOBIND & DUCKDB ANALYTICS"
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
assets = con.execute('SELECT count(*) FROM cpp_nanobind_assets').fetchone()[0]
benchs = con.execute('SELECT count(*) FROM nanobind_benchmark_telemetry').fetchone()[0]
cross = con.execute('SELECT count(*) FROM cpp_llm_inference_cross_analytics').fetchone()[0]
print(f'📦 Ativos C++ Minerados     : {assets}')
print(f'⚡ Benchmarks Registrados   : {benchs}')
print(f'🔗 Cruzamentos Analíticos   : {cross}')
con.close()
if os.path.exists('$PARQUET_PATH'):
    print(f'📁 Snapshot Parquet Zstd L19: {os.path.getsize(\"$PARQUET_PATH\")} bytes')
" 2>/dev/null || true
    fi
    echo "================================================================================"
}

run_benchmarks() {
    echo "⚡ [BENCHMARK] Executando Micro-Benchmark dos 5 Kernels C++ via Nanobind..."
    "$VENV_PYTHON" -c "
import sys, time, math, random
sys.path.insert(0, '${HUB_ROOT}/src/cpp_kernels')
import fast_llm_ops

dim = 4096
x = [random.uniform(-1.0, 1.0) for _ in range(dim)]
y = [random.uniform(-1.0, 1.0) for _ in range(dim)]
w = [1.0] * dim
c = [math.cos(i * 0.01) for i in range(dim)]
s = [math.sin(i * 0.01) for i in range(dim)]

def dot_py(a, b): return sum(ai * bi for ai, bi in zip(a, b))
def rms_py(v, weight):
    inv_r = 1.0 / math.sqrt(sum(a*a for a in v)/len(v) + 1e-6)
    return [a * inv_r * wi for a, wi in zip(v, weight)]
def swi_py(gate, up): return [(g / (1.0 + math.exp(-g))) * u for g, u in zip(gate, up)]
def rope_py(v, cos_f, sin_f):
    out = [0.0] * len(v)
    for i in range(0, len(v), 2):
        out[i] = v[i]*cos_f[i] - v[i+1]*sin_f[i]
        out[i+1] = v[i]*sin_f[i] + v[i+1]*cos_f[i]
    return out

N = 100
# Dot
t0 = time.perf_counter()
for _ in range(N): dot_py(x, y)
t_dot_py = (time.perf_counter() - t0)/N
t0 = time.perf_counter()
for _ in range(N): fast_llm_ops.dot_product(x, y)
t_dot_cpp = (time.perf_counter() - t0)/N

# RMS
t0 = time.perf_counter()
for _ in range(N): rms_py(x, w)
t_rms_py = (time.perf_counter() - t0)/N
t0 = time.perf_counter()
for _ in range(N): fast_llm_ops.fast_rmsnorm(x, w)
t_rms_cpp = (time.perf_counter() - t0)/N

# SwiGLU
t0 = time.perf_counter()
for _ in range(N): swi_py(x, y)
t_swi_py = (time.perf_counter() - t0)/N
t0 = time.perf_counter()
for _ in range(N): fast_llm_ops.fast_swiglu(x, y)
t_swi_cpp = (time.perf_counter() - t0)/N

# RoPE
t0 = time.perf_counter()
for _ in range(N): rope_py(x, c, s)
t_rope_py = (time.perf_counter() - t0)/N
t0 = time.perf_counter()
for _ in range(N): fast_llm_ops.fast_rope(x, c, s)
t_rope_cpp = (time.perf_counter() - t0)/N

print(f'+----------------------+---------------+------------------+---------+')
print(f'| Kernel LLM (dim=4096)| CPython (µs)  | Nanobind C++ (µs)| Speedup |')
print(f'+----------------------+---------------+------------------+---------+')
print(f'| Dot Product          | {t_dot_py*1e6:13.2f} | {t_dot_cpp*1e6:16.2f} | {t_dot_py/t_dot_cpp:6.2f}x |')
print(f'| RMSNorm              | {t_rms_py*1e6:13.2f} | {t_rms_cpp*1e6:16.2f} | {t_rms_py/t_rms_cpp:6.2f}x |')
print(f'| SwiGLU               | {t_swi_py*1e6:13.2f} | {t_swi_cpp*1e6:16.2f} | {t_swi_py/t_swi_cpp:6.2f}x |')
print(f'| RoPE Embeddings      | {t_rope_py*1e6:13.2f} | {t_rope_cpp*1e6:16.2f} | {t_rope_py/t_rope_cpp:6.2f}x |')
print(f'+----------------------+---------------+------------------+---------+')
"
}

run_analytics() {
    echo "📊 [DUCKDB] Consulta Cruzada C++ & LLM Inference Pipelines..."
    "$VENV_PYTHON" -c "
import duckdb
con = duckdb.connect('$DUCKDB_PATH', read_only=True)
query = '''
SELECT cpp_repo, cpp_category, py_inference_cluster, cross_link_count, avg_cpp_mccabe
FROM cpp_llm_inference_cross_analytics
ORDER BY cross_link_count DESC
LIMIT 10;
'''
res = con.execute(query).fetchall()
print('+--------------------------------------+--------------------------------------------------+-------------+')
print('| Repositório C++                      | Cluster de Inferência LLM                        | Ocorrências |')
print('+--------------------------------------+--------------------------------------------------+-------------+')
for r in res:
    print(f'| {r[0]:36} | {r[2][:48]:48} | {r[3]:11} |')
print('+--------------------------------------+--------------------------------------------------+-------------+')
con.close()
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
    benchmark)
        run_benchmarks
        ;;
    analytics)
        run_analytics
        ;;
    test)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --test
        ;;
    run)
        "$VENV_PYTHON" "$ENGINE_SCRIPT" --interval 3.0 --batch-size 15
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs|benchmark|analytics|test|run}"
        exit 1
        ;;
esac

