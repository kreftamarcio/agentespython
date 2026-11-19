#!/usr/bin/env bash
# ==============================================================================
# 🚀 CONECTOR E ACELERADOR TURBO ADB • MOTOROLA EDGE 60 NEO (ANDROID 16)
# Conecta automaticamente via USB ou Wi-Fi ADB e aplica compilacao AOT (-m speed)
# no ClickUp App, Brain MAX, Chrome e WebView, alem de desativar gargalos de bateria.
# ==============================================================================
set -euo pipefail

HUB_DIR="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"
PYTHON_BIN="$HUB_DIR/.venv/bin/python3"
SCRIPT_PY="$HUB_DIR/scripts/otimizar_clickup_mobile_foguete_nasa.py"
PHONE_IP="192.168.0.71"

echo "================================================================================"
echo "⚡ ACELERADOR FOGUETE NASA • MOTOROLA EDGE 60 NEO / CLICKUP BRAIN MAX"
echo "================================================================================"

# 1. Checa se o IP responde na rede Wi-Fi
echo -n "• Verificando presença do Motorola Edge 60 Neo na rede Wi-Fi ($PHONE_IP)... "
if ping -c 1 -W 1 "$PHONE_IP" >/dev/null 2>&1; then
    echo "✅ ONLINE (0% Packet Loss)"
else
    echo "⚠️ OFFLINE no IP $PHONE_IP. Verifique a conexão Wi-Fi do celular."
fi

# 2. Checa se já há dispositivo autorizado no ADB
CURRENT_DEV=$(adb devices -l | awk 'NR>1 && $2=="device" {print $1; exit}')
if [ -n "$CURRENT_DEV" ]; then
    echo "✅ Dispositivo detectado e autorizado: $CURRENT_DEV"
else
    echo ""
    echo "🔍 NENHUM DISPOSITIVO AUTORIZADO DETECTADO VIA ADB NO MOMENTO."
    echo "--------------------------------------------------------------------------------"
    echo "📱 Para conectar seu celular ao ADB em 30 segundos:"
    echo ""
    echo "OPÇÃO 1 (Via Cabo USB-C):"
    echo "  1. Plugue o cabo USB-C no PC e no celular."
    echo "  2. No celular, selecione 'Permitir depuração USB'."
    echo ""
    echo "OPÇÃO 2 (Via Wi-Fi sem cabo):"
    echo "  1. No celular: Configurações -> Sistema -> Opções do desenvolvedor -> Depuração por Wi-Fi."
    echo "  2. Ative o toggle 'Depuração por Wi-Fi'."
    echo "  3. Toque em 'Parear dispositivo com código de pareamento'."
    echo "  4. Digite a porta de pareamento e o código quando solicitado abaixo:"
    echo "--------------------------------------------------------------------------------"
    
    if [ -t 0 ]; then
        read -r -p "Deseja parear agora via Wi-Fi? (s/N): " RESP || RESP="n"
        if [[ "$RESP" =~ ^[sSyY]$ ]]; then
            read -r -p "Digite a PORTA de pareamento (ex: 39485): " PAIR_PORT
            read -r -p "Digite o CÓDIGO de 6 dígitos (ex: 123456): " PAIR_CODE
            echo "• Executando adb pair $PHONE_IP:$PAIR_PORT..."
            adb pair "$PHONE_IP:$PAIR_PORT" "$PAIR_CODE" || true
            read -r -p "Agora digite a PORTA de conexão normal (abaixo do IP no celular, ex: 41229): " CONN_PORT
            adb connect "$PHONE_IP:$CONN_PORT" || true
        fi
    fi
fi

# 3. Executa a otimização de velocidade extrema se online, ou diagnóstico se offline
echo ""
echo "🚀 INICIANDO OTIMIZADOR FOGUETE NASA..."
exec "$PYTHON_BIN" "$SCRIPT_PY" --dns-dot "$@"

