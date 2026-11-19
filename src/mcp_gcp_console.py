#!/usr/bin/env python3
"""⚡ Model Context Protocol (MCP) Server para o Google Cloud Console.

Permite que agentes (Antigravity, Claude Code, Continue.dev) interajam
diretamente com os recursos do Google Cloud via protocolo padrão JSON-RPC 2.0 (stdio).
"""

import json
import subprocess
import sys
from typing import Any

TOOLS = [
    {
        "name": "gcp_list_projects",
        "description": "Lista os projetos disponíveis e ativos no Google Cloud Console.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "gcp_get_active_account",
        "description": "Retorna a conta ativa e configurações do Google Cloud SDK.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "gcp_list_storage_buckets",
        "description": "Lista buckets de armazenamento no Google Cloud Storage.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": "ID do projeto GCP opcional."}
            },
        },
    },
    {
        "name": "gcp_list_cloud_run_services",
        "description": "Lista serviços serverless ativos no Google Cloud Run.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "region": {"type": "string", "description": "Região GCP (ex: us-central1, southamerica-east1)."}
            },
        },
    },
    {
        "name": "gcp_list_compute_instances",
        "description": "Lista instâncias de máquinas virtuais (Compute Engine) no Google Cloud.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "zone": {"type": "string", "description": "Zona da VM opcional."}
            },
        },
    },
]


def run_gcloud_json(args: list[str]) -> Any:
    """Executa comando gcloud retornando dados parseados em JSON."""
    cmd = ["gcloud"] + args + ["--format=json"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode == 0 and res.stdout.strip():
            return json.loads(res.stdout)
        return {"error": res.stderr.strip() or "Comando não retornou dados"}
    except Exception as e:
        return {"error": str(e)}


def handle_tool_call(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if tool_name == "gcp_list_projects":
        return run_gcloud_json(["projects", "list"])
    elif tool_name == "gcp_get_active_account":
        return run_gcloud_json(["config", "list"])
    elif tool_name == "gcp_list_storage_buckets":
        project = arguments.get("project_id")
        args = ["storage", "buckets", "list"]
        if project:
            args.extend(["--project", project])
        return run_gcloud_json(args)
    elif tool_name == "gcp_list_cloud_run_services":
        region = arguments.get("region")
        args = ["run", "services", "list"]
        if region:
            args.extend(["--region", region])
        return run_gcloud_json(args)
    elif tool_name == "gcp_list_compute_instances":
        zone = arguments.get("zone")
        args = ["compute", "instances", "list"]
        if zone:
            args.extend(["--zone", zone])
        return run_gcloud_json(args)
    else:
        return {"error": f"Tool '{tool_name}' não reconhecida"}


def main() -> None:
    """Loop principal JSON-RPC 2.0 sobre stdin/stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        req_id = req.get("id")
        method = req.get("method")

        if method == "tools/list":
            response = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
        elif method == "tools/call":
            params = req.get("params", {})
            name = params.get("name")
            args = params.get("arguments", {})
            result = handle_tool_call(name, args)
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]},
            }
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
