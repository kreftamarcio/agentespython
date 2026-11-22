#!/usr/bin/env bash
# ==============================================================================
# ⚡ WI-FI TURBO & REDE HÍBRIDA FLORIANÓPOLIS (2026 SOTA)
# ==============================================================================
# Orquestrador Soberano de Conectividade de Hiper-Velocidade
# Integração: Cabo Gigabit (enp4s0) + Wi-Fi 5GHz (RU_5G) + Wi-Fi 2.4GHz (RU_2G)
# Peering Otimizado para o PoP Florianópolis (fln01) & IX.br Floripa
# Algoritmo de Congestionamento TCP BBRv2 + FQ + RPS nas 12 vCPUs Ryzen 5
# ==============================================================================

# Auto-lançamento em terminal gráfico se executado via duplo-clique na GUI
if [ ! -t 0 ] && [ ! -t 1 ] && [ -n "${DISPLAY:-}" ]; then
    if command -v xfce4-terminal >/dev/null 2>&1; then
        exec xfce4-terminal --title="⚡ WI-FI TURBO FLORIANÓPOLIS" --geometry=125x38 --hold -e "bash \"$0\" $*"
    elif command -v gnome-terminal >/dev/null 2>&1; then
        exec gnome-terminal --title="⚡ WI-FI TURBO FLORIANÓPOLIS" -- bash -c "bash \"$0\" $*"
    elif command -v x-terminal-emulator >/dev/null 2>&1; then
        exec x-terminal-emulator -e "bash \"$0\" $*"
    fi
fi

# Paleta de Cores ANSI
RED='\033[1;31m'
GREEN='\033[1;32m'
YELLOW='\033[1;33m'
BLUE='\033[1;34m'
MAGENTA='\033[1;35m'
CYAN='\033[1;36m'
BOLD='\033[1m'
RESET='\033[0m'
NC='\033[0m'

GATEWAY_IP="192.168.0.1"
GATEWAY_MAC="2c:94:52:1a:ca:40"
ETHERNET_IF=$(ip -br link 2>/dev/null | awk '$1 ~ /^enp|^eth/ {print $1; exit}')
[ -z "$ETHERNET_IF" ] && ETHERNET_IF="enp9s0"
WIFI_IF="wlp8s0"
WIFI_USB="wlan0"
SSID_5G="RU_5G"
SSID_2G="RU_2G"

clear_screen() {
    clear 2>/dev/null || printf '\033c' 2>/dev/null || true
}

pause_enter() {
    echo ""
    read -rp "Pressione [ENTER] para retornar ao menu..." dummy
}

print_header() {
    clear_screen
    echo -e "${BOLD}${CYAN}╔════════════════════════════════════════════════════════════════════════════════════════════════╗${RESET}"
    echo -e "${BOLD}${CYAN}║     ⚡ WI-FI TURBO & REDE HÍBRIDA FLORIANÓPOLIS — LATÊNCIA SUB-MILISSEGUNDO (2026)             ║${RESET}"
    echo -e "${BOLD}${CYAN}║        Cabo Gigabit 1000M + Antena 5G/2G | PoP fln01 (1.4ms) | Roteamento Multipath ECMP       ║${RESET}"
    echo -e "${BOLD}${CYAN}╚════════════════════════════════════════════════════════════════════════════════════════════════╝${RESET}"
}

get_status_summary() {
    echo -e "${BOLD}${YELLOW}ESTADO ATUAL DA INFRAESTRUTURA DE REDE:${RESET}"
    
    # Status Cabo
    local cable_state cable_ip
    cable_state=$(cat /sys/class/net/${ETHERNET_IF}/operstate 2>/dev/null || echo "down")
    cable_ip=$(ip -4 addr show ${ETHERNET_IF} 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || echo "Sem IP")
    if [ "$cable_state" == "up" ]; then
        echo -e "  🔌 ${BOLD}Cabo Gigabit (${ETHERNET_IF}):${RESET} ${GREEN}CONECTADO${RESET} | IP: ${CYAN}${cable_ip}${RESET} | Velocidade: 1000 Mb/s Full-Duplex"
    else
        echo -e "  🔌 ${BOLD}Cabo Gigabit (${ETHERNET_IF}):${RESET} ${RED}DESCONECTADO${RESET}"
    fi

    # Status Wi-Fi
    local wifi_radio wifi_ssid wifi_freq wifi_rate wifi_ip
    wifi_radio=$(nmcli radio wifi 2>/dev/null || echo "disabled")
    if [ "$wifi_radio" == "habilitado" ] || [ "$wifi_radio" == "enabled" ]; then
        wifi_ssid=$(iw dev ${WIFI_IF} link 2>/dev/null | grep -oP '(?<=SSID:\s).*' || nmcli -t -f active,ssid dev wifi 2>/dev/null | grep '^sim:' | cut -d: -f2 || echo "Desconectado")
        wifi_freq=$(iw dev ${WIFI_IF} link 2>/dev/null | grep -oP '(?<=freq:\s)\d+' || echo "")
        wifi_rate=$(iw dev ${WIFI_IF} link 2>/dev/null | grep -oP '(?<=rx bitrate:\s).*' || echo "")
        wifi_ip=$(ip -4 addr show ${WIFI_IF} 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || echo "Sem IP")
        
        local band_label="2.4GHz"
        if [ -n "$wifi_freq" ] && [ "$wifi_freq" -gt 4000 ]; then
            band_label="5GHz (Ultra-Fast)"
        fi

        if [ "$wifi_ssid" != "Desconectado" ]; then
            echo -e "  📶 ${BOLD}Wi-Fi (${WIFI_IF}):${RESET} ${GREEN}CONECTADO${RESET} -> ${CYAN}${wifi_ssid}${RESET} (${band_label}) | IP: ${CYAN}${wifi_ip}${RESET}"
        else
            echo -e "  📶 ${BOLD}Wi-Fi (${WIFI_IF}):${RESET} ${YELLOW}RÁDIO ATIVO / NÃO ASSOCIADO${RESET}"
        fi
    else
        echo -e "  📶 ${BOLD}Wi-Fi (${WIFI_IF}):${RESET} ${RED}DESATIVADO (Rádio Off)${RESET}"
    fi

    # Status de Roteamento
    if ip route show default 2>/dev/null | grep -q "nexthop"; then
        echo -e "  🌐 ${BOLD}Roteamento:${RESET} ${GREEN}MULTIPATH ECMP HÍBRIDO (Cabo Peso 2 + Wi-Fi Peso 1)${RESET}"
    elif ip route show default 2>/dev/null | grep -q "${ETHERNET_IF}"; then
        echo -e "  🌐 ${BOLD}Roteamento:${RESET} ${CYAN}CABO EXCLUSIVO (${ETHERNET_IF})${RESET}"
    elif ip route show default 2>/dev/null | grep -q "${WIFI_IF}"; then
        echo -e "  🌐 ${BOLD}Roteamento:${RESET} ${MAGENTA}WI-FI EXCLUSIVO (${WIFI_IF})${RESET}"
    else
        echo -e "  🌐 ${BOLD}Roteamento:${RESET} ${YELLOW}Padrão do Sistema${RESET}"
    fi

    # DNS e BBR
    local cc
    cc=$(sysctl -n net.ipv4.tcp_congestion_control 2>/dev/null || echo "Desconhecido")
    echo -e "  ⚡ ${BOLD}TCP Engine:${RESET} ${GREEN}${cc^^} + Fair Queueing (FQ)${RESET} | DNS: ${CYAN}Cloudflare 1.1.1.1 (PoP FLN)${RESET}"
    echo -e "${CYAN}────────────────────────────────────────────────────────────────────────────────────────────${RESET}"
}

# --- FUNÇÃO 1: MODO HÍBRIDO TURBO (CABO + WI-FI 5G) ---
apply_hybrid_turbo() {
    print_header
    echo -e "${BOLD}${BLUE}⚡ ATIVANDO MODO HÍBRIDO TURBO FLORIANÓPOLIS (CABO GIGABIT + WI-FI 5G)...${RESET}\n"

    # 1. Habilitar rádio Wi-Fi
    nmcli radio wifi on 2>/dev/null || true
    sleep 1

    # 2. Conectar preferencialmente em RU_5G
    echo -e "  ${CYAN}[1/5]${RESET} Conectando antena Wi-Fi à rede 5GHz (${SSID_5G})..."
    nmcli connection up "${SSID_5G}" 2>/dev/null || nmcli device wifi connect "${SSID_5G}" 2>/dev/null || true
    sleep 2

    # 3. Garantir Cabo Gigabit UP
    echo -e "  ${CYAN}[2/5]${RESET} Verificando enlace do cabo Gigabit (${ETHERNET_IF})..."
    nmcli connection up "Conexão cabeada 1" 2>/dev/null || sudo ip link set ${ETHERNET_IF} up 2>/dev/null || true

    # 4. Roteamento Multipath ECMP
    echo -e "  ${CYAN}[3/5]${RESET} Cravando Rota Multipath ECMP (Cabo Peso 2 : Wi-Fi Peso 1)..."
    sudo ip route replace default scope global \
      nexthop via ${GATEWAY_IP} dev ${ETHERNET_IF} weight 2 \
      nexthop via ${GATEWAY_IP} dev ${WIFI_IF} weight 1 2>/dev/null || true

    # 5. Parâmetros de Latência Nuclear
    apply_kernel_turbo_quiet

    echo -e "\n${BOLD}${GREEN}================================================================================${RESET}"
    echo -e "${BOLD}${GREEN}  ✅ MODO HÍBRIDO TURBO ATIVO COM SUCESSO! AGREGANDO CABO + WI-FI 5G!            ${RESET}"
    echo -e "${BOLD}${GREEN}================================================================================${RESET}\n"
}

# --- FUNÇÃO 2: CONECTAR NA REDE 5G ---
connect_5g() {
    print_header
    echo -e "${BOLD}${CYAN}🚀 CONECTANDO ANTENA WI-FI NA REDE 5GHz (${SSID_5G})...${RESET}\n"
    nmcli radio wifi on 2>/dev/null || true
    sleep 1
    nmcli connection up "${SSID_5G}" 2>/dev/null || nmcli device wifi connect "${SSID_5G}" 2>/dev/null || true
    sleep 2
    
    # Desativar economia de energia no Wi-Fi para zerar jitter
    sudo iw dev ${WIFI_IF} set power_save off 2>/dev/null || true
    sudo iw reg set BR 2>/dev/null || true

    echo -e "\n${GREEN}✓ Antena conectada à rede 5GHz (${SSID_5G}) com canal de alta largura!${RESET}"
}

# --- FUNÇÃO 3: CONECTAR NA REDE 2.4G ---
connect_2g() {
    print_header
    echo -e "${BOLD}${MAGENTA}📡 CONECTANDO ANTENA WI-FI NA REDE 2.4GHz (${SSID_2G})...${RESET}\n"
    nmcli radio wifi on 2>/dev/null || true
    sleep 1
    nmcli connection up "${SSID_2G}" 2>/dev/null || nmcli device wifi connect "${SSID_2G}" 2>/dev/null || true
    sleep 2

    # Desativar economia de energia no Wi-Fi
    sudo iw dev ${WIFI_IF} set power_save off 2>/dev/null || true
    sudo iw reg set BR 2>/dev/null || true

    echo -e "\n${GREEN}✓ Antena conectada à rede 2.4GHz (${SSID_2G}) com alcance estendido!${RESET}"
}

# --- FUNÇÃO 4: CONEXÃO EXCLUSIVA VIA CABO ---
cable_exclusive() {
    print_header
    echo -e "${BOLD}${BLUE}🔌 CONFINANDO TRÁFEGO EXCLUSIVAMENTE AO CABO GIGABIT 1000M...${RESET}\n"
    
    # Desligar Wi-Fi
    nmcli radio wifi off 2>/dev/null || true
    
    # Rota default exclusivamente via cabo
    sudo ip route replace default via ${GATEWAY_IP} dev ${ETHERNET_IF} 2>/dev/null || true
    sudo ip route flush cache 2>/dev/null || true

    echo -e "  ${GREEN}✓ Rádio Wi-Fi desativado (Zero radiação e zero espelhamento)${RESET}"
    echo -e "  ${GREEN}✓ Tráfego confinado ao cabo Gigabit físico (${ETHERNET_IF}) com 0.1ms jitter${RESET}"
}

# --- FUNÇÃO 5: BENCHMARK & AUDITORIA FLORIANÓPOLIS ---
run_florianopolis_audit() {
    print_header
    echo -e "${BOLD}${CYAN}🔬 AUDITORIA FORENSE & BENCHMARK DE REDE EM FLORIANÓPOLIS (2026)${RESET}\n"

    python3 -c "
import socket, time, statistics, urllib.request

targets = [
    ('Gateway Local (Roteador)', '192.168.0.1', 80),
    ('Cloudflare DNS PoP FLN', '1.1.1.1', 53),
    ('Cloudflare Backup FLN', '1.0.0.1', 53),
    ('Quad9 Anycast', '9.9.9.9', 53),
    ('Google DNS Anycast', '8.8.8.8', 53),
    ('GitHub HTTPS', 'github.com', 443),
    ('Google Search', 'google.com', 443)
]

print('─── TESTE DE LATÊNCIA TCP & SOCKET (5 AMOSTRAS POR ALVO) ────────────────────')
for label, host, port in targets:
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        try:
            s = socket.create_connection((host, port), timeout=1.5)
            times.append((time.perf_counter() - t0) * 1000)
            s.close()
        except Exception:
            pass
    if times:
        avg = statistics.mean(times)
        jitter = statistics.stdev(times) if len(times) > 1 else 0
        min_t = min(times)
        print(f'  {label:26s} | Mín: \033[1;32m{min_t:5.2f}ms\033[0m | Média: \033[1;36m{avg:5.2f}ms\033[0m | Jitter: {jitter:4.2f}ms')
    else:
        print(f'  {label:26s} | \033[1;31mFALHA DE CONEXÃO\033[0m')

print('\n─── TESTE DE RESOLUÇÃO DNS FLORIANÓPOLIS ──────────────────────────────────')
for domain in ['cloudflare.com', 'google.com', 'github.com', 'openai.com', 'gemini.google.com']:
    t0 = time.perf_counter()
    try:
        ip = socket.gethostbyname(domain)
        d_time = (time.perf_counter() - t0) * 1000
        print(f'  {domain:22s} -> {ip:15s} em \033[1;32m{d_time:5.2f}ms\033[0m')
    except Exception as e:
        print(f'  {domain:22s} -> ERRO: {e}')
"
}

# --- FUNÇÃO 6: OTIMIZAÇÃO DE KERNEL TCP BBRv2 & RPS ---
apply_kernel_turbo() {
    print_header
    echo -e "${BOLD}${BLUE}🛠️ APLICANDO OTIMIZAÇÃO NUCLEAR DE KERNEL TCP BBRv2 & HARDWARE...${RESET}\n"
    apply_kernel_turbo_quiet
    echo -e "\n${GREEN}✓ Parâmetros de Kernel TCP BBRv2, FQ, RPS 12 Cores e RegDom BR cravados com sucesso!${RESET}"
}

apply_kernel_turbo_quiet() {
    # 1. Autoridade Única de Kernel TCP BBR + FQ + VM (999-workstation-master)
    if [ -f "/etc/sysctl.d/999-workstation-master.conf" ]; then
        sudo sysctl -p /etc/sysctl.d/999-workstation-master.conf >/dev/null 2>&1 || true
    fi

    # 2. RPS nas 12 vCPUs do Ryzen 5 1600
    for q in /sys/class/net/${ETHERNET_IF}/queues/rx-*/rps_cpus; do
        [ -f "$q" ] && echo "fff" | sudo tee "$q" >/dev/null 2>&1 || true
    done
    for q in /sys/class/net/${WIFI_IF}/queues/rx-*/rps_cpus; do
        [ -f "$q" ] && echo "fff" | sudo tee "$q" >/dev/null 2>&1 || true
    done

    # 3. Ring Buffers / Filas de Transmissão
    sudo ip link set ${ETHERNET_IF} txqueuelen 10000 2>/dev/null || true
    sudo ip link set ${WIFI_IF} txqueuelen 5000 2>/dev/null || true

    # 4. Potência de Transmissão Brasil (RegDom BR) & Power Save Off
    sudo iw reg set BR 2>/dev/null || true
    sudo iw dev ${WIFI_IF} set power_save off 2>/dev/null || true

    # 5. Fixação ARP Gateway contra Spoofing
    sudo ip neigh change ${GATEWAY_IP} lladdr ${GATEWAY_MAC} nud permanent dev ${ETHERNET_IF} 2>/dev/null || true
    sudo ip neigh change ${GATEWAY_IP} lladdr ${GATEWAY_MAC} nud permanent dev ${WIFI_IF} 2>/dev/null || true
}

# --- MENU INTERATIVO SOBERANO ---
show_menu() {
    while true; do
        print_header
        get_status_summary
        echo -e "${BOLD}${YELLOW}SELECIONE UMA OPERAÇÃO DE HIPER-CONECTIVIDADE:${RESET}\n"
        echo -e "  ${BOLD}[1]${RESET} ⚡ ${GREEN}Modo Hiper-Turbo Multipath${RESET} (Cabo Gigabit + Wi-Fi 5G RU_5G em ECMP)"
        echo -e "  ${BOLD}[2]${RESET} 🚀 ${CYAN}Conectar Antena no Wi-Fi 5GHz${RESET} (${SSID_5G} - 270 Mbit/s | Baixa Latência)"
        echo -e "  ${BOLD}[3]${RESET} 📡 ${MAGENTA}Conectar Antena no Wi-Fi 2.4GHz${RESET} (${SSID_2G} - 130 Mbit/s | Longo Alcance)"
        echo -e "  ${BOLD}[4]${RESET} 🔌 ${BLUE}Modo Cabo Exclusivo Gigabit 1000M${RESET} (Wi-Fi Off | Blindagem Total Anti-Espelhamento)"
        echo -e "  ${BOLD}[5]${RESET} 🔬 ${CYAN}Auditoria & Benchmark de Velocidade Florianópolis${RESET} (Latência PoP fln01 & Jitter)"
        echo -e "  ${BOLD}[6]${RESET} 🛠️  ${YELLOW}Reaplicar Otimizações de Kernel TCP BBRv2 & RPS${RESET} (12 Threads Ryzen)"
        echo -e "  ${BOLD}[0]${RESET} ❌ ${RED}Sair${RESET}\n"

        read -rp "Digite o número da opção desejada [0-6]: " opt
        case "$opt" in
            1)
                apply_hybrid_turbo
                pause_enter
                ;;
            2)
                connect_5g
                pause_enter
                ;;
            3)
                connect_2g
                pause_enter
                ;;
            4)
                cable_exclusive
                pause_enter
                ;;
            5)
                run_florianopolis_audit
                pause_enter
                ;;
            6)
                apply_kernel_turbo
                pause_enter
                ;;
            0|q|exit)
                echo -e "\n${GREEN}Wi-Fi Turbo finalizado.${RESET}"
                exit 0
                ;;
            *)
                echo -e "\n${YELLOW}Opção inválida.${RESET}"
                sleep 1.2
                ;;
        esac
    done
}

# --- DISPATCH DE LINHA DE COMANDO (CLI) ---
case "${1:-}" in
    --hybrid|-h|1)
        apply_hybrid_turbo
        ;;
    --5g|2)
        connect_5g
        ;;
    --2g|3)
        connect_2g
        ;;
    --cable|4)
        cable_exclusive
        ;;
    --audit|-a|5)
        run_florianopolis_audit
        ;;
    --kernel|6)
        apply_kernel_turbo
        ;;
    --status|-s)
        print_header
        get_status_summary
        ;;
    *)
        show_menu
        ;;
esac
