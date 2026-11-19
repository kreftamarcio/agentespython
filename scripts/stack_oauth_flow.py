#!/usr/bin/env python3
"""⚡ Stack Internal Sovereign OAuth & MCP Authenticator (RFC 8628 Device Flow & Token Manager).

Autenticação automática sem fricção para Stack Internal Sovereign MCP Server.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
ENV_PATH = HUB_ROOT / ".env"
CLIENT_ID = "client_01M6JC4BXN8MCZCE6VPM81Z7N7"
AUTH_SERVER = "https://auth.stackinternal.com"
TOKEN_ENDPOINT = f"{AUTH_SERVER}/oauth2/token"
DEVICE_ENDPOINT = f"{AUTH_SERVER}/oauth2/device_authorization"
MCP_ENDPOINT = "https://mcp.eu.stackinternal.com"


def update_env(updates: dict[str, str]):
    env_content = ""
    if ENV_PATH.exists():
        env_content = ENV_PATH.read_text(encoding="utf-8")

    lines = env_content.splitlines()
    new_lines = []
    seen = set()

    for line in lines:
        matched = False
        for k in updates:
            if line.startswith(f"{k}="):
                new_lines.append(f'{k}="{updates[k]}"')
                seen.add(k)
                matched = True
                break
        if not matched:
            new_lines.append(line)

    for k, v in updates.items():
        if k not in seen:
            new_lines.append(f'{k}="{v}"')

    ENV_PATH.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    print(f"✅ Atualizado .env com chaves: {list(updates.keys())}")


def poll_device_code(device_code: str, interval: int = 5, timeout: int = 300) -> dict | None:
    print(f"⏳ Aguardando aprovação no navegador (timeout: {timeout}s)...")
    start = time.time()
    while time.time() - start < timeout:
        time.sleep(interval)
        data = urllib.parse.urlencode({
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            "client_id": CLIENT_ID,
            "device_code": device_code,
        }).encode("utf-8")

        req = urllib.request.Request(
            TOKEN_ENDPOINT,
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "AgentesPower-SovereignStack/2026",
            },
        )

        try:
            with urllib.request.urlopen(req) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                print("\n🎉 AUTENTICAÇÃO OAUTH CONCLUÍDA COM SUCESSO!")
                return res
        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8")
            try:
                err_json = json.loads(err_body)
                err_code = err_json.get("error", "")
                if err_code == "authorization_pending":
                    print(".", end="", flush=True)
                    continue
                elif err_code == "slow_down":
                    time.sleep(interval)
                    continue
                else:
                    print(f"\n❌ Erro na autorização: {err_json}")
                    return None
            except Exception:
                print(f"\n❌ Erro HTTP {err.code}: {err_body}")
                return None
    print("\n⏰ Timeout expirado!")
    return None


def verify_mcp(access_token: str) -> bool:
    print(f"\n⚡ Verificando MCP Server ({MCP_ENDPOINT})...")
    payload = json.dumps({
        "jsonrpc": "2.0",
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "clientInfo": {"name": "AgentesPower-Sovereign", "version": "1.0.0"},
            "capabilities": {},
        },
        "id": 1,
    }).encode("utf-8")

    req = urllib.request.Request(
        MCP_ENDPOINT,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token}",
            "User-Agent": "AgentesPower-SovereignStack/2026",
        },
    )

    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print(f"✅ Resposta MCP: {json.dumps(data, indent=2)}")
            return True
    except Exception as exc:
        print(f"⚠️ Erro ao validar MCP com token: {exc}")
        return False


def main():
    device_code = sys.argv[1] if len(sys.argv) > 1 else None
    if not device_code:
        # Request new device code
        data = urllib.parse.urlencode({
            "client_id": CLIENT_ID,
            "scope": "openid profile email offline_access",
        }).encode("utf-8")
        req = urllib.request.Request(
            DEVICE_ENDPOINT,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        with urllib.request.urlopen(req) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            device_code = res["device_code"]
            user_code = res["user_code"]
            url = res["verification_uri_complete"]
            print(f"🔗 Abra no navegador: {url}")
            print(f"🔑 Código: {user_code}")

    res = poll_device_code(device_code)
    if res and "access_token" in res:
        access_token = res["access_token"]
        refresh_token = res.get("refresh_token", "")
        expires_in = res.get("expires_in", 3600)
        update_env({
            "STACK_INTERNAL_CLIENT_ID": CLIENT_ID,
            "STACK_INTERNAL_ACCESS_TOKEN": access_token,
            "STACK_INTERNAL_REFRESH_TOKEN": refresh_token,
            "STACK_INTERNAL_TOKEN": access_token,
            "STACK_INTERNAL_EXPIRES_AT": str(int(time.time()) + expires_in),
        })
        verify_mcp(access_token)


if __name__ == "__main__":
    main()
