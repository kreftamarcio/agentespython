#!/usr/bin/env python3
"""
authenticate_perplexity_oauth.py
================================
Autenticador OAuth 2.0 PKCE persistente para Perplexity Computer MCP.
- Sem API Key: autenticação oficial via OAuth no navegador.
- Servidor local HTTP em background (porta 8765) com timeout estendido (1h).
- Rota raiz (/) redireciona diretamente para o login se acessada.
- Rota (/callback) captura o code, valida PKCE S256 e obtém o Access Token.
- Injeta o Bearer Token no .vscode/mcp.json e no antigravity/mcp_config.json.
- Dispara automaticamente a aba no navegador via flatpak/xdg-open.
"""

import base64
import hashlib
import http.server
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

PORT = 8765
REDIRECT_URI = f"http://localhost:{PORT}/callback"
REGISTER_URL = "https://www.perplexity.ai/rest/computer/mcp/register"
AUTHORIZE_URL = "https://www.perplexity.ai/rest/computer/mcp/authorize"
TOKEN_URL = "https://www.perplexity.ai/rest/computer/mcp/token"
MCP_ENDPOINT = "https://www.perplexity.ai/rest/computer/mcp"

WORKSPACE_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
VSCODE_MCP_PATH = WORKSPACE_ROOT / ".vscode" / "mcp.json"
ANTIGRAVITY_MCP_PATH = Path("/home/doido/.gemini/antigravity/mcp_config.json")
TOKENS_DIR = Path.home() / ".config" / "perplexity"
TOKENS_FILE = TOKENS_DIR / "mcp_tokens.json"
TOOLS_DISCOVERY_FILE = WORKSPACE_ROOT / "scripts" / "perplexity_discovered_tools.json"


def generate_pkce_pair():
    verifier_bytes = secrets.token_bytes(48)
    code_verifier = base64.urlsafe_b64encode(verifier_bytes).decode("utf-8").rstrip("=")
    digest = hashlib.sha256(code_verifier.encode("utf-8")).digest()
    code_challenge = base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")
    return code_verifier, code_challenge


def get_or_register_client():
    TOKENS_DIR.mkdir(parents=True, exist_ok=True)
    client_cache_file = TOKENS_DIR / "client_registration.json"

    if client_cache_file.exists():
        try:
            cached = json.loads(client_cache_file.read_text(encoding="utf-8"))
            if "client_id" in cached:
                return cached["client_id"]
        except Exception:
            pass

    payload = {
        "client_name": "Antigravity Sovereign MCP",
        "redirect_uris": [REDIRECT_URI, f"http://127.0.0.1:{PORT}/callback"]
    }
    req = urllib.request.Request(
        REGISTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        client_id = data.get("client_id")
        client_cache_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return client_id


def exchange_code_for_token(code: str, client_id: str, code_verifier: str):
    form_data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "client_id": client_id,
        "code_verifier": code_verifier
    }
    encoded_data = urllib.parse.urlencode(form_data).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_URL,
        data=encoded_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def update_vscode_mcp(access_token: str):
    if not VSCODE_MCP_PATH.exists():
        return
    try:
        content = VSCODE_MCP_PATH.read_text(encoding="utf-8")
        data = json.loads(content)
        
        # Injeta o Bearer Token mantendo a especificação oficial
        if "servers" in data and "perplexity-computer" in data["servers"]:
            data["servers"]["perplexity-computer"]["headers"] = {
                "Authorization": f"Bearer {access_token}"
            }
        if "mcpServers" in data and "perplexity-computer" in data["mcpServers"]:
            data["mcpServers"]["perplexity-computer"]["headers"] = {
                "Authorization": f"Bearer {access_token}"
            }
        
        VSCODE_MCP_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"✅ VS Code MCP atualizado com sucesso em: {VSCODE_MCP_PATH}")
    except Exception as exc:
        print(f"⚠️ Erro ao atualizar VS Code MCP: {exc}", file=sys.stderr)


def update_antigravity_mcp(access_token: str):
    if not ANTIGRAVITY_MCP_PATH.exists():
        return
    try:
        content = ANTIGRAVITY_MCP_PATH.read_text(encoding="utf-8")
        data = json.loads(content)
        if "mcpServers" not in data:
            data["mcpServers"] = {}
        
        data["mcpServers"]["perplexity-computer"] = {
            "type": "streamable-http",
            "url": MCP_ENDPOINT,
            "requestOptions": {
                "headers": {
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json, text/event-stream"
                }
            }
        }
        ANTIGRAVITY_MCP_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"✅ Antigravity MCP atualizado com sucesso em: {ANTIGRAVITY_MCP_PATH}")
    except Exception as exc:
        print(f"⚠️ Erro ao atualizar Antigravity MCP: {exc}", file=sys.stderr)


def discover_tools(access_token: str):
    """Descobre as ferramentas reais expostas pelo Perplexity Computer via MCP."""
    print("🔍 Realizando descoberta de ferramentas (tools/list)...")
    init_payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list",
        "params": {}
    }
    req = urllib.request.Request(
        MCP_ENDPOINT,
        data=json.dumps(init_payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            resp_data = resp.read().decode("utf-8")
            print("📦 Resposta do endpoint MCP Perplexity:")
            print(resp_data[:500])
            try:
                tools_json = json.loads(resp_data)
                TOOLS_DISCOVERY_FILE.parent.mkdir(parents=True, exist_ok=True)
                TOOLS_DISCOVERY_FILE.write_text(json.dumps(tools_json, indent=2), encoding="utf-8")
                print(f"✅ Ferramentas descobertas salvas em: {TOOLS_DISCOVERY_FILE}")
            except Exception:
                TOOLS_DISCOVERY_FILE.write_text(resp_data, encoding="utf-8")
    except Exception as exc:
        print(f"ℹ️ Handshake de ferramentas (tools/list) retornou: {exc}")


def launch_browser_tab(url: str):
    env = dict(os.environ)
    if "DISPLAY" not in env:
        env["DISPLAY"] = ":0"
    
    # Tenta flatpak Chrome primeiro para respeitar o ambiente do usuário
    try:
        subprocess.Popen(
            ["flatpak", "run", "com.google.Chrome", url],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print("🌐 Aba aberta diretamente no Google Chrome (Flatpak)!")
        return
    except Exception:
        pass

    try:
        subprocess.Popen(["xdg-open", url], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("🌐 Aba aberta via xdg-open!")
    except Exception as exc:
        print(f"⚠️ Erro ao abrir navegador: {exc}")


def main():
    print("🚀 [Perplexity Computer OAuth Daemon] Inicializando...")
    try:
        client_id = get_or_register_client()
        print(f"🔑 Client ID ativo: {client_id}")
    except Exception as exc:
        print(f"❌ Falha ao obter Client ID: {exc}", file=sys.stderr)
        sys.exit(1)

    code_verifier, code_challenge = generate_pkce_pair()
    state = secrets.token_urlsafe(16)

    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "scope": "asi:query",
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "state": state
    }
    auth_url = f"{AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    print("\n" + "=" * 70)
    print("🔗 LINK OFICIAL DE AUTENTICAÇÃO OAUTH (PERPLEXITY):")
    print(auth_url)
    print("=" * 70 + "\n")

    auth_success_event = threading.Event()
    token_result = {}

    class OAuthCallbackHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_GET(self):
            parsed_path = urllib.parse.urlparse(self.path)
            
            # Se o usuário acessar a raiz ou /login, redireciona para a Perplexity
            if parsed_path.path in ("/", "/login", "/auth"):
                self.send_response(302)
                self.send_header("Location", auth_url)
                self.end_headers()
                return

            if parsed_path.path != "/callback":
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Not Found")
                return

            query = urllib.parse.parse_qs(parsed_path.query)
            received_code = query.get("code", [None])[0]
            received_state = query.get("state", [None])[0]
            received_error = query.get("error", [None])[0]

            if received_error:
                self.send_response(400)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                error_html = f"<h2>Erro na autorizacao: {received_error}</h2>"
                self.wfile.write(error_html.encode("utf-8"))
                return

            if not received_code or received_state != state:
                self.send_response(400)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"<h2>Requisicao invalida ou estado de seguranca divergente.</h2>")
                return

            # Sucesso
            html_content = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Perplexity Computer Conectado</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #0b0f19; color: #f8fafc; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
    .card { background: #161e2e; border: 1px solid #2d3748; border-radius: 16px; padding: 40px 48px; text-align: center; max-width: 520px; box-shadow: 0 25px 50px -12px rgba(0,0,0,0.7); }
    h1 { color: #38bdf8; font-size: 26px; margin: 0 0 16px 0; }
    p { color: #94a3b8; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0; }
    .badge { display: inline-block; background: #059669; color: white; padding: 8px 18px; border-radius: 9999px; font-weight: 600; font-size: 15px; }
    .sub { margin-top: 24px; font-size: 13px; color: #64748b; }
  </style>
</head>
<body>
  <div class="card">
    <h1>🎉 Conexão Autorizada com Sucesso!</h1>
    <p>Sua conta <strong>Perplexity Computer</strong> foi conectada com sucesso via OAuth 2.0 PKCE, sem chave de API.</p>
    <div class="badge">Autenticação 100% Concluída</div>
    <div class="sub">Você já pode fechar esta aba e retornar ao Antigravity IDE / VS Code.</div>
  </div>
</body>
</html>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html_content.encode("utf-8"))

            try:
                tokens = exchange_code_for_token(received_code, client_id, code_verifier)
                token_result.update(tokens)
                TOKENS_FILE.write_text(json.dumps(tokens, indent=2), encoding="utf-8")
                print("🔑 Tokens recebidos e persistidos com sucesso.")
                
                access_token = tokens.get("access_token")
                if access_token:
                    update_vscode_mcp(access_token)
                    update_antigravity_mcp(access_token)
                    discover_tools(access_token)
            except Exception as e:
                print(f"❌ Erro ao trocar código por token: {e}", file=sys.stderr)
            finally:
                auth_success_event.set()

    # Reúsa endereço para evitar 'Address already in use'
    class ReusableServer(http.server.HTTPServer):
        allow_reuse_address = True

    httpd = ReusableServer(("0.0.0.0", PORT), OAuthCallbackHandler)
    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()
    print(f"📡 Servidor OAuth ativo e escutando em: http://0.0.0.0:{PORT} e {REDIRECT_URI}")

    launch_browser_tab(auth_url)

    print("⏳ Servidor aguardando autorização no navegador (timeout estendido: 3600s)...")
    auth_success_event.wait(timeout=3600)

    try:
        httpd.shutdown()
        httpd.server_close()
    except Exception:
        pass

    if token_result.get("access_token"):
        print("🎉 [SUCESSO TOTAL] Perplexity Computer 100% autenticado via OAuth!")
        sys.exit(0)
    else:
        print("⚠️ Processo encerrado.")
        sys.exit(1)


if __name__ == "__main__":
    main()
