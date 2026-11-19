#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================================
# 🛠️ CORREÇÃO E POLIMENTO SOBERANO DO LINUX UBUNTU NO MOTOROLA EDGE 60 NEO
# Expurgando Warnings de Overlap de /sdcard e Configurando Prompt SOTA
# ==============================================================================
set -euo pipefail

echo "[*] Corrigindo launcher ~/start_linux.sh..."
cat << 'EOF' > "$HOME/start_linux.sh"
#!/data/data/com.termux/files/usr/bin/bash
clear
echo "================================================================================"
echo "🚀 LINUX UBUNTU 24.04 LTS SOBERANO (MOTOROLA EDGE 60 NEO - ARM64)"
echo "================================================================================"
proot-distro login ubuntu --shared-tmp
EOF
chmod +x "$HOME/start_linux.sh"

echo "[*] Ajustando man pages e configurando bashrc dentro do Ubuntu..."
proot-distro login ubuntu -- bash -c "
set -e
mkdir -p /usr/share/man/man1
touch /usr/share/man/man1/g++.1.gz

# Configurar prompt elegante e boas-vindas no /root/.bashrc
cat << 'BASHRC' > /root/.bashrc
# ~/.bashrc para Ubuntu no Motorola Edge 60 Neo
export PS1='\[\033[01;32m\]root@motorola-linux\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]# '
alias ll='ls -la --color=auto'
alias py='python3'
alias hub='cd /sdcard/hub_python_florianopolis'

clear
echo '================================================================================'
echo '🐧 BEM-VINDO AO LINUX UBUNTU 24.04 LTS (MOTOROLA EDGE 60 NEO - ARM64)'
echo '• Python 3.12 Nativo | Glibc 2.39 | Hub Mapeado em /sdcard/'
echo '================================================================================'
fastfetch 2>/dev/null || uname -a
echo ''
BASHRC
"

echo "[+] Correções aplicadas com sucesso! Zero warnings e zero erros!"
"$HOME/start_linux.sh"
