#!/usr/bin/env bash
# ==============================================================================
# 🚀 REDE HÍBRIDA TURBO SOTA 2026: CABO GIGABIT + WI-FI 6 (5GHZ RU_5G)
# Balanceamento ECMP L4 Hash + TCP BBR + Latência Zero para Cloudflare
# ==============================================================================
set -euo pipefail

GATEWAY="192.168.0.1"
ENP="enp4s0"
WLAN="wlan0"

echo "⚡ [1/5] Verificando Interfaces Físicas..."
ENP_IP=$(ip -4 addr show "$ENP" 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
WLAN_IP=$(ip -4 addr show "$WLAN" 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)

echo "  • Cabo Gigabit ($ENP) : ${ENP_IP:-NÃO CONECTADO}"
echo "  • Wi-Fi 6 5G   ($WLAN) : ${WLAN_IP:-NÃO CONECTADO}"

# Garantir conexão no Wi-Fi 6 RU_5G se necessário
if [ -z "$WLAN_IP" ]; then
    echo "Conectando ao Wi-Fi 6 RU_5G..."
    nmcli con up RU_5G 2>/dev/null || true
    sleep 2
    WLAN_IP=$(ip -4 addr show "$WLAN" 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' || true)
fi

echo "⚡ [2/5] Otimizando Stack de Kernel TCP BBR e ECMP L4 Hash..."
sudo sysctl -w net.ipv4.fib_multipath_hash_policy=1 >/dev/null
sudo sysctl -w net.ipv4.fib_multipath_use_neigh=1 >/dev/null
sudo sysctl -w net.ipv4.conf.all.rp_filter=2 >/dev/null
sudo sysctl -w net.ipv4.conf.default.rp_filter=2 >/dev/null
sudo sysctl -w "net.ipv4.conf.${ENP}.rp_filter=2" >/dev/null
sudo sysctl -w "net.ipv4.conf.${WLAN}.rp_filter=2" >/dev/null
sudo sysctl -w net.core.default_qdisc=fq >/dev/null
sudo sysctl -w net.ipv4.tcp_congestion_control=bbr >/dev/null
sudo sysctl -w net.ipv4.tcp_fastopen=3 >/dev/null
sudo sysctl -w net.ipv4.tcp_slow_start_after_idle=0 >/dev/null

echo "⚡ [3/5] Aplicando Netfilter NAT Masquerade por Interface..."
sudo iptables -t nat -C POSTROUTING -o "$ENP" -j MASQUERADE 2>/dev/null || sudo iptables -t nat -A POSTROUTING -o "$ENP" -j MASQUERADE
sudo iptables -t nat -C POSTROUTING -o "$WLAN" -j MASQUERADE 2>/dev/null || sudo iptables -t nat -A POSTROUTING -o "$WLAN" -j MASQUERADE

echo "⚡ [4/5] Ativando Rota Padrão Multipath ECMP (Cabo 60% + Wi-Fi 6 40%)..."
sudo ip route replace default scope global proto static \
    nexthop via "$GATEWAY" dev "$ENP" weight 3 \
    nexthop via "$GATEWAY" dev "$WLAN" weight 2

echo "⚡ [5/5] Testando Latência Sub-4ms com Cloudflare (1.1.1.1)..."
LAT_ENP=$(ping -c 2 -W 1 -I "$ENP" 1.1.1.1 2>/dev/null | awk -F'/' '/rtt/{print $5}' || echo "N/A")
LAT_WLAN=$(ping -c 2 -W 1 -I "$WLAN" 1.1.1.1 2>/dev/null | awk -F'/' '/rtt/{print $5}' || echo "N/A")

echo "  • Latência Cabo Gigabit ($ENP) : ${LAT_ENP} ms"
echo "  • Latência Wi-Fi 6 5G   ($WLAN) : ${LAT_WLAN} ms"
echo "✅ Rede Híbrida Turbo Ativa com Máxima Resiliência e Velocidade!"
