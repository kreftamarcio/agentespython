#!/usr/bin/env bash
# ==============================================================================
# 🚨 BLOQUEIO DE EMERGÊNCIA WI-FI & ANTI-ESPELHAMENTO - LAUNCHER UNIFICADO (2026)
# ==============================================================================
TARGET="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/TURBO_BASH_DEFINITIVO.sh"

if [ ! -t 0 ] && [ ! -t 1 ] && [ -n "${DISPLAY:-}" ]; then
    if command -v xfce4-terminal >/dev/null 2>&1; then
        exec xfce4-terminal --title="🚨 Bloqueio de Emergência Wi-Fi" --geometry=115x35 --hold -e "bash \"$TARGET\" --wifi-block $*"
    elif command -v gnome-terminal >/dev/null 2>&1; then
        exec gnome-terminal --title="🚨 Bloqueio de Emergência Wi-Fi" -- bash -c "bash \"$TARGET\" --wifi-block $*"
    elif command -v x-terminal-emulator >/dev/null 2>&1; then
        exec x-terminal-emulator -e "bash \"$TARGET\" --wifi-block $*"
    fi
fi

exec bash "$TARGET" --wifi-block "$@"
