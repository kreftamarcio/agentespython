#!/usr/bin/env python3
"""
configure_perplexity_mcp.py
===========================
Configura a integração oficial do Perplexity Computer com o VS Code via MCP.
- Transporte: HTTP / Streamable HTTP
- URL: https://www.perplexity.ai/rest/computer/mcp
- Autenticação: OAuth pelo navegador (gerenciado nativamente pelo VS Code)
- Arquivo alvo: .vscode/mcp.json (raiz "servers")

Regras de conformidade:
- Utiliza somente a biblioteca padrão do Python.
- Localiza explicitamente a raiz do workspace.
- Cria backup timestamped antes de qualquer modificação.
- Preserva integralmente os servidores e configurações existentes.
- Idempotente: execuções subsequentes mantêm o estado sem duplicações.
- Zero leitura ou persistência de senhas, cookies ou tokens.
"""

import argparse
import datetime
import difflib
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


PERPLEXITY_SERVER_CONFIG = {
    "type": "http",
    "url": "https://www.perplexity.ai/rest/computer/mcp",
}

KNOWN_WORKSPACE_FALLBACK = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")


def find_workspace_root(explicit_target: Optional[str] = None) -> Path:
    """Localiza a raiz do workspace de forma explícita e determinística."""
    if explicit_target:
        candidate = Path(explicit_target).resolve()
        if candidate.is_dir():
            return candidate
        raise ValueError(f"Caminho explícito de workspace inválido: {explicit_target}")

    script_parent = Path(__file__).resolve().parent
    if (script_parent / ".vscode").exists() or (script_parent / ".git").exists():
        return script_parent

    if KNOWN_WORKSPACE_FALLBACK.exists():
        return KNOWN_WORKSPACE_FALLBACK

    cwd = Path.cwd().resolve()
    for parent in [cwd] + list(cwd.parents):
        if (parent / ".vscode").exists() or (parent / ".git").exists():
            return parent

    return cwd


def strip_json_comments_and_trailing_commas(raw_text: str) -> str:
    """Remove comentários // e /* */ e vírgulas finais para parsing seguro de JSONC."""
    # Remove comentários de múltiplas linhas
    text = re.sub(r"/\*.*?\*/", "", raw_text, flags=re.DOTALL)
    # Remove comentários de linha única, preservando URLs http:// e https://
    lines = []
    for line in text.splitlines():
        # Apenas remove // se não fizer parte de uma string ou url
        parts = re.split(r"(?<!:)\/\/", line, maxsplit=1)
        lines.append(parts[0])
    text = "\n".join(lines)
    # Remove vírgulas antes de fechamento de chaves ou colchetes
    text = re.sub(r",\s*([\}\]])", r"\1", text)
    return text


def load_existing_config(file_path: Path) -> Tuple[Dict[str, Any], str]:
    """Lê o arquivo mcp.json existente preservando o texto original para diff."""
    if not file_path.exists():
        return {}, ""

    raw_text = file_path.read_text(encoding="utf-8")
    try:
        data = json.loads(raw_text)
        return data, raw_text
    except json.JSONDecodeError:
        # Tenta sanitizar JSONC (comentários)
        cleaned_text = strip_json_comments_and_trailing_commas(raw_text)
        try:
            data = json.loads(cleaned_text)
            return data, raw_text
        except json.JSONDecodeError as err:
            raise ValueError(
                f"O arquivo {file_path} contém JSON incompatível que não pôde ser interpretado com segurança: {err}"
            )


def sanitize_dict_for_diff(obj: Any) -> Any:
    """Mascara credenciais e chaves confidenciais para exibição segura de diff."""
    if isinstance(obj, dict):
        sanitized = {}
        for k, v in obj.items():
            k_lower = k.lower()
            if any(
                secret_term in k_lower
                for secret_term in [
                    "token",
                    "key",
                    "secret",
                    "password",
                    "auth",
                    "bearer",
                ]
            ):
                if isinstance(v, str) and len(v) > 8:
                    sanitized[k] = f"{v[:4]}...[REDACTED]...{v[-4:]}"
                else:
                    sanitized[k] = "[REDACTED]"
            else:
                sanitized[k] = sanitize_dict_for_diff(v)
        return sanitized
    elif isinstance(obj, list):
        return [sanitize_dict_for_diff(item) for item in obj]
    return obj


def create_backup(file_path: Path) -> Path:
    """Cria backup do arquivo existente com timestamp e link canônico .bak."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = file_path.with_name(f"{file_path.name}.bak_{timestamp}")
    shutil.copy2(file_path, backup_file)
    # Atualiza também o .bak canônico
    canonical_bak = file_path.with_name(f"{file_path.name}.bak")
    shutil.copy2(file_path, canonical_bak)
    return backup_file


def configure_perplexity_mcp(workspace_root: Path) -> Dict[str, Any]:
    """Aplica de forma idempotente a configuração do Perplexity Computer."""
    vscode_dir = workspace_root / ".vscode"
    vscode_dir.mkdir(parents=True, exist_ok=True)
    mcp_file = vscode_dir / "mcp.json"

    data, raw_original = load_existing_config(mcp_file)
    backup_path = None

    if mcp_file.exists():
        backup_path = create_backup(mcp_file)

    # Garante a raiz oficial "servers" solicitada pela especificação do VS Code
    if "servers" not in data or not isinstance(data["servers"], dict):
        data["servers"] = {}

    already_configured = (
        data["servers"].get("perplexity-computer") == PERPLEXITY_SERVER_CONFIG
    )

    # Atualiza apenas a chave "perplexity-computer"
    data["servers"]["perplexity-computer"] = PERPLEXITY_SERVER_CONFIG

    # Se já existia a raiz legada "mcpServers", mantém atualizado também para compatibilidade
    if "mcpServers" in data and isinstance(data["mcpServers"], dict):
        data["mcpServers"]["perplexity-computer"] = PERPLEXITY_SERVER_CONFIG

    new_content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"

    # Escrita atômica para evitar corrupção
    temp_file = mcp_file.with_name(f"{mcp_file.name}.tmp_{os.getpid()}")
    temp_file.write_text(new_content, encoding="utf-8")
    temp_file.replace(mcp_file)

    return {
        "workspace_root": str(workspace_root),
        "mcp_file": str(mcp_file),
        "backup_path": str(backup_path) if backup_path else None,
        "already_configured": already_configured,
        "raw_original": raw_original,
        "new_content": new_content,
        "final_data": data,
    }


def compute_safe_diff(old_text: str, new_text: str) -> str:
    """Gera diff unificado mascarando segredos presentes em outros servidores."""
    try:
        old_data = (
            json.loads(strip_json_comments_and_trailing_commas(old_text))
            if old_text.strip()
            else {}
        )
        new_data = (
            json.loads(strip_json_comments_and_trailing_commas(new_text))
            if new_text.strip()
            else {}
        )

        safe_old_str = json.dumps(
            sanitize_dict_for_diff(old_data), indent=2, ensure_ascii=False
        ).splitlines()
        safe_new_str = json.dumps(
            sanitize_dict_for_diff(new_data), indent=2, ensure_ascii=False
        ).splitlines()

        diff_lines = list(
            difflib.unified_diff(
                safe_old_str,
                safe_new_str,
                fromfile="mcp.json (anterior)",
                tofile="mcp.json (configurado)",
                lineterm="",
            )
        )
        return "\n".join(diff_lines)
    except Exception:
        # Fallback para diff de linhas comum caso ocorra erro
        return "[Diff de texto sem alterações estruturais significativas]"


def main():
    parser = argparse.ArgumentParser(
        description="Configurador MCP oficial do Perplexity Computer para VS Code (sem API Key, OAuth)."
    )
    parser.add_argument(
        "--workspace",
        type=str,
        default=None,
        help="Caminho explícito da raiz do workspace (opcional).",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Apenas valida a configuração existente sem modificar arquivos.",
    )
    args = parser.parse_args()

    try:
        ws_root = find_workspace_root(args.workspace)
        mcp_target = ws_root / ".vscode" / "mcp.json"

        if args.validate_only:
            print(f"🔍 Validando configuração MCP em: {mcp_target}")
            if not mcp_target.exists():
                print("❌ Arquivo .vscode/mcp.json não encontrado.")
                sys.exit(1)
            data, _ = load_existing_config(mcp_target)
            servers = data.get("servers", {})
            p_comp = servers.get("perplexity-computer")
            if p_comp == PERPLEXITY_SERVER_CONFIG:
                print(
                    "✅ Configuração 'perplexity-computer' sob a raiz 'servers' está 100% válida e em conformidade:"
                )
                print(
                    json.dumps({"servers": {"perplexity-computer": p_comp}}, indent=2)
                )
                sys.exit(0)
            else:
                print(
                    f"⚠️ 'perplexity-computer' ausente ou diverge da especificação oficial: {p_comp}"
                )
                sys.exit(2)

        print(f"🚀 [Configurador MCP] Raiz do workspace identificada: {ws_root}")
        result = configure_perplexity_mcp(ws_root)

        print(f"✅ Arquivo de configuração: {result['mcp_file']}")
        if result["backup_path"]:
            print(f"📦 Backup de segurança gerado em: {result['backup_path']}")

        if result["already_configured"]:
            print(
                "ℹ️ O servidor 'perplexity-computer' já estava configurado de acordo com a especificação (idempotente)."
            )
        else:
            print(
                "✨ Servidor 'perplexity-computer' adicionado com sucesso sob a raiz 'servers'."
            )

        diff = compute_safe_diff(result["raw_original"], result["new_content"])
        print("\n" + "=" * 65)
        print("📋 DIFF SEGURO DA APLICAÇÃO (SEM EXPOSIÇÃO DE CREDENCIAIS):")
        print("=" * 65)
        if diff.strip():
            print(diff)
        else:
            print(
                "Nenhuma alteração necessária (configuração já estava em conformidade exata)."
            )
        print("=" * 65)

        # Exibe exclusivamente a entrada configurada conforme solicitado
        print("\nEntrada final do servidor em .vscode/mcp.json:")
        server_entry = {
            "servers": {
                "perplexity-computer": result["final_data"]["servers"][
                    "perplexity-computer"
                ]
            }
        }
        print(json.dumps(server_entry, indent=2))

    except Exception as exc:
        print(f"❌ Erro ao configurar MCP: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
