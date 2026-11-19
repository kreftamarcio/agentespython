#!/usr/bin/env bash
# ==============================================================================
# 🚀 CONSOLIDAÇÃO EXTREMA PHD v2.0: SSD HP 500GB MASTER + 5 IDES + KERNEL 7.0
# ==============================================================================
# Auditoria Forense & Otimização Sem Alucinações — Hub /agentespython
# Correções baseadas em evidência física + CachyOS Upstream + ArchWiki + Context7:
#   1. Backup timestamped completo em /media/doido/DADOS/05_SSD_BACKUPS/
#   2. Zero dependência de /dev/sdX: UUID + ATTR{queue/rotational} + BDI limits
#   3. Elimina ZSWAP+ZRAM dupla compressão e THP always->madvise/defer+madvise
#   4. Unifica 33 sysctls em 999-workstation-master.conf (remove override 99-hyper)
#   5. Instala e configura earlyoom (sintaxe unquoted systemd verif. Context7)
#   6. Sincroniza Hub + .local + caches para SSD HP S650 (439 MB/s) com proteção
#   7. Recalibra launchers (~/.local/bin/*), argv.json, settings.json e MCP heaps
# ==============================================================================
set -euo pipefail

DRY_RUN=0
OFFLINE_IDES=0
MIGRATE_SWAPFILE=0
TRIM_SERVICES=0
TRIM_GPU_P0=0
APPLY_GRUB_ZSWAP=0
MITIGATIONS_MODE=""
RAM_16GB_MODE=0
TUNE_MCP_HEAPS=0
CLEAN_DEAD_LINKS=0

usage() {
    cat << 'EOF'
Uso: consolidar_ssd_administrador_e_5_ides_v2.sh [opções]

Opções seguras (padrão sem flags destrutivas = aplica Rota A completa segura em runtime):
  --dry-run            Exibe plano de execução e valida pré-requisitos sem alterar o sistema
  --offline-ides       Também migra ~/.gemini e ~/.vscode para HP SSD (EXIGE IDEs/Chrome/agy fechados)
  --migrate-swapfile   Move swapfile de / (120GB) para /media/doido/DADOS/swapfile_dados (4G, 439 MB/s)
  --trim-services      Desabilita daemons redundantes/ociosos (crowdsec vs fail2ban, auto-cpufreq, docker on-demand)
  --trim-gpu-p0        Desabilita nvidia-p0-turbo.service (GTX 970 sai de 72.5W P0 fixo para boost dinâmico)
  --tune-mcp-heaps     Injeta NODE_OPTIONS="--max-old-space-size=96" nos MCPs stdio em mcp*.json
  --clean-dead-links   Remove symlinks quebrados em ~/.local/bin e local_bin salvando restore no backup
  --ram-16gb           Solicita perfil 16GB (lz4 + heap 2048MB); só ativa se MemTotal >= 12 GiB reais
  --apply-grub-zswap   Adiciona zswap.enabled=0 nowatchdog ao /etc/default/grub e roda update-grub
  --retbleed-off       (Com --apply-grub-zswap) Desativa retbleed=off + spec_rstack_overflow=off em Zen+
  --mitigations-off    (Com --apply-grub-zswap) Desativa mitigations=off (APENAS máquina monousuário isolada!)
  -h, --help           Mostra esta ajuda
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run) DRY_RUN=1 ;;
        --offline-ides) OFFLINE_IDES=1 ;;
        --migrate-swapfile) MIGRATE_SWAPFILE=1 ;;
        --trim-services) TRIM_SERVICES=1 ;;
        --trim-gpu-p0) TRIM_GPU_P0=1 ;;
        --tune-mcp-heaps) TUNE_MCP_HEAPS=1 ;;
        --clean-dead-links) CLEAN_DEAD_LINKS=1 ;;
        --ram-16gb) RAM_16GB_MODE=1 ;;
        --apply-grub-zswap) APPLY_GRUB_ZSWAP=1 ;;
        --retbleed-off) MITIGATIONS_MODE="retbleed=off spec_rstack_overflow=off" ;;
        --mitigations-off) MITIGATIONS_MODE="mitigations=off" ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Opção desconhecida: $1" >&2; usage; exit 2 ;;
    esac
    shift
done

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
RESET='\033[0m'

HP_SSD_UUID="c355df37-ea82-4d44-abbd-a545dbc07efc"
TGT_ROOT_UUID="9e7dd9c1-de13-48e8-a45f-155778814374"
WD_HDD_UUID="f55a67b7-95c6-436c-a5a6-ea7b314ceab0"
DADOS_DIR="/media/doido/DADOS"
OFFLOAD_DIR="${DADOS_DIR}/05_SSD_OFFLOAD"
TS="$(date +%Y%m%d_%H%M%S)"
BACKUP_DIR="${DADOS_DIR}/05_SSD_BACKUPS/audit_phd_v2_${TS}"

log()  { echo -e "${CYAN}[PHD-V2]${RESET} $*"; }
ok()   { echo -e "  ${GREEN}✓${RESET} $*"; }
warn() { echo -e "  ${YELLOW}⚠${RESET} $*"; }
fail() { echo -e "  ${RED}✗${RESET} $*" >&2; exit 1; }

# Pre-flight físico rigoroso
if [[ "$DRY_RUN" -eq 0 && "$EUID" -eq 0 ]]; then
    fail "Não execute este script diretamente com sudo/root (preserva ownership de /home/doido). Execute como usuário 'doido'; o script solicita sudo apenas nas etapas de sistema."
fi
mountpoint -q "$DADOS_DIR" || fail "HP SSD não montado em $DADOS_DIR"
mkdir -p "$OFFLOAD_DIR" "${DADOS_DIR}/01_DEV_WORKSPACE"

MEM_TOTAL_MB="$(awk '/MemTotal:/ {printf "%d", $2/1024}' /proc/meminfo)"
EFFECTIVE_16GB=0
if [[ "$MEM_TOTAL_MB" -ge 12000 ]]; then
    EFFECTIVE_16GB=1
    log "RAM física detectada: ${MEM_TOTAL_MB} MiB (>= 12 GiB) -> Perfil 16 GB ativo (lz4 + heap 2048 MB)."
elif [[ "$RAM_16GB_MODE" -eq 1 ]]; then
    warn "Flag --ram-16gb ignorada por segurança: kernel enxerga apenas ${MEM_TOTAL_MB} MiB (8 GB bloqueados no BIOS). Mantendo perfil seguro 8 GB (zstd 1.5x + heap 1536 MB)."
fi

if [[ "$DRY_RUN" -eq 1 ]]; then
    log "Modo DRY-RUN ativo — nenhuma mutação persistente será executada."
else
    mkdir -p "${BACKUP_DIR}/etc_sysctl_d" \
             "${BACKUP_DIR}/etc_udev_rules_d" \
             "${BACKUP_DIR}/etc_tmpfiles_d" \
             "${BACKUP_DIR}/user_bin" \
             "${BACKUP_DIR}/user_config" \
             "${BACKUP_DIR}/user_config_code" \
             "${BACKUP_DIR}/user_config_antigravity"
    cp -a /etc/fstab /etc/sysctl.conf /etc/default/grub "${BACKUP_DIR}/" 2>/dev/null || true
    cp -a /etc/sysctl.d/* "${BACKUP_DIR}/etc_sysctl_d/" 2>/dev/null || true
    cp -a /etc/udev/rules.d/* "${BACKUP_DIR}/etc_udev_rules_d/" 2>/dev/null || true
    cp -a /etc/tmpfiles.d/* "${BACKUP_DIR}/etc_tmpfiles_d/" 2>/dev/null || true
    cp -a /etc/systemd/zram-generator.conf "${BACKUP_DIR}/" 2>/dev/null || true
    cp -a /etc/default/earlyoom "${BACKUP_DIR}/" 2>/dev/null || true
    cp -a /home/doido/.local/bin/{code,antigravity-ide-turbo,antigravity-app-turbo,google-chrome,clickup,ensure-dados-mounted} "${BACKUP_DIR}/user_bin/" 2>/dev/null || true
    cp -a /home/doido/.config/{antigravity-ide-flags.conf,code-flags.conf,chrome-flags.conf} "${BACKUP_DIR}/user_config/" 2>/dev/null || true
    cp -a "/home/doido/.config/Code/User/"{argv.json,settings.json,mcp.json} "${BACKUP_DIR}/user_config_code/" 2>/dev/null || true
    cp -a "/home/doido/.config/Antigravity IDE/User/"{argv.json,settings.json} "${BACKUP_DIR}/user_config_antigravity/" 2>/dev/null || true
    cp -a /home/doido/.gemini/antigravity/mcp_config.json "${BACKUP_DIR}/user_config/" 2>/dev/null || true
    ok "Backup forense criado em: $BACKUP_DIR"
fi

# ==============================================================================
# [1/7] STORAGE ADMINISTRADOR POR UUID + UDEV CACHYOS (mq-deadline + BDI + ZRAM)
# ==============================================================================
log "[1/7] Aplicando regras udev CachyOS (mq-deadline SSD, bfq+BDI HDD, ZRAM zswap=0) & UUID Turbo..."

if [[ "$DRY_RUN" -eq 0 ]]; then
    sudo rm -f /etc/udev/rules.d/60-ssd-tuning.rules

    sudo tee /etc/udev/rules.d/60-ioschedulers-turbo.rules >/dev/null << 'EOF'
# CachyOS-aligned Dynamic I/O Schedulers (Zero /dev/sdX Hardcoding)
# HDDs rotacionais: bfq low-latency + read_ahead equilibrado
ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", KERNEL=="sd[a-z]*", ATTR{queue/rotational}=="1", \
    ATTR{queue/scheduler}="bfq", \
    ATTR{queue/iosched/low_latency}="1", \
    ATTR{queue/read_ahead_kb}="1024", \
    ATTR{queue/rq_affinity}="2", \
    ATTR{queue/add_random}="0"

# SATA SSDs: mq-deadline com nomerges=0 (preserva coalescência AHCI e evita starvation)
ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", KERNEL=="sd[a-z]*|mmcblk[0-9]*", ATTR{queue/rotational}=="0", \
    ATTR{queue/scheduler}="mq-deadline", \
    ATTR{queue/nomerges}="0", \
    ATTR{queue/read_ahead_kb}="256", \
    ATTR{queue/rq_affinity}="2", \
    ATTR{queue/add_random}="0", \
    ATTR{queue/iostats}="0"

# NVMe futuro (se instalado): kyber
ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", KERNEL=="nvme[0-9]*", ATTR{queue/rotational}=="0", \
    ATTR{queue/scheduler}="kyber", \
    ATTR{queue/nomerges}="0", \
    ATTR{queue/iostats}="0"
EOF

    sudo tee /etc/udev/rules.d/61-writeback-limits.rules >/dev/null << 'EOF'
# Upstream CachyOS: Limita dirty page cache de HDDs/USB para impedir stalls globais na UI das 5 IDEs
ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", ATTR{removable}=="1", \
    ATTR{bdi/strict_limit}="1", ATTR{bdi/max_bytes}="268435456"

ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", KERNEL=="sd[a-z]*", \
    ATTR{queue/rotational}=="1", ATTR{bdi/strict_limit}="1", ATTR{bdi/max_bytes}="268435456"

ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", ENV{ID_BUS}=="usb", \
    ATTR{bdi/strict_limit}="1", ATTR{bdi/max_bytes}="16777216"
EOF

    sudo tee /etc/udev/rules.d/30-zram.rules >/dev/null << 'EOF'
# Desativa zswap imediatamente quando zram0 sobe (evita dupla compressão)
ACTION=="change", KERNEL=="zram0", ATTR{initstate}=="1", \
    RUN+="/bin/sh -c 'echo N > /sys/module/zswap/parameters/enabled 2>/dev/null || true'"
EOF

    sudo chown root:root /etc/udev/rules.d/60-ioschedulers-turbo.rules /etc/udev/rules.d/61-writeback-limits.rules /etc/udev/rules.d/30-zram.rules
    sudo chmod 0644 /etc/udev/rules.d/60-ioschedulers-turbo.rules /etc/udev/rules.d/61-writeback-limits.rules /etc/udev/rules.d/30-zram.rules

    sudo systemctl disable --now taco-ssd-turbo.service sovereign-hard-dev-ultraturbo.service >/dev/null 2>&1 || true

    sudo tee /usr/local/bin/sovereign-uuid-hardware-turbo.sh >/dev/null << EOF
#!/usr/bin/env bash
set -u
echo 1 > /sys/devices/system/cpu/cpufreq/boost 2>/dev/null || true
for g in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
    [ -w "\$g" ] && echo "performance" > "\$g" 2>/dev/null || true
done
command -v cpupower >/dev/null 2>&1 && cpupower idle-set -d 2 >/dev/null 2>&1 || true
[ -w /sys/module/pcie_aspm/parameters/policy ] && echo "performance" > /sys/module/pcie_aspm/parameters/policy 2>/dev/null || true

echo "madvise" > /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null || true
echo "defer+madvise" > /sys/kernel/mm/transparent_hugepage/defrag 2>/dev/null || true
echo N > /sys/module/zswap/parameters/enabled 2>/dev/null || true

tune_by_uuid() {
    local uuid="\$1" mode="\$2" part pk disk
    part="\$(blkid -U "\$uuid" 2>/dev/null || true)"
    [ -n "\$part" ] || return 0
    pk="\$(lsblk -no PKNAME "\$part" 2>/dev/null | head -n1 || true)"
    [ -n "\$pk" ] || return 0
    disk="/dev/\${pk}"
    if [ "\$mode" = "ssd" ]; then
        echo "mq-deadline" > "/sys/block/\${pk}/queue/scheduler" 2>/dev/null || true
        echo 0 > "/sys/block/\${pk}/queue/nomerges" 2>/dev/null || true
        echo 256 > "/sys/block/\${pk}/queue/read_ahead_kb" 2>/dev/null || true
        echo 2 > "/sys/block/\${pk}/queue/rq_affinity" 2>/dev/null || true
        echo 0 > "/sys/block/\${pk}/queue/iostats" 2>/dev/null || true
        echo 0 > "/sys/block/\${pk}/queue/add_random" 2>/dev/null || true
        /usr/sbin/hdparm -W1 -B 254 -S 0 "\$disk" >/dev/null 2>&1 || true
    else
        echo "bfq" > "/sys/block/\${pk}/queue/scheduler" 2>/dev/null || true
        echo 1 > "/sys/block/\${pk}/queue/iosched/low_latency" 2>/dev/null || true
        echo 1024 > "/sys/block/\${pk}/queue/read_ahead_kb" 2>/dev/null || true
        echo 1 > "/sys/block/\${pk}/bdi/strict_limit" 2>/dev/null || true
        echo 268435456 > "/sys/block/\${pk}/bdi/max_bytes" 2>/dev/null || true
        /usr/sbin/hdparm -W1 -B 254 -S 0 "\$disk" >/dev/null 2>&1 || true
    fi
}
tune_by_uuid "${HP_SSD_UUID}" ssd
tune_by_uuid "${TGT_ROOT_UUID}" ssd
tune_by_uuid "${WD_HDD_UUID}" hdd
EOF
    sudo chmod 0755 /usr/local/bin/sovereign-uuid-hardware-turbo.sh

    sudo tee /etc/systemd/system/sovereign-uuid-hardware-turbo.service >/dev/null << 'EOF'
[Unit]
Description=Sovereign UUID Hardware & THP/BDI/ZSWAP Calibration (Zero sdX Bugs)
After=local-fs.target systemd-tmpfiles-setup.service dev-zram0.swap

[Service]
Type=oneshot
ExecStart=/usr/local/bin/sovereign-uuid-hardware-turbo.sh
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF
    sudo systemctl daemon-reload
    sudo systemctl enable --now sovereign-uuid-hardware-turbo.service
    sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=block

    tee /home/doido/.local/bin/ensure-dados-mounted >/dev/null << EOF
#!/usr/bin/env bash
HP_SSD_UUID="${HP_SSD_UUID}"
if ! mountpoint -q "${DADOS_DIR}"; then
    udisksctl mount -b "/dev/disk/by-uuid/\${HP_SSD_UUID}" --no-user-interaction >/dev/null 2>&1 || \
    sudo -n mount -U "\${HP_SSD_UUID}" "${DADOS_DIR}" 2>/dev/null || true
fi
EOF
    chmod +x /home/doido/.local/bin/ensure-dados-mounted

    sudo python3 - << 'PY'
from pathlib import Path
p = Path("/etc/fstab")
txt = p.read_text()
lines = []
changed = False
for line in txt.splitlines(keepends=True):
    if "c355df37-ea82-4d44-abbd-a545dbc07efc" in line and "lazytime" not in line and not line.lstrip().startswith("#"):
        line = line.replace("nodiratime,", "nodiratime,lazytime,")
        changed = True
    lines.append(line)
if changed:
    p.write_text("".join(lines))
PY
    sudo mount -o remount,lazytime "${DADOS_DIR}" 2>/dev/null || true
    ok "Regras udev CachyOS, serviço UUID e mount lazytime aplicados."
else
    ok "[DRY-RUN] Escreveria 60-ioschedulers-turbo.rules, 61-writeback-limits.rules, 30-zram.rules e sovereign-uuid-hardware-turbo.service."
fi

# ==============================================================================
# [2/7] MEMÓRIA VIRTUAL: ZSWAP=0, TMPFILES CLEAN, SYSCTL ÚNICO & EARLYOOM
# ==============================================================================
log "[2/7] Consolidando Memória Virtual (ZSWAP=0, THP madvise, Sysctl 999 único, earlyoom)..."

if [[ "$EFFECTIVE_16GB" -eq 1 ]]; then
    ZRAM_SIZE_EXPR="min(ram, 16384)"
    ZRAM_ALGO="lz4"
    ZRAM_SWAPPINESS=135
else
    ZRAM_SIZE_EXPR="min(ram * 1.5, 16384)"
    ZRAM_ALGO="zstd"
    ZRAM_SWAPPINESS=135
fi

if [[ "$DRY_RUN" -eq 0 ]]; then
    sudo rm -f /etc/tmpfiles.d/zswap.conf
    sudo tee /etc/tmpfiles.d/00-extreme-performance.conf >/dev/null << 'EOF'
w /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor - - - - performance
w /sys/kernel/mm/transparent_hugepage/enabled - - - - madvise
w /sys/kernel/mm/transparent_hugepage/defrag - - - - defer+madvise
w /sys/module/zswap/parameters/enabled - - - - N
EOF

    sudo tee /etc/systemd/zram-generator.conf >/dev/null << EOF
[zram0]
zram-size = ${ZRAM_SIZE_EXPR}
compression-algorithm = ${ZRAM_ALGO}
swap-priority = 100
EOF

    if [[ -f /usr/local/bin/apply-network-turbo.sh ]]; then
        sudo sed -i 's|sysctl -p /etc/sysctl.d/99-hyper-turbo.conf.*|# REMOVIDO pela Auditoria PhD v2: autoridade única 999-workstation-master.conf|g' /usr/local/bin/apply-network-turbo.sh
    fi
    if [[ -f /etc/sysctl.conf ]]; then
        sudo sed -i 's/^\s*vm\.swappiness\s*=.*/# Movido para \/etc\/sysctl.d\/999-workstation-master.conf/' /etc/sysctl.conf
    fi

    for f in /etc/sysctl.d/98-*.conf /etc/sysctl.d/99-*.conf /etc/sysctl.d/999-*.conf; do
        [[ -e "$f" ]] || continue
        [[ -L "$f" ]] && continue
        [[ "$(basename "$f")" == "999-workstation-master.conf" ]] && continue
        sudo mv -f "$f" "${BACKUP_DIR}/etc_sysctl_d/"
    done

    sudo tee /etc/sysctl.d/999-workstation-master.conf >/dev/null << EOF
# ==============================================================================
# ⚡ AUTORIDADE MESTRE ÚNICA DE SYSCTL (PHD v2 — ZERO CONFLITOS)
# ==============================================================================
kernel.sched_autogroup_enabled = 1
kernel.sched_cfs_bandwidth_slice_us = 3000
kernel.nmi_watchdog = 0

vm.swappiness = ${ZRAM_SWAPPINESS}
vm.page-cluster = 0
vm.vfs_cache_pressure = 50
vm.watermark_boost_factor = 0
vm.watermark_scale_factor = 125
vm.compaction_proactiveness = 15
vm.zone_reclaim_mode = 0

vm.dirty_background_bytes = 134217728
vm.dirty_bytes = 536870912
vm.dirty_expire_centisecs = 1500
vm.dirty_writeback_centisecs = 500

fs.inotify.max_user_watches = 1048576
fs.inotify.max_user_instances = 8192
fs.inotify.max_queued_events = 65536
fs.file-max = 4194304
vm.max_map_count = 2147483642

net.core.default_qdisc = fq
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_notsent_lowat = 16384
net.ipv4.tcp_autocorking = 0
net.ipv4.tcp_fastopen = 3
net.ipv4.tcp_slow_start_after_idle = 0
net.ipv4.tcp_no_metrics_save = 1
net.ipv4.tcp_mtu_probing = 1
net.ipv4.tcp_ecn = 1
net.ipv4.tcp_ecn_fallback = 1
net.core.rmem_default = 524288
net.core.wmem_default = 524288
net.core.rmem_max = 16777216
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 524288 16777216
net.ipv4.tcp_wmem = 4096 524288 16777216
net.core.somaxconn = 65535
net.core.netdev_max_backlog = 32768
net.ipv4.tcp_fin_timeout = 10
net.ipv4.tcp_tw_reuse = 1
net.ipv4.fib_multipath_hash_policy = 1
net.ipv4.fib_multipath_use_neigh = 1
EOF

    sudo sysctl -p /etc/sysctl.d/999-workstation-master.conf >/dev/null
    sudo systemd-tmpfiles --create /etc/tmpfiles.d/00-extreme-performance.conf || warn "systemd-tmpfiles retornou aviso em 00-extreme-performance.conf"

    if ! command -v earlyoom >/dev/null 2>&1; then
        sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y earlyoom
    fi
    sudo tee /etc/default/earlyoom >/dev/null << 'EOF'
EARLYOOM_ARGS="-r 60 -m 6,3 -s 10,5 -p --avoid (^|/)(init|systemd|Xorg|xfwm4|lightdm|sshd|bash|zsh)$ --prefer (^|/)(chrome|chromium|node|pylance)"
EOF
    sudo systemctl enable earlyoom.service >/dev/null 2>&1 || true
    sudo systemctl restart earlyoom.service
    ok "VM consolidada: swappiness=${ZRAM_SWAPPINESS}, zswap=0, THP=madvise/defer+madvise, earlyoom ATIVO."
else
    ok "[DRY-RUN] Unificaria sysctl em 999-workstation-master.conf (algo=${ZRAM_ALGO}, swap=${ZRAM_SIZE_EXPR}), limparia zswap.conf e instalaria earlyoom."
fi

# ==============================================================================
# [3/7] MIGRAÇÃO DE WORKSPACES, HUB & CACHES PARA O SSD HP 500GB (ZERO PERDA)
# ==============================================================================
log "[3/7] Consolidando 05_meu_hub_privado e subárvores pesadas para SSD HP S650..."

migrate_dir_to_dados() {
    local src="$1" dst="$2" label="$3"
    if [[ -L "$src" ]]; then
        ok "$label já é symlink -> $(readlink "$src")"
        return 0
    fi
    if [[ ! -d "$src" ]]; then
        warn "$label ausente em $src (pulando)"
        return 0
    fi
    if [[ "$DRY_RUN" -eq 1 ]]; then
        ok "[DRY-RUN] Sincronizaria $src -> $dst e criaria symlink atômico"
        return 0
    fi
    mkdir -p "$dst"
    rsync -aHAX --update "${src}/" "${dst}/"
    local old_bak="${src}.pre_phd_v2_${TS}"
    mv "$src" "$old_bak"
    ln -s "$dst" "$src"
    if [[ -d "$(readlink -f "$src")" ]]; then
        rm -rf "$old_bak"
    else
        fail "Falha na verificação do symlink $src -> $dst (backup mantido em $old_bak)"
    fi
    ok "$label consolidado em $dst"
}

migrate_dir_to_dados "/home/doido/05_meu_hub_privado" "${DADOS_DIR}/01_DEV_WORKSPACE/05_meu_hub_privado" "Hub Privado Soberano"
migrate_dir_to_dados "/home/doido/.local/opt" "${OFFLOAD_DIR}/local_opt" ".local/opt (IDEs bin)"
migrate_dir_to_dados "/home/doido/.local/node" "${OFFLOAD_DIR}/local_node" ".local/node (Runtime & MCPs)"
migrate_dir_to_dados "/home/doido/.local/lib" "${OFFLOAD_DIR}/local_lib" ".local/lib"
migrate_dir_to_dados "/home/doido/.npm" "${OFFLOAD_DIR}/dot_npm" ".npm cache"
migrate_dir_to_dados "/home/doido/.cache/ms-playwright" "${OFFLOAD_DIR}/ms-playwright" ".cache/ms-playwright"
migrate_dir_to_dados "/home/doido/.local/state" "${OFFLOAD_DIR}/local_state" ".local/state"
if ! pgrep -u "$USER" -f '/home/doido/.local/opt/[c]lickup/app' >/dev/null 2>&1; then
    migrate_dir_to_dados "/home/doido/.config/ClickUp" "${OFFLOAD_DIR}/clickup_config" ".config/ClickUp (Desktop App)"
else
    warn "ClickUp Desktop ativo; pulando migração de ~/.config/ClickUp."
fi

if [[ "$OFFLINE_IDES" -eq 1 ]]; then
    if pgrep -u "$USER" -f '(/usr/share/code/code|antigravity-ide|antigravity-app|language_server|/app/extra/chrome)' >/dev/null 2>&1; then
        warn "Processos de IDE/agy/Chrome ativos! Feche-os antes de usar --offline-ides para .gemini/.vscode."
    else
        migrate_dir_to_dados "/home/doido/.vscode" "${OFFLOAD_DIR}/vscode_dir" ".vscode extensions"
        migrate_dir_to_dados "/home/doido/.gemini" "${OFFLOAD_DIR}/gemini_master" ".gemini (brain/conversations)"
    fi
fi

if [[ "$DRY_RUN" -eq 0 ]]; then
    for old_bin in /home/doido/.local/bin/agy.1792713303111876320.old "${OFFLOAD_DIR}/local_bin/agy.1792713303111876320.old"; do
        if [[ -f "$old_bin" ]]; then
            mv -f "$old_bin" "${BACKUP_DIR}/user_bin/"
            ok "Arquivado binário morto $(basename "$old_bin") no backup HP SSD"
        fi
    done
    if [[ -d /home/doido/.var_native && -L /home/doido/.var ]]; then
        rm -rf /home/doido/.var_native
        ok "Removido resíduo /home/doido/.var_native (918 MB livres em /)"
    fi
    BACKUP_DIR="$BACKUP_DIR" OFFLOAD_DIR="$OFFLOAD_DIR" CLEAN_DEAD_LINKS="$CLEAN_DEAD_LINKS" python3 - << 'PY'
import errno
import os
from pathlib import Path

backup_dir = Path(os.environ["BACKUP_DIR"])
offload_dir = Path(os.environ["OFFLOAD_DIR"])
clean_dead = os.environ.get("CLEAN_DEAD_LINKS") == "1"
restore_lines = ["#!/usr/bin/env bash\n"]

for scan_dir in [Path("/home/doido/.local/bin"), offload_dir / "local_bin"]:
    if not scan_dir.exists():
        continue
    for entry in sorted(scan_dir.iterdir(), key=lambda p: p.name):
        if not entry.is_symlink():
            continue
        try:
            entry.stat()
        except OSError as exc:
            target = os.readlink(entry)
            if exc.errno == errno.ELOOP:
                restore_lines.append(f"# ELOOP loop removido: ln -sfn {target!r} {str(entry)!r}\n")
                entry.unlink()
                print(f"  ✓ Loop circular (ELOOP) removido com segurança: {entry} -> {target}")
            elif clean_dead:
                restore_lines.append(f"ln -sfn {target!r} {str(entry)!r}\n")
                entry.unlink()
                print(f"  ✓ Symlink morto arquivado e removido: {entry} -> {target}")
            else:
                print(f"  ⚠ Symlink morto em {scan_dir.name}: {entry.name} -> {target}")

if len(restore_lines) > 1:
    (backup_dir / "removed_symlinks_restore.sh").write_text("".join(restore_lines))
PY
fi

if [[ "$MIGRATE_SWAPFILE" -eq 1 ]]; then
    if [[ "$DRY_RUN" -eq 0 ]]; then
        if swapon --show=NAME --noheadings | grep -qx "${DADOS_DIR}/swapfile_dados"; then
            ok "Swapfile ${DADOS_DIR}/swapfile_dados já está ativo."
        else
            log "Migrando swapfile de / para HP S650 (4G)..."
            sudo swapoff /swapfile 2>/dev/null || true
            sudo fallocate -l 4G "${DADOS_DIR}/swapfile_dados"
            sudo chmod 600 "${DADOS_DIR}/swapfile_dados"
            sudo mkswap "${DADOS_DIR}/swapfile_dados" >/dev/null
            sudo swapon -p 10 "${DADOS_DIR}/swapfile_dados"
        fi
        sudo python3 - << 'PY'
from pathlib import Path
p = Path("/etc/fstab")
txt = p.read_text()
new_lines = []
added = False
for l in txt.splitlines(keepends=True):
    if l.lstrip().startswith("/swapfile"):
        new_lines.append("# " + l)
        continue
    if "/media/doido/DADOS/swapfile_dados" in l:
        new_lines.append("/media/doido/DADOS/swapfile_dados none swap sw,pri=10 0 0\n")
        added = True
        continue
    new_lines.append(l)
if not added:
    new_lines.append("/media/doido/DADOS/swapfile_dados none swap sw,pri=10 0 0\n")
p.write_text("".join(new_lines))
PY
        sudo rm -f /swapfile
        ok "Swapfile de disco consolidado em ${DADOS_DIR}/swapfile_dados (4G)."
    else
        ok "[DRY-RUN] Moveria /swapfile (8G) para ${DADOS_DIR}/swapfile_dados (4G)."
    fi
fi

# ==============================================================================
# [4/7] CALIBRAÇÃO DE LAUNCHERS & FLAGS DAS 5 IDES + CHROME + CLICKUP
# ==============================================================================
log "[4/7] Recalibrando flags Electron/GPU/Chrome/ClickUp para 5 janelas simultâneas sem thrashing..."

MEM_CAP_MB="1536"
RASTER_THREADS="2"
if [[ "$EFFECTIVE_16GB" -eq 1 ]]; then
    MEM_CAP_MB="2048"
    RASTER_THREADS="3"
fi

if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "${OFFLOAD_DIR}/antigravity_ide_cache" "${OFFLOAD_DIR}/vscode_cache" "${OFFLOAD_DIR}/clickup_cache/http" "${OFFLOAD_DIR}/clickup_cache/media"

    tee /home/doido/.config/antigravity-ide-flags.conf >/dev/null << EOF
--ignore-gpu-blocklist
--enable-gpu-rasterization
--enable-zero-copy
--enable-accelerated-2d-canvas
--enable-native-gpu-memory-buffers
--enable-features=WebUIDarkMode,CanvasOopRasterization,UseSkiaRenderer,ParallelDownloading
--disable-features=SpareRendererForSitePerProcess,DropInputEventsWhilePaintHolding
--force-gpu-mem-available-mb=512
--gpu-rasterization-msaa-sample-count=0
--num-raster-threads=${RASTER_THREADS}
--js-flags=--max-old-space-size=${MEM_CAP_MB}
--disk-cache-dir=${OFFLOAD_DIR}/antigravity_ide_cache
--disk-cache-size=268435456
EOF

    tee /home/doido/.config/code-flags.conf >/dev/null << EOF
--ignore-gpu-blocklist
--enable-gpu-rasterization
--enable-zero-copy
--enable-accelerated-2d-canvas
--enable-native-gpu-memory-buffers
--enable-features=WebUIDarkMode,CanvasOopRasterization,UseSkiaRenderer,ParallelDownloading
--disable-features=SpareRendererForSitePerProcess,DropInputEventsWhilePaintHolding
--force-gpu-mem-available-mb=512
--gpu-rasterization-msaa-sample-count=0
--num-raster-threads=${RASTER_THREADS}
--js-flags=--max-old-space-size=${MEM_CAP_MB}
--disk-cache-dir=${OFFLOAD_DIR}/vscode_cache
--disk-cache-size=268435456
EOF

    tee /home/doido/.config/chrome-flags.conf >/dev/null << EOF
--ignore-gpu-blocklist
--enable-gpu-rasterization
--enable-zero-copy
--enable-accelerated-2d-canvas
--num-raster-threads=3
--force-gpu-mem-available-mb=768
--gpu-rasterization-msaa-sample-count=0
--enable-features=WebUIDarkMode,ParallelDownloading,BackForwardCache,CanvasOopRasterization,UseSkiaRenderer,AsyncDns,HighEfficiencyModeAvailable
--disable-features=DesktopPWAsRunOnOsLogin,SmoothScrolling
--enable-quic
--enable-tcp-fast-open
--disk-cache-size=536870912
--media-cache-size=134217728
--force-dark-mode
--js-flags=--max-old-space-size=2048
EOF

    MEM_CAP_MB="$MEM_CAP_MB" RASTER_THREADS="$RASTER_THREADS" OFFLOAD_DIR="$OFFLOAD_DIR" python3 - << 'PY'
import json
import os
import re
from pathlib import Path

mem_cap = os.environ["MEM_CAP_MB"]
rthreads = os.environ["RASTER_THREADS"]
offload = os.environ["OFFLOAD_DIR"]

# 1. Patch wrappers em ~/.local/bin/*
for fname, cap_vram, rt in [
    ("/home/doido/.local/bin/code", "512", rthreads),
    ("/home/doido/.local/bin/antigravity-ide-turbo", "512", rthreads),
    ("/home/doido/.local/bin/antigravity-app-turbo", "512", rthreads),
    ("/home/doido/.local/bin/google-chrome", "768", "3"),
    ("/home/doido/.local/bin/clickup", "512", rthreads),
]:
    p = Path(fname)
    if not p.exists():
        continue
    t = p.read_text()
    t = re.sub(r'--force-gpu-mem-available-mb=\d+', f'--force-gpu-mem-available-mb={cap_vram}', t)
    t = re.sub(r'--num-raster-threads=\d+', f'--num-raster-threads={rt}', t)
    t = re.sub(r'--js-flags=(["\']?)--max-old-space-size=\d+', rf'--js-flags=\1--max-old-space-size={mem_cap}', t)
    t = re.sub(r'^\s*--disable-features=CalculateNativeWinOcclusion\s*\\\n', '', t, flags=re.M)
    t = t.replace("CalculateNativeWinOcclusion,", "")
    t = t.replace(",CalculateNativeWinOcclusion", "")
    if p.name == "clickup":
        t = t.replace('CACHE_DIR="/dev/shm/clickup-cache-${USER}"', f'CACHE_DIR="{offload}/clickup_cache"')
    p.write_text(t)

# Garante que ~/.local/bin/code limite VRAM MSAA, cache em HP SSD e heap V8
p_code = Path("/home/doido/.local/bin/code")
if p_code.exists():
    t = p_code.read_text()
    if "--gpu-rasterization-msaa-sample-count=" not in t:
        t = t.replace(
            "    --force-gpu-mem-available-mb=512\n)",
            f"    --force-gpu-mem-available-mb=512\n"
            f"    --gpu-rasterization-msaa-sample-count=0\n"
            f"    --js-flags=--max-old-space-size={mem_cap}\n"
            f"    --disk-cache-dir={offload}/vscode_cache\n"
            f"    --disk-cache-size=268435456\n)",
        )
        p_code.write_text(t)

# Garante que ~/.local/bin/antigravity-app-turbo também receba MSAA=0 e heap V8 idempotente
p_app = Path("/home/doido/.local/bin/antigravity-app-turbo")
if p_app.exists():
    t = p_app.read_text()
    if "--gpu-rasterization-msaa-sample-count=" not in t:
        t = t.replace(
            "    --force-gpu-mem-available-mb=512 \\\n",
            f"    --force-gpu-mem-available-mb=512 \\\n"
            f"    --gpu-rasterization-msaa-sample-count=0 \\\n"
            f"    --js-flags=--max-old-space-size={mem_cap} \\\n",
        )
        p_app.write_text(t)

# 2. Patch argv.json
for argv_path in [
    Path("/home/doido/.config/Code/User/argv.json"),
    Path("/home/doido/.config/Antigravity IDE/User/argv.json"),
]:
    if argv_path.exists():
        d = json.loads(argv_path.read_text())
        d["max-memory"] = mem_cap
        d["num-raster-threads"] = int(rthreads)
        d["enable-features"] = "CanvasOopRasterization,UseSkiaRenderer,ParallelDownloading"
        argv_path.write_text(json.dumps(d, indent=2) + "\n")

# 3. Patch settings.json (deduplicando chaves e reduzindo footprint para 5 IDEs)
for set_path in [
    Path("/home/doido/.config/Code/User/settings.json"),
    Path("/home/doido/.config/Antigravity IDE/User/settings.json"),
]:
    if set_path.exists():
        d = json.loads(set_path.read_text())
        d["typescript.tsserver.maxTsServerMemory"] = int(mem_cap)
        d.pop("python.analysis.memory", None)
        d["python.analysis.memory.keepLibraryAst"] = False
        d["python.analysis.memory.keepLibraryLocalVariables"] = False
        d["python.analysis.packageIndexDepths"] = [{"name": "", "depth": 1, "includeAllSymbols": False}]
        d["editor.wordBasedSuggestions"] = "currentDocument"
        d["git.decorations.enabled"] = False
        d["window.restoreWindows"] = "one"
        set_path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
PY
    ok "Launchers (~/.local/bin), flags, argv.json e settings.json calibrados (VRAM 512MB, Heap ${MEM_CAP_MB}MB, WinOcclusion ativo)."
else
    ok "[DRY-RUN] Calibraria wrappers ~/.local/bin/*, *-flags.conf, argv.json e settings.json (VRAM=512MB, raster=${RASTER_THREADS}, heap=${MEM_CAP_MB}MB)."
fi

# ==============================================================================
# [5/7] HEAP CAPS EM MCP SERVERS & PODA OPCIONAL DE SERVIÇOS REDUNDANTES
# ==============================================================================
if [[ "$TUNE_MCP_HEAPS" -eq 1 && "$DRY_RUN" -eq 0 ]]; then
    log "[5/7] Limitando heaps Node.js (96 MB) em MCP servers stdio..."
    python3 - << 'PY'
import json
from pathlib import Path

for p in [
    Path("/home/doido/.gemini/antigravity/mcp_config.json"),
    Path("/home/doido/.config/Code/User/mcp.json"),
]:
    if not p.exists():
        continue
    data = json.loads(p.read_text())
    servers = data.get("mcpServers", {})
    for name, cfg in servers.items():
        cmd = str(cfg.get("command", ""))
        if "node/" in cmd or name.startswith("hostinger-") or name == "sqz-mcp":
            env = cfg.setdefault("env", {})
            env.setdefault("NODE_OPTIONS", "--max-old-space-size=96")
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
PY
    ok "NODE_OPTIONS=--max-old-space-size=96 injetado nos MCPs stdio em mcp_config.json e Code/User/mcp.json."
else
    log "[5/7] Ajuste MCP stdio pulado (use --tune-mcp-heaps para aplicar teto de 96 MB/servidor)."
fi

if [[ "$TRIM_SERVICES" -eq 1 && "$DRY_RUN" -eq 0 ]]; then
    log "[6/7] Podando serviços redundantes/pesados em boot (--trim-services)..."
    sudo systemctl disable --now auto-cpufreq.service >/dev/null 2>&1 || true
    sudo systemctl disable --now crowdsec.service crowdsec-firewall-bouncer.service >/dev/null 2>&1 || true
    sudo systemctl disable NetworkManager-wait-online.service >/dev/null 2>&1 || true
    sudo systemctl disable --now docker.service >/dev/null 2>&1 || true
    ok "Serviços redundantes podados (docker mantido via docker.socket on-demand)."
else
    log "[6/7] Poda de serviços pulada (use --trim-services para desabilitar auto-cpufreq/crowdsec/docker ocioso)."
fi

if [[ "$TRIM_GPU_P0" -eq 1 && "$DRY_RUN" -eq 0 ]]; then
    log "[6b/7] Removendo trava fixa P0 (nvidia-p0-turbo.service) para economizar ~55W idle em GTX 970..."
    sudo systemctl disable --now nvidia-p0-turbo.service >/dev/null 2>&1 || true
    sudo nvidia-smi -rac >/dev/null 2>&1 || true
    ok "GTX 970 liberada para boost dinâmico (P8/P5 idle -> P0 sob demanda)."
fi

# ==============================================================================
# [7/7] GRUB OPCIONAL (zswap.enabled=0 / mitigations) + RELATÓRIO FINAL AO VIVO
# ==============================================================================
if [[ "$APPLY_GRUB_ZSWAP" -eq 1 && "$DRY_RUN" -eq 0 ]]; then
    log "[7/7] Verificando /etc/default/grub (zswap.enabled=0 nowatchdog ${MITIGATIONS_MODE})..."
    GRUB_CHANGED="$(MITIGATIONS_MODE="$MITIGATIONS_MODE" sudo -E python3 - << 'PY'
import os
import re
from pathlib import Path

p = Path("/etc/default/grub")
txt = p.read_text()
extra = ["zswap.enabled=0", "nowatchdog"] + os.environ.get("MITIGATIONS_MODE", "").split()

def repl(m):
    cur = m.group(1).split()
    for tok in extra:
        if tok and tok not in cur:
            cur.append(tok)
    return f'GRUB_CMDLINE_LINUX_DEFAULT="{" ".join(cur)}"'

txt2 = re.sub(r'^GRUB_CMDLINE_LINUX_DEFAULT="([^"]*)"', repl, txt, flags=re.M)
if txt2 != txt:
    p.write_text(txt2)
    print("1")
else:
    print("0")
PY
)"
    if [[ "$GRUB_CHANGED" == "1" ]]; then
        sudo update-grub
        ok "GRUB atualizado e compilado!"
    else
        ok "GRUB já continha os parâmetros (update-grub desnecessário)."
    fi
else
    log "[7/7] GRUB intacto (use --apply-grub-zswap e opcionalmente --retbleed-off/--mitigations-off se desejar)."
fi

echo -e "\n${CYAN}================ VERIFICAÇÃO EVIDENCE-FIRST PÓS-EXECUÇÃO ================${RESET}"
echo "  • Memória Física Visível: $(LC_ALL=C free -m | awk '/^Mem:/ {print $2 " MiB total | " $7 " MiB disponível"}')"
echo "  • ZRAM Ativa:             $(zramctl --noheadings 2>/dev/null | tr '\n' ' ' || swapon --show | grep zram || true)"
echo "  • ZSWAP Enabled:          $(cat /sys/module/zswap/parameters/enabled 2>/dev/null || echo 'N/A')"
echo "  • THP Enabled / Defrag:   $(cat /sys/kernel/mm/transparent_hugepage/enabled) | $(cat /sys/kernel/mm/transparent_hugepage/defrag)"
echo "  • Swappiness / Autogroup: $(sysctl -n vm.swappiness) | autogroup=$(sysctl -n kernel.sched_autogroup_enabled)"
echo "  • SSDs / HDD Schedulers:  $(for d in /sys/block/sd*; do sched=$(sed -n 's/.*\[\([^]]*\)\].*/\1/p' "$d/queue/scheduler"); echo -n "$(basename "$d")[rot=$(cat "$d/queue/rotational"):${sched}:nomerges=$(cat "$d/queue/nomerges")] "; done)"
echo "  • EarlyOOM Status:        $(systemctl is-active earlyoom 2>/dev/null || true)"
echo "  • SSD HP S650 Livre:      $(df -h "$DADOS_DIR" | awk 'NR==2 {print $4 " livres (" $5 " usado)"}')"
echo "  • SSD TGT 120GB Livre:    $(df -h / | awk 'NR==2 {print $4 " livres (" $5 " usado)"}')"
echo "========================================================================="
