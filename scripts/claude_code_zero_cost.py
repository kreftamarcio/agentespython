#!/usr/bin/env python3
"""
scripts/claude_code_zero_cost.py
================================
⚡ LAUNCHER SOBERANO DE CLAUDE CODE A CUSTO ZERO ($0.00)
Configura e inicia o Claude Code CLI (Anthropic Terminal Agent) roteando
chamadas para o ClickUp Brain Proxy local (:8123), DeepSeek Anthropic API,
LiteLLM Gateway ou Ollama sem consumir créditos pagos da Anthropic.

Compatibilidade:
- Modo 1: ClickUp Brain Proxy Local (:8123 - Claude 3.5 Sonnet / Opus / GPT-4o)
- Modo 2: DeepSeek Anthropic Compatible Endpoint (https://api.deepseek.com/anthropic)
- Modo 3: Ollama Local (http://127.0.0.1:11434)
- Modo 4: LiteLLM Multi-Model Gateway (http://127.0.0.1:4000)
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

HUB_ROOT = Path(__file__).resolve().parent.parent


def get_claude_settings_path() -> Path:
    """Retorna o caminho das configurações do Claude Code (~/.claude/settings.json)."""
    claude_dir = Path.home() / ".claude"
    claude_dir.mkdir(parents=True, exist_ok=True)
    return claude_dir / "settings.json"


def configure_claude_code(
    base_url: str = "http://127.0.0.1:8123/v1",
    model: str = "claude-3-5-sonnet-20241022",
    auth_token: str = "sovereign-brain-key",
) -> None:
    """Aplica as variáveis de ambiente necessárias no settings.json do Claude Code."""
    settings_file = get_claude_settings_path()
    data: dict[str, Any] = {}
    if settings_file.exists():
        try:
            data = json.loads(settings_file.read_text(encoding="utf-8"))
        except Exception:
            data = {}

    env_config = data.get("env", {})
    env_config["ANTHROPIC_BASE_URL"] = base_url
    env_config["ANTHROPIC_MODEL"] = model
    env_config["ANTHROPIC_AUTH_TOKEN"] = auth_token
    env_config["ENABLE_TOOL_SEARCH"] = "true"

    data["env"] = env_config
    settings_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"✅ Configurações salvas em: {settings_file}")
    print(f"   • ANTHROPIC_BASE_URL: {base_url}")
    print(f"   • ANTHROPIC_MODEL:    {model}")


def launch_claude_code(args: list[str]) -> int:
    """Executa o comando `claude` no terminal."""
    claude_bin = shutil.which("claude")
    if not claude_bin:
        print("⚠️ Claude Code CLI ('claude') não encontrado no PATH.")
        print("   Instale globalmente via npm: npm install -g @anthropic-ai/claude-code")
        return 1

    cmd = [claude_bin, *args]
    print(f"🚀 Iniciando Claude Code: {' '.join(cmd)}")
    return subprocess.run(cmd, check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Launcher Soberano do Claude Code a Custo Zero ($0.00)")
    parser.add_argument(
        "--mode",
        choices=["brain", "deepseek", "ollama", "litellm"],
        default="brain",
        help="Backend de inferência gratuita",
    )
    parser.add_argument("--model", default=None, help="Nome do modelo")
    parser.add_argument("--config-only", action="store_true", help="Apenas salva as configurações sem iniciar o CLI")
    parser.add_argument("claude_args", nargs="*", help="Argumentos repassados ao binário do Claude Code")

    parsed = parser.parse_args()

    mode_configs = {
        "brain": {
            "url": "http://127.0.0.1:8123/v1",
            "model": parsed.model or "claude-3-5-sonnet-20241022",
            "token": "sovereign-brain-key",
        },
        "deepseek": {
            "url": "https://api.deepseek.com/anthropic",
            "model": parsed.model or "deepseek-chat",
            "token": os.getenv("DEEPSEEK_API_KEY", "dummy_token"),
        },
        "ollama": {
            "url": "http://127.0.0.1:11434/v1",
            "model": parsed.model or "qwen2.5-coder:7b",
            "token": "ollama",
        },
        "litellm": {
            "url": "http://127.0.0.1:4000",
            "model": parsed.model or "claude-3-5-sonnet",
            "token": "sk-litellm-master-key",
        },
    }

    cfg = mode_configs[parsed.mode]
    configure_claude_code(base_url=cfg["url"], model=cfg["model"], auth_token=cfg["token"])

    if parsed.config_only:
        return 0

    return launch_claude_code(parsed.claude_args)


if __name__ == "__main__":
    sys.exit(main())
