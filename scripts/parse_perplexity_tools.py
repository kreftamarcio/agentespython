#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

token_file = Path.home() / ".config" / "perplexity" / "mcp_tokens.json"
token = json.loads(token_file.read_text())["access_token"]

# 1. Initialize
init_cmd = [
    "curl", "-s", "-i", "-X", "POST", "https://www.perplexity.ai/rest/computer/mcp",
    "-H", f"Authorization: Bearer {token}",
    "-H", "Content-Type: application/json",
    "-H", "Accept: application/json, text/event-stream",
    "-d", json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "vscode-client", "version": "1.0.0"}
        }
    })
]
res_init = subprocess.run(init_cmd, capture_output=True, text=True)

session_id = None
for line in res_init.stdout.splitlines():
    if line.lower().startswith("mcp-session-id:"):
        session_id = line.split(":", 1)[1].strip()

# 2. tools/list
headers = [
    "-H", f"Authorization: Bearer {token}",
    "-H", "Content-Type: application/json",
    "-H", "Accept: application/json, text/event-stream",
]
if session_id:
    headers.extend(["-H", f"mcp-session-id: {session_id}"])

list_cmd = [
    "curl", "-s", "-X", "POST", "https://www.perplexity.ai/rest/computer/mcp",
    *headers,
    "-d", json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
]
res_list = subprocess.run(list_cmd, capture_output=True, text=True)

tools = []
for line in res_list.stdout.splitlines():
    if line.startswith("data: "):
        try:
            d = json.loads(line[6:])
            tools = d.get("result", {}).get("tools", [])
        except Exception:
            pass

target_json = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/perplexity_discovered_tools.json")
target_json.write_text(json.dumps(tools, indent=2, ensure_ascii=False))

print(f"Total de ferramentas oficiais descobertas: {len(tools)}")
for t in tools:
    name = t.get("name")
    title = t.get("title")
    ro = t.get("annotations", {}).get("readOnlyHint", False)
    ro_str = "Leitura (Sem custo/Sem mutação)" if ro else "Execução / Ação"
    print(f"  • {name:30} | {title:35} | {ro_str}")

