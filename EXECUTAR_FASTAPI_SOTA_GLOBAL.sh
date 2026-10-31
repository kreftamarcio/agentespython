#!/usr/bin/env bash
# ==============================================================================
# ⚡ FASTAPI SOTA APEX: RUNNER E KERNEL GLOBAL DE PRODUÇÃO (2026)
# ==============================================================================
# Referência Arquitetural Global Minerada dos 12 Melhores Projetos do Planeta:
#   • Engine ASGI: Granian Rust (Hyper) & Uvicorn (uvloop + httptools)
#   • Otimização de GC: Lifespan com gc.freeze() (Padrão vLLM)
#   • Serialização: Zero-Copy via Pydantic-Core Rust & JSONResponse
#   • Resiliência: Detecção de Desconexão Ativa em Streaming SSE de LLMs
#   • Padrão de Erro: RFC 7807 Problem Details com Correlation ID
# ==============================================================================

set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
REFERENCE_DIR="$HUB_DIR/reference"
TESTS_DIR="$HUB_DIR/tests"
DB_PATH="$HUB_DIR/router_telemetry.duckdb"

# Cores ANSI
RED='\033[1;31m'
GREEN='\033[1;32m'
YELLOW='\033[1;33m'
BLUE='\033[1;34m'
CYAN='\033[1;36m'
MAGENTA='\033[1;35m'
BOLD='\033[1m'
NC='\033[0m'

header() {
    clear 2>/dev/null || printf '\033c' 2>/dev/null || true
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║            ⚡ FASTAPI SOTA APEX: KERNEL GLOBAL DE PRODUÇÃO (WORLD-TIER 2026)          ║${NC}"
    echo -e "${CYAN}║         Granian Rust ASGI · vLLM gc.freeze() · SSE Streaming · RFC 7807              ║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════════════════════════════════╝${NC}"
    echo -e "${BLUE}Workstation:${NC} $(hostname) | ${BLUE}Hub:${NC} $HUB_DIR"
    echo -e "${CYAN}──────────────────────────────────────────────────────────────────────────────────────${NC}"
}

setup_env() {
    cd "$HUB_DIR"
    if [ -f "$HUB_DIR/.env" ]; then
        set -a; source "$HUB_DIR/.env"; set +a
    fi
    if [ -f "/home/doido/.env" ]; then
        set -a; source "/home/doido/.env"; set +a
    fi
    if [ -d "$HUB_DIR/.venv" ]; then
        source "$HUB_DIR/.venv/bin/activate"
    fi
    export PYTHONPATH="$REFERENCE_DIR:$HUB_DIR/src:$HUB_DIR/libs/sorcerer-core/src:$HUB_DIR/libs/extreme-stealth-crawl/src:$HUB_DIR/libs/gemini-tank-core/src:$HUB_DIR/libs/tri-engine-router/src:$HUB_DIR/libs/ai-repo-scraper/src:$HUB_DIR/libs/auth-sentinel/src:$HUB_DIR/libs/sovereign-voice/src:${PYTHONPATH:-}"
}

# ------------------------------------------------------------------------------
# 1. INICIAR SERVIDOR SOTA (GRANIAN RUST OU UVICORN)
# ------------------------------------------------------------------------------
fn_serve() {
    setup_env
    header
    echo -e "${BOLD}${GREEN}🚀 INICIANDO SERVIDOR FASTAPI SOTA EM ALTA CONCORRÊNCIA...${NC}\n"
    
    local host="${HOST:-0.0.0.0}"
    local port="${PORT:-8000}"
    local workers="${WORKERS:-4}"
    local threads="${THREADS:-2}"

    if command -v granian >/dev/null 2>&1 || [ -f "$HUB_DIR/.venv/bin/granian" ]; then
        echo -e "${CYAN}✓ Kernel ASGI Detectado:${NC} ${BOLD}Granian Rust (Engine Hyper)${NC}"
        echo -e "${BLUE}  • Host:${NC} $host:$port | ${BLUE}Workers:${NC} $workers | ${BLUE}Threads:${NC} $threads | ${BLUE}Protocolos:${NC} HTTP/1.1 & HTTP/2"
        echo -e "${BLUE}  • Otimizações Ativas:${NC} gc.freeze() Lifespan, Pydantic-Core Rust, RFC 7807"
        echo -e "${YELLOW}  • Pressione Ctrl+C para encerrar o servidor.${NC}\n"
        
        exec granian --interface asgi \
            fastapi_sota_production_blueprint:app \
            --host "$host" \
            --port "$port" \
            --workers "$workers" \
            --threads "$threads" \
            --http 1/2 \
            --access-log
    else
        echo -e "${YELLOW}Granian não localizado no PATH global. Utilizando Uvicorn com uvloop...${NC}"
        exec uvicorn fastapi_sota_production_blueprint:app \
            --host "$host" \
            --port "$port" \
            --workers "$workers" \
            --loop uvloop \
            --http httptools
    fi
}

# ------------------------------------------------------------------------------
# 2. EXECUTAR SUÍTE DE TESTES E STRESS BENCHMARK
# ------------------------------------------------------------------------------
fn_test() {
    setup_env
    header
    echo -e "${BOLD}${GREEN}🧪 EXECUTANDO SUÍTE COMPLETA DE TESTES & BENCHMARK DE LATÊNCIA...${NC}\n"
    
    python -m pytest "$TESTS_DIR/test_fastapi_sota_production.py" -v -s -p anyio
    echo -e "\n${GREEN}✓ Todos os testes do Kernel FastAPI SOTA foram aprovados com sucesso absoluto!${NC}"
}

# ------------------------------------------------------------------------------
# 3. DISPARAR MINERAÇÃO PLANETÁRIA DE REPOSITÓRIOS
# ------------------------------------------------------------------------------
fn_mine() {
    setup_env
    header
    echo -e "${BOLD}${MAGENTA}🛰️ DISPARANDO MINERAÇÃO PLANETÁRIA DO ECOSSISTEMA FASTAPI...${NC}\n"
    
    python "$HUB_DIR/scripts/mineracao_planetaria_fastapi_definitiva.py"
    echo -e "\n${GREEN}✓ Telemetria de repositórios sincronizada no DuckDB com sucesso!${NC}"
}

# ------------------------------------------------------------------------------
# 4. EXIBIR TELEMETRIA DUCKDB
# ------------------------------------------------------------------------------
fn_telemetry() {
    setup_env
    header
    echo -e "${BOLD}${CYAN}📊 TELEMETRIA MUNDIAL DOS LÍDERES FASTAPI (DUCKDB RADAR)...${NC}\n"
    
    python -c "
import duckdb
con = duckdb.connect('$DB_PATH')
rows = con.execute('''
    SELECT repo, stars, forks, category, license 
    FROM fastapi_world_tier 
    ORDER BY stars DESC
''').fetchall()

print(f'{\"REPOSITÓRIO\":<45} | {\"ESTRELAS\":>9} | {\"FORKS\":>8} | {\"CATEGORIA\":<30} | {\"LICENÇA\"}')
print('-' * 115)
for r in rows:
    print(f'{r[0]:<45} | {r[1]:>9,} | {r[2]:>8,} | {r[3]:<30} | {r[4]}')
con.close()
"
}

# ------------------------------------------------------------------------------
# 5. VERIFICAÇÃO INTEGRAL TOTAL (MINERAÇÃO + TESTES + DUCKDB)
# ------------------------------------------------------------------------------
fn_all() {
    setup_env
    header
    echo -e "${BOLD}${CYAN}╔══════════════════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${CYAN}║     ⚡ EXECUÇÃO TOTAL DO ECOSSISTEMA FASTAPI SOTA WORLD-TIER (2026)          ║${NC}"
    echo -e "${BOLD}${CYAN}╚══════════════════════════════════════════════════════════════════════════════╝${NC}\n"
    
    echo -e "==> [Passo 1/4] Mineração Planetária e Auditoria no GitHub..."
    python "$HUB_DIR/scripts/mineracao_planetaria_fastapi_definitiva.py"
    
    echo -e "\n==> [Passo 2/4] Verificação de Telemetria no DuckDB..."
    fn_telemetry
    
    echo -e "\n==> [Passo 3/4] Bateria de Testes Unitários e Benchmark de Estresse (60 Conexões)..."
    python -m pytest "$TESTS_DIR/test_fastapi_sota_production.py" -v -s -p anyio
    
    echo -e "\n==> [Passo 4/4] Verificação Holística das Bibliotecas Soberanas do Hub..."
    python -m pytest "$TESTS_DIR/test_all_libs.py" -q
    
    echo -e "\n${BOLD}${GREEN}🏆 CERTIFICAÇÃO FASTAPI SOTA: 100% OPERACIONAL, VALIDADE GLOBAL COMPROVADA!${NC}"
}

# ------------------------------------------------------------------------------
# PARSER CLI
# ------------------------------------------------------------------------------
case "${1:-}" in
    --serve|-s)
        fn_serve
        exit 0
        ;;
    --test|-t)
        fn_test
        exit 0
        ;;
    --mine|-m)
        fn_mine
        exit 0
        ;;
    --telemetry|--radar|-r)
        fn_telemetry
        exit 0
        ;;
    --all|-a)
        fn_all
        exit 0
        ;;
    --help|-h)
        header
        echo -e "${BOLD}MODOS DE EXECUÇÃO DO FASTAPI SOTA RUNNER:${NC}\n"
        echo "  ./EXECUTAR_FASTAPI_SOTA_GLOBAL.sh --serve       Inicia o servidor Granian Rust (HTTP/1 & HTTP/2)"
        echo "  ./EXECUTAR_FASTAPI_SOTA_GLOBAL.sh --test        Executa a suíte de testes com medição de p95/p99"
        echo "  ./EXECUTAR_FASTAPI_SOTA_GLOBAL.sh --mine        Dispara a mineração planetária e atualiza DuckDB"
        echo "  ./EXECUTAR_FASTAPI_SOTA_GLOBAL.sh --telemetry   Exibe a tabela de telemetria dos líderes globais"
        echo "  ./EXECUTAR_FASTAPI_SOTA_GLOBAL.sh --all         Executa mineração, sincronização DuckDB e testes"
        echo ""
        exit 0
        ;;
esac

# ------------------------------------------------------------------------------
# MENU INTERATIVO (QUANDO INVOCADO SEM ARGUMENTOS)
# ------------------------------------------------------------------------------
while true; do
    header
    echo -e "  ${GREEN}[1]${NC} 🚀 ${BOLD}Iniciar Servidor Granian Rust ASGI${NC} (Hyper Engine HTTP/1 & HTTP/2 na porta 8000)"
    echo -e "  ${GREEN}[2]${NC} 🧪 ${BOLD}Executar Testes & Benchmark de Concorrência${NC} (p50, p95, p99 < 25ms)"
    echo -e "  ${GREEN}[3]${NC} 🛰️ ${BOLD}Disparar Mineração Planetária${NC} (GitHub Telemetry + DuckDB Sync)"
    echo -e "  ${GREEN}[4]${NC} 📊 ${BOLD}Exibir Radar de Telemetria Mundial${NC} (Top 12 Repositórios Mundiais)"
    echo -e "  ${CYAN}[5]${NC} ⚡ ${BOLD}Executar Validação Total de Ponta a Ponta${NC} (Minerar + Testar + Cravar)"
    echo -e "  ${BLUE}[6]${NC} 📄 Abrir Blueprint de Referência no VS Code"
    echo -e "  ${RED}[0]${NC} Sair"
    echo ""
    read -rp "Digite a opção desejada [0-6]: " opt

    case "$opt" in
        1) fn_serve ;;
        2) fn_test; echo ""; read -rp "Pressione ENTER para continuar..." _ ;;
        3) fn_mine; echo ""; read -rp "Pressione ENTER para continuar..." _ ;;
        4) fn_telemetry; echo ""; read -rp "Pressione ENTER para continuar..." _ ;;
        5) fn_all; echo ""; read -rp "Pressione ENTER para continuar..." _ ;;
        6) code "$REFERENCE_DIR/fastapi_sota_production_blueprint.py"; sleep 1 ;;
        0|q|Q) echo -e "\n${CYAN}Encerrado com sucesso.${NC}"; exit 0 ;;
        *) echo -e "${RED}Opção inválida.${NC}"; sleep 1 ;;
    esac
done
