#!/usr/bin/env bash
# ==============================================================================
# 👑 DIRETOR GERAL: MANUTENÇÃO DIÁRIA L9 - LAUNCHER UNIFICADO (2026)
# ==============================================================================
TARGET="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/TURBO_BASH_DEFINITIVO.sh"

if [ ! -t 0 ] && [ ! -t 1 ] && [ -n "${DISPLAY:-}" ]; then
    if command -v xfce4-terminal >/dev/null 2>&1; then
        exec xfce4-terminal --title="👑 Diretor Geral - Manutenção Diária L9" --geometry=125x38 --hold -e "bash \"$TARGET\" --daily $*"
    elif command -v gnome-terminal >/dev/null 2>&1; then
        exec gnome-terminal --title="👑 Diretor Geral - Manutenção Diária L9" -- bash -c "bash \"$TARGET\" --daily $*"
    elif command -v x-terminal-emulator >/dev/null 2>&1; then
        exec x-terminal-emulator -e "bash \"$TARGET\" --daily $*"
    fi
fi

exec bash "$TARGET" --daily "$@"
