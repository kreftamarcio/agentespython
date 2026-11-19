#!/usr/bin/env python3
"""
gemini_python_bridge.py
================================================================================
👑 SERVIDOR DE ADMINISTRAÇÃO PYTHON & PONTE DE EXECUÇÃO PARA GOOGLE GEMINI
Arquitetura SOTA para Motorola Edge 60 Neo (Android 16 API 36)
Hub de IA Florianópolis - Vale do Silício Brasileiro
================================================================================
"""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict


class GeminiPythonAdminBridge(BaseHTTPRequestHandler):
    """
    Ponte HTTP REST / JSON-RPC ultraleve executada no Python do dispositivo
    para integrar o Google Gemini Mobile com execução de código, telemetria
    de hardware e automação do sistema operacional Android.
    """

    def _set_headers(self, status: int = 200, content_type: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_OPTIONS(self) -> None:
        self._set_headers(200)

    def do_GET(self) -> None:
        if self.path == "/status" or self.path == "/":
            self._handle_status()
        elif self.path == "/telemetry":
            self._handle_telemetry()
        elif self.path == "/gemini/context":
            self._handle_gemini_context()
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Endpoint não encontrado", "path": self.path}).encode("utf-8"))

    def do_POST(self) -> None:
        if self.path == "/exec":
            self._handle_exec()
        elif self.path == "/ast/inspect":
            self._handle_ast_inspect()
        elif self.path == "/admin/command":
            self._handle_admin_command()
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Endpoint POST desconhecido", "path": self.path}).encode("utf-8"))

    def _handle_status(self) -> None:
        self._set_headers(200)
        data = {
            "status": "ONLINE",
            "service": "Gemini-Python Admin Bridge",
            "device": "Motorola Edge 60 Neo (Android 16 API 36)",
            "assistant": "Google Gemini (com.google.android.googlequicksearchbox)",
            "python_executable": sys.executable,
            "python_version": sys.version,
            "platform": sys.platform,
            "pid": os.getpid(),
            "timestamp": time.time(),
            "origin": "Florianópolis, SC, Brasil - Vale do Silício Brasileiro",
        }
        self.wfile.write(json.dumps(data, indent=2).encode("utf-8"))

    def _handle_telemetry(self) -> None:
        self._set_headers(200)
        telemetry: Dict[str, Any] = {
            "timestamp": time.time(),
            "cpu_count": os.cpu_count() or 8,
            "load_avg": list(os.getloadavg()) if hasattr(os, "getloadavg") else [0.0, 0.0, 0.0],
        }

        # Bateria via dumpsys ou arquivo do kernel
        try:
            bat_res = subprocess.run(["dumpsys", "battery"], capture_output=True, text=True, timeout=5)
            if bat_res.returncode == 0:
                telemetry["battery_raw"] = bat_res.stdout.strip()
        except Exception:
            telemetry["battery_raw"] = "N/A"

        self.wfile.write(json.dumps(telemetry, indent=2).encode("utf-8"))

    def _handle_gemini_context(self) -> None:
        self._set_headers(200)
        context = {
            "system_instruction": (
                "Você é o Assistente Gemini Soberano integrado ao ecossistema Python local do Motorola Edge 60 Neo. "
                "Você possui acesso a um servidor local na porta 8765 para inspecionar AST, compilar bytecode "
                "e executar algoritmos matemáticos e científicos diretamente no hardware."
            ),
            "study_mode": "Autodidata em Python & IA com Aceleração ARM64",
            "connected_tools": ["Termux", "Pydroid 3", "DuckDB", "AST Inspector", "PyArrow SIMD"],
            "endpoints": {
                "/exec": "Executa código Python dinâmico via POST com retorno estruturado",
                "/ast/inspect": "Auditoria de árvore sintática abstrata sem efeitos colaterais",
                "/telemetry": "Telemetria térmica e de consumo em tempo real",
            },
        }
        self.wfile.write(json.dumps(context, indent=2).encode("utf-8"))

    def _handle_exec(self) -> None:
        content_length = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_length).decode("utf-8")
        try:
            req = json.loads(post_body)
            code = req.get("code", "")
            if not code.strip():
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": "Código vazio"}).encode("utf-8"))
                return

            # Validação AST pré-execução
            try:
                tree = ast.parse(code)
                ast_valid = True
            except SyntaxError as se:
                self._set_headers(422)
                self.wfile.write(json.dumps({
                    "error": "SyntaxError pré-execução",
                    "details": str(se),
                    "lineno": se.lineno,
                    "offset": se.offset,
                }).encode("utf-8"))
                return

            # Execução isolada em subprocesso
            t0 = time.perf_counter()
            proc = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=req.get("timeout", 15),
            )
            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            self._set_headers(200)
            result = {
                "success": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "elapsed_ms": round(elapsed_ms, 2),
                "ast_nodes": len(tree.body),
            }
            self.wfile.write(json.dumps(result, indent=2).encode("utf-8"))

        except subprocess.TimeoutExpired:
            self._set_headers(408)
            self.wfile.write(json.dumps({"error": "Timeout de execução expirado"}).encode("utf-8"))
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))

    def _handle_ast_inspect(self) -> None:
        content_length = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_length).decode("utf-8")
        try:
            req = json.loads(post_body)
            code = req.get("code", "")
            tree = ast.parse(code)
            
            funcs = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
            imports = [n.names[0].name for n in ast.walk(tree) if isinstance(n, ast.Import)]
            from_imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) if n.module]

            self._set_headers(200)
            self.wfile.write(json.dumps({
                "valid": True,
                "total_nodes": sum(1 for _ in ast.walk(tree)),
                "functions": funcs,
                "classes": classes,
                "imports": imports + from_imports,
            }, indent=2).encode("utf-8"))
        except SyntaxError as se:
            self._set_headers(422)
            self.wfile.write(json.dumps({"valid": False, "syntax_error": str(se)}).encode("utf-8"))
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))

    def _handle_admin_command(self) -> None:
        content_length = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_length).decode("utf-8")
        try:
            req = json.loads(post_body)
            cmd = req.get("command", "")
            
            # Whitelist de comandos seguros de administração
            allowed_prefixes = ["dumpsys", "free", "df", "uname", "uptime", "ps", "getprop"]
            if not any(cmd.strip().startswith(prefix) for prefix in allowed_prefixes):
                self._set_headers(403)
                self.wfile.write(json.dumps({
                    "error": "Comando não autorizado pela política de segurança",
                    "allowed_prefixes": allowed_prefixes,
                }).encode("utf-8"))
                return

            res = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=10)
            self._set_headers(200)
            self.wfile.write(json.dumps({
                "command": cmd,
                "returncode": res.returncode,
                "stdout": res.stdout,
                "stderr": res.stderr,
            }, indent=2).encode("utf-8"))
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))


def run_server(port: int = 8765) -> None:
    """Inicia o servidor de escuta local na interface de loopback."""
    server_address = ("127.0.0.1", port)
    httpd = HTTPServer(server_address, GeminiPythonAdminBridge)
    print(f"[*] Gemini-Python Admin Bridge iniciado em http://127.0.0.1:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Encerrando Gemini-Python Admin Bridge com segurança.")
        httpd.server_close()


if __name__ == "__main__":
    port_arg = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    run_server(port_arg)
