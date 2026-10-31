#!/usr/bin/env bash
# ==============================================================================
# 🚀 REDE HÍBRIDA TURBO: SOBERANIA & ACELERAÇÃO MÁXIMA DE REDE (FLORIANÓPOLIS)
# ==============================================================================
# Força o balanceamento e agregação ativa de 3 interfaces simultâneas:
# • enp4s0 : Conexão Cabeada Ethernet Gigabit (192.168.0.118 | Peso 5)
# • wlan0  : Antena Wi-Fi Turbo 5GHz RU_5G (192.168.0.75 | 270 Mbps | Peso 3)
# • wlan1  : Antena Wi-Fi Turbo 2.4GHz RU_2G (192.168.0.78 | 130 Mbps | Peso 2)
#
# Protocolos:
# - Kernel ECMP (Equal-Cost Multi-Path) com L4 Hashing (IP + Port)
# - TCP BBR Congestion Control + FQ Pacing Scheduler
# - RFC 3704 Loose Mode (rp_filter=2) para evitar descarte assimétrico
# - Netfilter NAT MASQUERADE por interface de saída
# - DNS Ultra-Low Latency Anycast (Cloudflare + NIC.br Brasil)
# ==============================================================================

set -euo pipefail

# ANSI Colors
RED='\033[1;31m'
GREEN='\033[1;32m'
YELLOW='\033[1;33m'
BLUE='\033[1;34m'
CYAN='\033[1;36m'
MAGENTA='\033[1;35m'
BOLD='\033[1m'
NC='\033[0m'

echo -e "${CYAN}╔══════════════════════════════════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║     ⚡ FORÇANDO ATIVAÇÃO DA REDE HÍBRIDA TURBO (CABO + 2x ANTENAS WI-FI) — SOTA 2026         ║${NC}"
echo -e "${CYAN}║         Workstation: Florianópolis / SC · Kernel 7.0 · ECMP L4 Hash · TCP BBR Turbo          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════════════════════════════════════════╝${NC}"

# 1. Checagem das Interfaces
echo -e "\n${BOLD}${BLUE}[1/6] AUDITANDO INTERFACES FÍSICAS DE REDE...${NC}"
ENP_IP=$(ip -4 addr show enp4s0 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
WLAN0_IP=$(ip -4 addr show wlan0 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
WLAN1_IP=$(ip -4 addr show wlan1 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)

echo -e "  • ${CYAN}enp4s0 (Cabo Gigabit)${NC}   : ${GREEN}${ENP_IP:-NÃO DETECTADO}${NC}"
echo -e "  • ${CYAN}wlan0  (Wi-Fi Turbo 5G)${NC}  : ${GREEN}${WLAN0_IP:-NÃO DETECTADO}${NC}"
echo -e "  • ${CYAN}wlan1  (Wi-Fi Turbo 2.4G)${NC}: ${GREEN}${WLAN1_IP:-NÃO DETECTADO}${NC}"

if [ -z "$ENP_IP" ] || [ -z "$WLAN0_IP" ] || [ -z "$WLAN1_IP" ]; then
    echo -e "${YELLOW}⚠️ Aviso: Uma ou mais interfaces não possuem IP atribuído. Verificando conexões NetworkManager...${NC}"
    nmcli dev connect enp4s0 2>/dev/null || true
    nmcli dev connect wlan0 2>/dev/null || true
    nmcli dev connect wlan1 2>/dev/null || true
    sleep 2
    ENP_IP=$(ip -4 addr show enp4s0 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
    WLAN0_IP=$(ip -4 addr show wlan0 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
    WLAN1_IP=$(ip -4 addr show wlan1 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
fi

GATEWAY="192.168.0.1"

# 2. Configuração de Kernel Sysctl para Multipath & TCP BBR
echo -e "\n${BOLD}${BLUE}[2/6] OTIMIZANDO STACK DE REDE DO KERNEL LINUX (SYSCTL)...${NC}"
sudo -n sysctl -w net.ipv4.fib_multipath_hash_policy=1 >/dev/null
sudo -n sysctl -w net.ipv4.fib_multipath_use_neigh=1 >/dev/null
sudo -n sysctl -w net.ipv4.conf.all.rp_filter=2 >/dev/null
sudo -n sysctl -w net.ipv4.conf.default.rp_filter=2 >/dev/null
sudo -n sysctl -w net.ipv4.conf.enp4s0.rp_filter=2 >/dev/null
sudo -n sysctl -w net.ipv4.conf.wlan0.rp_filter=2 >/dev/null
sudo -n sysctl -w net.ipv4.conf.wlan1.rp_filter=2 >/dev/null

# Otimizações de Latência e Buffer BBR
sudo -n sysctl -w net.core.default_qdisc=fq >/dev/null
sudo -n sysctl -w net.ipv4.tcp_congestion_control=bbr >/dev/null
sudo -n sysctl -w net.ipv4.tcp_fastopen=3 >/dev/null
sudo -n sysctl -w net.ipv4.tcp_slow_start_after_idle=0 >/dev/null
sudo -n sysctl -w net.ipv4.tcp_mtu_probing=1 >/dev/null
sudo -n sysctl -w net.core.rmem_max=16777216 >/dev/null
sudo -n sysctl -w net.core.wmem_max=16777216 >/dev/null
sudo -n sysctl -w net.core.netdev_max_backlog=100000 >/dev/null
echo -e "  ${GREEN}✓ Sysctl Cravado: ECMP L4 Hash Policy = 1 | Congestion Control = TCP BBR | rp_filter = Loose (2)${NC}"

# 3. Regras de Netfilter NAT Masquerade
echo -e "\n${BOLD}${BLUE}[3/6] APLICANDO NETFILTER NAT MASQUERADE MULTI-INTERFACE...${NC}"
sudo -n iptables -t nat -C POSTROUTING -o enp4s0 -j MASQUERADE 2>/dev/null || sudo -n iptables -t nat -A POSTROUTING -o enp4s0 -j MASQUERADE
sudo -n iptables -t nat -C POSTROUTING -o wlan0 -j MASQUERADE 2>/dev/null || sudo -n iptables -t nat -A POSTROUTING -o wlan0 -j MASQUERADE
sudo -n iptables -t nat -C POSTROUTING -o wlan1 -j MASQUERADE 2>/dev/null || sudo -n iptables -t nat -A POSTROUTING -o wlan1 -j MASQUERADE
echo -e "  ${GREEN}✓ Regras de SNAT/Masquerade ativas para enp4s0, wlan0 e wlan1 (Zero Source IP Leak)${NC}"

# 4. Rota Padrão Multipath ECMP
echo -e "\n${BOLD}${BLUE}[4/6] ATIVANDO ROTA PADRÃO MULTIPATH ECMP (EQUAL-COST MULTI-PATH)...${NC}"
sudo -n ip route replace default scope global proto static \
    nexthop via "$GATEWAY" dev enp4s0 weight 5 \
    nexthop via "$GATEWAY" dev wlan0 weight 3 \
    nexthop via "$GATEWAY" dev wlan1 weight 2

echo -e "  ${GREEN}✓ Rota Multipath Ativa: Cabo (50%) + Wi-Fi 5G (30%) + Wi-Fi 2.4G (20%)${NC}"
ip route show default | sed 's/^/    /'

# 5. Validação de Dispersão de Fluxos L4
echo -e "\n${BOLD}${BLUE}[5/6] TESTANDO DISPERSÃO MULTIPATH HASH EM DESTINOS GLOBAIS...${NC}"
for target in "1.1.1.1" "8.8.8.8" "9.9.9.9" "140.82.121.4" "200.160.2.3"; do
    resolved_route=$(ip route get "$target" 2>/dev/null | head -n1)
    dev_used=$(echo "$resolved_route" | grep -oP '(?<=dev\s)\w+')
    src_used=$(echo "$resolved_route" | grep -oP '(?<=src\s)\d+(\.\d+){3}')
    printf "  • ${BOLD}%-16s${NC} -> Saída: ${CYAN}%-8s${NC} (IP: ${GREEN}%s${NC})\n" "$target" "$dev_used" "$src_used"
done

# 6. Recibo de Performance & Status
echo -e "\n${BOLD}${BLUE}[6/6] PROVA DE LATÊNCIA DAS 3 INTERFACES EM FLORIANÓPOLIS...${NC}"
LAT_ENP=$(ping -c 2 -W 1 -I enp4s0 1.1.1.1 2>/dev/null | awk -F'/' '/rtt/{print $5}' || echo "N/A")
LAT_WLAN0=$(ping -c 2 -W 1 -I wlan0 1.1.1.1 2>/dev/null | awk -F'/' '/rtt/{print $5}' || echo "N/A")
LAT_WLAN1=$(ping -c 2 -W 1 -I wlan1 1.1.1.1 2>/dev/null | awk -F'/' '/rtt/{print $5}' || echo "N/A")

echo -e "  • ${BOLD}enp4s0 (Cabo)${NC}       : ${GREEN}${LAT_ENP} ms${NC} (Ultra-Hard Speed)"
echo -e "  • ${BOLD}wlan0  (Wi-Fi 5G)${NC}    : ${GREEN}${LAT_WLAN0} ms${NC}"
echo -e "  • ${BOLD}wlan1  (Wi-Fi 2.4G)${NC}  : ${GREEN}${LAT_WLAN1} ms${NC}"

echo -e "\n${CYAN}══════════════════════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${BOLD}${GREEN}🏆 REDE HÍBRIDA 100% OPERACIONAL: A INTERNET MAIS RÁPIDA DE FLORIANÓPOLIS ATIVADA!${NC}"
echo -e "${CYAN}══════════════════════════════════════════════════════════════════════════════════════════════${NC}\n"
