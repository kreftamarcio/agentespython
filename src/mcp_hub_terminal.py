#!/usr/bin/env python3
"""⚡ Sovereign Hub Terminal & Admin Bridge MCP Server (Continue.dev & Antigravity).

Model Context Protocol (MCP 2024-11-05):
Concede ao Continue.dev e aos agentes locais paridade total de execução de ferramentas:
- execute_command: Execução de comandos bash/shell no Linux host com exit code e stdout/stderr
- read_file: Leitura de arquivos do workspace e logs do sistema
- write_file: Edição e criação de arquivos de configuração e código
- list_directory: Mapeamento de arquivos e estruturas de diretórios
- hub_system_status: Auditoria ao vivo dos daemons, portas 8123/8124, rclone e storage
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")

# Setup stderr logger (stdout is strictly reserved for JSON-RPC framing)
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s [Hub-Terminal-MCP] %(message)s")
logger = logging.getLogger("HubTerminalMCP")

TOOLS = [
    {
        "name": "execute_command",
        "description": "Executa comandos shell/bash nativos no Linux host dentro do Hub ou no sistema. Retorna stdout, stderr e exit_code.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Comando bash exato a ser executado"},
                "cwd": {"type": "string", "description": "Diretório de trabalho (default: raiz do Hub)"},
                "timeout": {"type": "number", "description": "Timeout em segundos (default: 30)"}
            },
            "required": ["command"]
        }
    },
    {
        "name": "read_file",
        "description": "Lê o conteúdo de um arquivo de texto no sistema ou workspace.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Caminho absoluto ou relativo do arquivo"},
                "max_lines": {"type": "integer", "description": "Número máximo de linhas a retornar (default: 500)"}
            },
            "required": ["path"]
        }
    },
    {
        "name": "write_file",
        "description": "Grava ou atualiza um arquivo no sistema de arquivos.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Caminho do arquivo a gravar"},
                "content": {"type": "string", "description": "Conteúdo de texto a gravar"}
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "list_directory",
        "description": "Lista os arquivos e subdiretórios de um caminho.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Caminho do diretório (default: raiz do Hub)"}
            }
        }
    },
    {
        "name": "hub_system_status",
        "description": "Retorna o status em tempo real de todos os subsistemas do Hub (daemons 8123/8124, rclone Google Drive, espaço em disco, git).",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "kaggle_cli",
        "description": "Executa operações no Kaggle CLI autenticado (competitions, datasets, models, kernels).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Subcomando e argumentos do Kaggle CLI, ex: 'competitions list' ou 'datasets list -s pcd'"}
            },
            "required": ["command"]
        }
    }
]

def handle_execute_command(command: str, cwd: str | None = None, timeout: float = 30.0) -> str:
    work_dir = Path(cwd).resolve() if cwd else HUB_ROOT
    try:
        res = subprocess.run(
            command,
            shell=True,
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=timeout
        )
        out = {
            "exit_code": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr
        }
        return json.dumps(out, ensure_ascii=False, indent=2)
    except subprocess.TimeoutExpired:
        return json.dumps({"error": f"Comando excedeu timeout de {timeout}s", "exit_code": -1})
    except Exception as exc:
        return json.dumps({"error": str(exc), "exit_code": -2})

def handle_read_file(path_str: str, max_lines: int = 500) -> str:
    p = Path(path_str)
    if not p.is_absolute():
        p = HUB_ROOT / p
    try:
        if not p.exists():
            return json.dumps({"error": f"Arquivo não encontrado: {p}"})
        with open(p, encoding="utf-8", errors="replace") as f:
            lines = [f.readline() for _ in range(max_lines)]
        return "".join(lines)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

def handle_write_file(path_str: str, content: str) -> str:
    p = Path(path_str)
    if not p.is_absolute():
        p = HUB_ROOT / p
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        return json.dumps({"status": "success", "bytes_written": len(content), "path": str(p)})
    except Exception as exc:
        return json.dumps({"error": str(exc)})

def handle_list_directory(path_str: str | None = None) -> str:
    p = Path(path_str).resolve() if path_str else HUB_ROOT
    try:
        if not p.exists():
            return json.dumps({"error": f"Diretório inexistente: {p}"})
        items = []
        for item in sorted(p.iterdir()):
            items.append({
                "name": item.name,
                "is_dir": item.is_dir(),
                "size_bytes": item.stat().st_size if item.is_file() else None
            })
        return json.dumps({"directory": str(p), "count": len(items), "items": items}, ensure_ascii=False, indent=2)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

def handle_system_status() -> str:
    status = {}
    # Check port 8123
    res_8123 = subprocess.run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8123/v1/models || true", shell=True, capture_output=True, text=True)
    status["clickup_brain_proxy_8123"] = "ONLINE (HTTP 200)" if res_8123.stdout.strip() == "200" else f"STATUS: {res_8123.stdout.strip()}"
    
    # Check port 8124
    res_8124 = subprocess.run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8124/v1/models || true", shell=True, capture_output=True, text=True)
    status["chinese_ai_vault_8124"] = "ONLINE (HTTP 200)" if res_8124.stdout.strip() == "200" else f"STATUS: {res_8124.stdout.strip()}"
    
    # Check rclone mount
    status["google_drive_rclone_mount"] = "MOUNTED" if os.path.ismount("/home/doido/GoogleDrive") else "NOT MOUNTED"
    
    # Check disk
    res_df = subprocess.run("df -h / /media/doido/DADOS 2>/dev/null", shell=True, capture_output=True, text=True)
    status["storage_summary"] = res_df.stdout.strip()
    
    return json.dumps(status, ensure_ascii=False, indent=2)

def handle_rpc(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "Hub-Terminal-Admin-Bridge", "version": "1.0.0"},
            },
        }
    elif method == "notifications/initialized":
        return None
    elif method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})

        if name == "execute_command":
            ans = handle_execute_command(args["command"], args.get("cwd"), args.get("timeout", 30.0))
        elif name == "read_file":
            ans = handle_read_file(args["path"], args.get("max_lines", 500))
        elif name == "write_file":
            ans = handle_write_file(args["path"], args["content"])
        elif name == "list_directory":
            ans = handle_list_directory(args.get("path"))
        elif name == "hub_system_status":
            ans = handle_system_status()
        elif name == "kaggle_cli":
            ans = handle_execute_command(f"/home/doido/.local/bin/kaggle {args['command']}")
        else:
            ans = f"Ferramenta MCP desconhecida: {name}"

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": ans}]},
        }
    elif method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Método não encontrado: {method}"},
        }

def main():
    logger.info("⚡ Hub Terminal & Admin Bridge MCP Server ativo via stdio.")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            res = handle_rpc(req)
            if res is not None:
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            logger.error("Falha no JSON-RPC: %s", exc)

if __name__ == "__main__":
    main()

