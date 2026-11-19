#!/usr/bin/env python3
"""
⚡ CLICKUP BRAIN COPILOT BRIDGE (Antigravity & ClickUp Brain Duo-Agent)
Permite ao Antigravity IDE, agentes autônomos e ao desenvolvedor conversarem
em tempo real com a IA do ClickUp Brain (User -4) via MCP Hosted Server.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

from pathlib import Path

import duckdb

HUB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ID = '90182843468'
CHANNEL_ID = '2kzn1z2c-2378'


def _load_token() -> str:
    tok = os.getenv("CLICKUP_API_KEY", "").strip()
    if tok:
        return tok
    env_p = HUB_ROOT / ".env"
    if env_p.is_file():
        for line in env_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("CLICKUP_API_KEY="):
                val = line.strip().split("=", 1)[1].strip().strip("\"'")
                if val:
                    return val
    cfg = Path.home() / ".gemini/antigravity/mcp_config.json"
    if cfg.is_file():
        try:
            auth = json.loads(cfg.read_text()).get("mcpServers", {}).get("clickup", {}).get("headers", {}).get("Authorization", "")
            if auth.startswith("Bearer "):
                return auth[7:].strip()
        except Exception:
            pass
    return ""


TOKEN = _load_token()
MCP_ENDPOINT = 'https://mcp.clickup.com/mcp'
LOCAL_PROXY_ENDPOINT = os.getenv("CLICKUP_BRAIN_PROXY_URL", "http://127.0.0.1:8123/v1/chat/completions")
DB_PATH = str(HUB_ROOT / 'data/clickup_lightspeed.duckdb')


def call_mcp(tool_name: str, arguments: dict):
    req = urllib.request.Request(
        MCP_ENDPOINT,
        data=json.dumps({
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': tool_name,
                'arguments': arguments
            }
        }).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {TOKEN}',
            'Content-Type': 'application/json',
            'Accept': 'application/json, text/event-stream'
        }
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read().decode('utf-8')
        lines = [line[6:] for line in data.splitlines() if line.startswith('data: ')]
        if lines:
            return json.loads(lines[-1])
        return json.loads(data)


def _try_local_proxy(prompt: str, timeout: int) -> str | None:
    req = urllib.request.Request(
        LOCAL_PROXY_ENDPOINT,
        data=json.dumps({
            'model': 'clickup-brain-sota',
            'messages': [{'role': 'user', 'content': prompt}],
            'stream': False,
        }).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
    )
    try:
        with urllib.request.urlopen(req, timeout=max(30, timeout)) as resp:
            obj = json.loads(resp.read().decode('utf-8'))
            choices = obj.get('choices') or []
            if choices:
                return choices[0].get('message', {}).get('content', '')
    except Exception:
        return None
    return None


def _delete_ephemeral(msg_id: str) -> None:
    if not msg_id or os.getenv("CLICKUP_BRAIN_EPHEMERAL", "1").strip().lower() in ("0", "false", "no"):
        return
    try:
        call_mcp('clickup_delete_chat_message', {'message_id': msg_id, 'workspace_id': WORKSPACE_ID})
    except Exception:
        pass


def ask_clickup_brain(prompt: str, timeout: int = 25, verbose: bool = False) -> str:
    """Envia um prompt ao ClickUp Brain (fast-path :8123 ou MCP efemero sem bloat)."""
    proxied = _try_local_proxy(prompt, timeout)
    if proxied:
        salvar_cache_duckdb(f"proxy_{int(time.time()*1000)}", prompt, proxied)
        return proxied

    if verbose:
        print(f"[*] Enviando prompt ao ClickUp Brain (Canal: {CHANNEL_ID})...")

    send_args = {
        'channel_id': CHANNEL_ID,
        'workspace_id': WORKSPACE_ID,
        'content': prompt
    }

    send_res = call_mcp('clickup_send_chat_message', send_args)
    if 'result' not in send_res or send_res.get('result', {}).get('isError'):
        err = send_res.get('result', {}).get('content', [{}])[0].get('text', str(send_res))
        raise RuntimeError(f"Erro ao enviar mensagem para ClickUp Brain: {err}")

    sc = send_res['result'].get('structuredContent')
    if isinstance(sc, dict) and sc.get('message_id'):
        msg_id = sc['message_id']
    else:
        content_raw = send_res['result']['content'][0]['text']
        msg_id = json.loads(content_raw).get('message_id')
    if not msg_id:
        raise RuntimeError(f"Não foi possível obter message_id da mensagem enviada: {send_res}")

    if verbose:
        print(f"[✓] Mensagem despachada com ID: {msg_id}. Aguardando resposta do Brain AI (User -4)...")

    start_time = time.time()
    schedule = (0.4, 0.5, 0.75, 1.0, 1.5)
    attempt = 0
    try:
        while time.time() - start_time < timeout:
            time.sleep(schedule[min(attempt, len(schedule) - 1)])
            attempt += 1
            reply_res = call_mcp('clickup_get_chat_message_replies', {
                'message_id': msg_id,
                'workspace_id': WORKSPACE_ID,
                'limit': 10
            })

            if 'result' in reply_res and not reply_res['result'].get('isError'):
                data = reply_res['result'].get('structuredContent')
                if not isinstance(data, dict):
                    data = json.loads(reply_res['result']['content'][0]['text'])
                replies = data.get('replies', [])
                for rep in replies:
                    if str(rep.get('user_id')) == '-4':
                        brain_reply = rep.get('content', '')
                        salvar_cache_duckdb(msg_id, prompt, brain_reply)
                        return brain_reply

        # Se timeout esgotar
        return f"[Aviso] ClickUp Brain processou o prompt (Msg ID: {msg_id}), mas a resposta na thread não foi capturada em {timeout}s."
    finally:
        _delete_ephemeral(msg_id)

def salvar_cache_duckdb(msg_id: str, prompt: str, reply: str):
    try:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = duckdb.connect(DB_PATH)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS clickup_brain_dialogues (
                message_id VARCHAR PRIMARY KEY,
                prompt VARCHAR,
                brain_reply VARCHAR,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            INSERT OR REPLACE INTO clickup_brain_dialogues (message_id, prompt, brain_reply, timestamp)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """, (msg_id, prompt, reply))
        conn.close()
    except Exception:
        pass

def main():
    parser = argparse.ArgumentParser(description="Ponte de Comunicação Antigravity <-> ClickUp Brain AI")
    parser.add_argument("prompt", nargs="+", help="Texto da pergunta ou comando para a IA do Brain")
    parser.add_argument("--timeout", type=int, default=25, help="Tempo máximo de espera em segundos")
    parser.add_argument("--verbose", "-v", action="store_true", help="Modo verboso com telemetria")
    args = parser.parse_args()
    
    full_prompt = " ".join(args.prompt)
    try:
        resposta = ask_clickup_brain(full_prompt, timeout=args.timeout, verbose=args.verbose)
        print(resposta)
    except Exception as e:
        print(f"[Erro Bridge]: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()

