#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================================
# 👑 DEPLOYMENT SOBERANO DE LINUX UBUNTU 24.04 LTS NO MOTOROLA EDGE 60 NEO
# Arquitetura SOTA: PRoot-Distro sobre Kernel Linux 6.1.157 aarch64
# Hub de IA Florianópolis - Vale do Silício Brasileiro
# ==============================================================================
set -euo pipefail

echo "================================================================================"
echo "🐧 INICIANDO INSTALAÇÃO DO LINUX UBUNTU NO MOTOROLA EDGE 60 NEO (ARM64)"
echo "================================================================================"

# 1. Atualização e instalação do proot-distro e repositório X11
echo "[*] Passo 1: Instalando proot-distro, x11-repo e utilitários de silício..."
pkg update -y
pkg install -y proot proot-distro x11-repo pulseaudio wget curl tar

# 2. Instalação da Distribuição Ubuntu 24.04 LTS
echo "[*] Passo 2: Baixando e instalando imagem do Ubuntu 24.04 LTS (Noble Numbat)..."
if proot-distro list | grep -q "ubuntu.*installed"; then
    echo "[+] Ubuntu já se encontra instalado no sistema!"
else
    proot-distro install ubuntu
    echo "[+] Imagem do Ubuntu instalada com sucesso!"
fi

# 3. Configuração do Script de Inicialização Rápida no Termux
LAUNCHER="$HOME/start_linux.sh"
cat << 'EOF' > "$LAUNCHER"
#!/data/data/com.termux/files/usr/bin/bash
clear
echo "================================================================================"
echo "🚀 LINUX UBUNTU SOBERANO (MOTOROLA EDGE 60 NEO - ARM64)"
echo "================================================================================"
proot-distro login ubuntu --shared-tmp
EOF
chmod +x "$LAUNCHER"

# 4. Provisionamento Interno do Ubuntu (Python 3.12, Compiladores, IA)
echo "[*] Passo 3: Provisionando pacotes científicos e Python dentro do Ubuntu..."
proot-distro login ubuntu -- bash -c "
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-dev \
    python3-venv \
    build-essential \
    git \
    curl \
    ca-certificates \
    libssl-dev \
    libffi-dev \
    htop \
    fastfetch

echo '========================================================================'
echo '✅ LINUX UBUNTU 24.04 LTS CONFIGURADO COM SUCESSO NO MOTOROLA!'
echo '• Execute: ~/start_linux.sh para entrar no terminal do Ubuntu como root'
echo '========================================================================'
"

echo "================================================================================"
echo "🎉 DEPLOY CONCLUÍDO COM 100% DE SUCESSO! LINUX ATIVO NO MOTOROLA EDGE 60 NEO!"
echo "================================================================================"
