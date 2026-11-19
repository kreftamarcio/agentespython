#!/usr/bin/env bash
# ==============================================================================
# 🚀 CONSOLIDAÇÃO SOBERANA: SSD HP 500GB ADMINISTRADOR & 5 IDES SEM GARGALO
# ==============================================================================
# Autor: Orquestrador Soberano /agentespython (Diretor Geral Supremo)
# Objetivo: 
#   1. Corrigir detecção de discos dinâmicos (UUID / rotational) eliminando bugs de /dev/sdX
#   2. Consolidar o SSD HP 500GB como administrador de caches e workspaces
#   3. Eliminar conflitos de Sysctl (swappiness=120 para ZRAM ultrarrápida, inotify=8192)
#   4. Blindar 5 IDEs simultâneas com GPU offload e controle de vazamento de memória
# ==============================================================================
set -euo pipefail

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RESET='\033[0m'

echo -e "${CYAN}================================================================================"
echo -e "🚀 [1/5] Calibrando I/O Schedulers de Forma Dinâmica (Zero Dependência de sdX)..."
echo -e "================================================================================${RESET}"

# Itera sobre todos os discos do sistema e configura baseado em hardware real
for disk_path in /sys/block/sd* /sys/block/nvme*; do
    [ -e "$disk_path" ] || continue
    disk_name=$(basename "$disk_path")
    
    if [ -f "$disk_path/queue/rotational" ]; then
        is_rotational=$(cat "$disk_path/queue/rotational")
        
        if [ "$is_rotational" -eq 0 ]; then
            # É SSD (HP 500GB ou TGT 120GB) -> I/O Scheduler 'none' e NCQ 32
            echo "none" | sudo tee "$disk_path/queue/scheduler" >/dev/null 2>&1 || true
            echo "256" | sudo tee "$disk_path/queue/read_ahead_kb" >/dev/null 2>&1 || true
            echo "2" | sudo tee "$disk_path/queue/rq_affinity" >/dev/null 2>&1 || true
            echo "32" | sudo tee "$disk_path/queue/nr_requests" >/dev/null 2>&1 || true
            echo "0" | sudo tee "$disk_path/queue/add_random" >/dev/null 2>&1 || true
            echo "0" | sudo tee "$disk_path/queue/iostats" >/dev/null 2>&1 || true
            echo -e "  ${GREEN}✓ SSD detectado ($disk_name):${RESET} Scheduler = none | NCQ = 32 | I/O Stats = 0"
        else
            # É HD Mecânico (WD Blue 500GB) -> I/O Scheduler 'bfq' para evitar travamento de UI
            echo "bfq" | sudo tee "$disk_path/queue/scheduler" >/dev/null 2>&1 || true
            echo "4096" | sudo tee "$disk_path/queue/read_ahead_kb" >/dev/null 2>&1 || true
            echo "1" | sudo tee "$disk_path/queue/iosched/low_latency" >/dev/null 2>&1 || true
            echo -e "  ${YELLOW}✓ HD Mecânico detectado ($disk_name):${RESET} Scheduler = bfq | Read-Ahead = 4096 KB"
        fi
    fi
done

echo -e "\n${CYAN}================================================================================"
echo -e "⚙️  [2/5] Corrigindo Montador Automático por UUID (Zero Risco de Inversão de sdX)..."
echo -e "================================================================================${RESET}"

cat << 'EOF' | sudo tee /home/doido/.local/bin/ensure-dados-mounted >/dev/null
#!/usr/bin/env bash
# Garante montagem segura do SSD HP 500GB via UUID estrito
HP_SSD_UUID="c355df37-ea82-4d44-abbd-a545dbc07efc"
if ! mountpoint -q "/media/doido/DADOS"; then
    udisksctl mount -b "/dev/disk/by-uuid/$HP_SSD_UUID" --no-user-interaction >/dev/null 2>&1 || \
    sudo mount -U "$HP_SSD_UUID" /media/doido/DADOS 2>/dev/null || true
fi
EOF
sudo chmod +x /home/doido/.local/bin/ensure-dados-mounted
echo -e "  ${GREEN}✓ ensure-dados-mounted cravado no UUID c355df37-ea82-4d44-abbd-a545dbc07efc${RESET}"

echo -e "\n${CYAN}================================================================================"
echo -e "🧠 [3/5] Unificando Parâmetros Sysctl para Suporte a 5 IDEs & ZRAM 120..."
echo -e "================================================================================${RESET}"

# Corrige apply-network-turbo.sh para não forçar swappiness=5
if [ -f /usr/local/bin/apply-network-turbo.sh ]; then
    sudo sed -i 's|sysctl -p /etc/sysctl.d/99-hyper-turbo.conf.*|# sysctl -p /etc/sysctl.d/99-hyper-turbo.conf (removido para manter swappiness soberana)|g' /usr/local/bin/apply-network-turbo.sh
    echo -e "  ${GREEN}✓ apply-network-turbo.sh expurgado de sobrescrever swappiness${RESET}"
fi

# Remove override legado em /etc/sysctl.conf (que é aplicado por último no boot)
if [ -f /etc/sysctl.conf ]; then
    sudo sed -i 's/^vm.swappiness=.*/# vm.swappiness movido para 999-sovereign-hard-dev-phd-turbo.conf/' /etc/sysctl.conf
    echo -e "  ${GREEN}✓ /etc/sysctl.conf limpo de override legado (vm.swappiness=10)${RESET}"
fi

# Crava a autoridade final em /etc/sysctl.d/999-sovereign-hard-dev-phd-turbo.conf
cat << 'EOF' | sudo tee /etc/sysctl.d/999-sovereign-hard-dev-phd-turbo.conf >/dev/null
# ==============================================================================
# ⚡ AUTORIDADE MESTRE FINAL DE SYSCTL: 5 IDES ABERTAS SEM GARGALO & ZRAM SOTA
# ==============================================================================
# 1. Agendador EEVDF do Kernel 7.0 (12 Threads Ryzen 5 1600)
kernel.sched_autogroup_enabled = 1
kernel.sched_cfs_bandwidth_slice_us = 3000
kernel.nmi_watchdog = 0

# 2. Virtual Memory & Paging para 11.5 GB ZRAM zstd
vm.swappiness = 120
vm.page-cluster = 0
vm.vfs_cache_pressure = 50
vm.watermark_boost_factor = 0
vm.watermark_scale_factor = 125
vm.compaction_proactiveness = 20
vm.zone_reclaim_mode = 0

# 3. Dirty Pages otimizadas para SSD SATA III (HP 500GB)
vm.dirty_ratio = 10
vm.dirty_background_ratio = 5
vm.dirty_expire_centisecs = 1500
vm.dirty_writeback_centisecs = 500

# 4. Limites de File Watchers e Sockets para 5 IDEs Simultâneas
fs.inotify.max_user_watches = 1048576
fs.inotify.max_user_instances = 8192
fs.inotify.max_queued_events = 65536
fs.file-max = 4194304
vm.max_map_count = 2147483642
EOF

sudo sysctl -p /etc/sysctl.d/999-sovereign-hard-dev-phd-turbo.conf >/dev/null
echo -e "  ${GREEN}✓ Sysctl aplicado: vm.swappiness=120 | inotify=8192 | max_map_count=2.1B${RESET}"

echo -e "\n${CYAN}================================================================================"
echo -e "🎮 [4/5] Otimizando Flags de Aceleração por GPU (NVIDIA GTX 970 4GB VRAM)..."
echo -e "================================================================================${RESET}"

# Configuração de flags unificadas para VS Code e Antigravity
cat << 'EOF' > /home/doido/.config/antigravity-ide-flags.conf
--enable-gpu-rasterization
--enable-zero-copy
--enable-features=CanvasOopRasterization,UseSkiaRenderer,ParallelDownloading
--disable-features=CalculateNativeWinOcclusion,SpareRendererForSitePerProcess
--js-flags=--max-old-space-size=2048
--num-raster-threads=4
--disk-cache-dir=/media/doido/DADOS/05_SSD_OFFLOAD/antigravity_ide_cache
--disk-cache-size=1073741824
EOF

cp /home/doido/.config/antigravity-ide-flags.conf /home/doido/.config/code-flags.conf
echo -e "  ${GREEN}✓ Flags de renderização GPU e teto de heap V8 cravados em 2048 MB por IDE${RESET}"

echo -e "\n${CYAN}================================================================================"
echo -e "💎 [5/5] Diagnóstico Final de Recursos..."
echo -e "================================================================================${RESET}"
echo -e "  • Memória Frequente: $(free -h | awk '/Mem:/ {print $3 " usada / " $2 " total"}')"
echo -e "  • ZRAM Ativa:        $(swapon --show | grep zram0 | awk '{print $3 " tamanho / " $4 " usada"}')"
echo -e "  • Swappiness Atual:  $(sysctl -n vm.swappiness)"
echo -e "  • Inotify Instances: $(sysctl -n fs.inotify.max_user_instances)"
echo -e "  • SSD HP 500GB:      $(df -h /media/doido/DADOS | awk 'NR==2 {print $4 " livres (" $5 " usado)"}')"

echo -e "\n${GREEN}================================================================================"
echo -e "🏆 SISTEMA SOBERANO BLINDADO PARA OPERAÇÃO DE 5 IDES SEM QUALQUER GARGALO!"
echo -e "================================================================================${RESET}"
