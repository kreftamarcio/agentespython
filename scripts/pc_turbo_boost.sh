#!/usr/bin/env bash
set -euo pipefail

# PC Turbo Boost Masterclass — Ryzen 5 1600 / 8GB RAM / ZRAM zstd / SSD+HDD
# Aplica tuning de kernel, memória ZRAM e I/O schedulers sem travamentos.

echo "=== Aplicando PC Turbo Boost ==="

# 1. CPU Governor em performance
for cpu in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
    [[ -w "$cpu" ]] && echo "performance" | sudo tee "$cpu" >/dev/null || true
done

# 2. ZRAM / VM tuning (page-cluster=0 evita read-ahead inútil em ZRAM zstd)
sudo sysctl -w vm.page-cluster=0 >/dev/null
sudo sysctl -w vm.swappiness=100 >/dev/null
sudo sysctl -w vm.vfs_cache_pressure=50 >/dev/null

# 3. I/O Schedulers: mq-deadline para SSDs SATA, bfq para HDD SATA
for d in sda sdb; do
    [[ -w "/sys/block/$d/queue/scheduler" ]] && echo "mq-deadline" | sudo tee "/sys/block/$d/queue/scheduler" >/dev/null || true
done
[[ -w "/sys/block/sdc/queue/scheduler" ]] && echo "bfq" | sudo tee "/sys/block/sdc/queue/scheduler" >/dev/null || true

echo "=== Status Atual ==="
echo "Governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo 'N/A')"
echo "page-cluster: $(sysctl -n vm.page-cluster)"
echo "swappiness: $(sysctl -n vm.swappiness)"
echo "sda scheduler: $(cat /sys/block/sda/queue/scheduler 2>/dev/null || echo 'N/A')"
echo "sdc scheduler: $(cat /sys/block/sdc/queue/scheduler 2>/dev/null || echo 'N/A')"
free -h
