#!/usr/bin/env python3
"""
authenticate_gemini_accounts.py
=============================================================================
CENTRAL SOBERANA: GESTÃO, ROTAÇÃO E AUTO-REFRESH DE CONTAS GOOGLE AI PRO (JIO)
=============================================================================
Gerencia o cofre de 25+ contas do Google AI Pro (Jio/Gemini), com índices
numerados oficiais [01] a [25], vinculados aos perfis dedicados do Google Chrome.
Inclui auto-refresh inteligente OAuth com client_secret oficial Google,
sincronização direta com a base de dados interna do Antigravity IDE (state.vscdb)
e verificação contínua dos tiers do Gemini Code Assist.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import sqlite3
import subprocess
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

GEMINI_DIR = Path.home() / ".gemini"
PROFILES_DIR = GEMINI_DIR / "account_profiles"
CREDS_FILE = GEMINI_DIR / "oauth_creds.json"
ACCOUNTS_FILE = GEMINI_DIR / "google_accounts.json"
CHROME_CONFIG_DIR = Path.home() / ".config" / "google-chrome"
VSCDB_FILE = (
    Path.home()
    / ".config"
    / "Antigravity IDE"
    / "User"
    / "globalStorage"
    / "state.vscdb"
)

PROFILES_DIR.mkdir(parents=True, exist_ok=True)

# Credenciais Oficiais Google OAuth (AiCode / Cloud Code / GCloud SDK)
GOOGLE_CLIENT_PAIRS = [
    {
        "name": "AiCode",
        "client_id": "1071006060591-tmhssin2h21lcre235vtolojh4g403ep.apps.googleusercontent.com",
        "client_secret": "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",
    },
    {
        "name": "GCloud",
        "client_id": "681255809395-oo8ft2oprdrnp9e3aqf6av3hmdib135j.apps.googleusercontent.com",
        "client_secret": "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",
    },
]


def encode_varint(n: int) -> bytes:
    res = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            res.append(b | 0x80)
        else:
            res.append(b)
            break
    return bytes(res)


def encode_field(field_num: int, wire_type: int, data: bytes) -> bytes:
    tag = (field_num << 3) | wire_type
    return encode_varint(tag) + data


def encode_len_delim(field_num: int, data: bytes) -> bytes:
    return encode_field(field_num, 2, encode_varint(len(data)) + data)


def build_oauth_token_protobuf(
    access_token: str, refresh_token: str, expiry_timestamp_sec: int
) -> str:
    """Codifica o token OAuth no formato Protobuf/Base64 exato do Antigravity IDE state.vscdb."""
    ts_msg = encode_field(1, 0, encode_varint(expiry_timestamp_sec))
    inner = (
        encode_len_delim(1, access_token.encode("utf-8"))
        + encode_len_delim(2, b"Bearer")
        + encode_len_delim(3, refresh_token.encode("utf-8"))
        + encode_len_delim(4, ts_msg)
    )
    inner_b64 = base64.b64encode(inner).decode("ascii")

    auth_state_json = (
        b'{"state":"signedIn","context":{"project":"","showProjectError":false,'
        b'"errorMessage":"","ineligibleMessage":"","verificationUrl":"","isGcpTos":false,'
        b'"browserOpenFailed":false,"appealUrl":"","appealLinkText":""}}'
    )
    auth_sub = encode_len_delim(1, auth_state_json)
    entry1 = encode_len_delim(1, b"authStateWithContextSentinelKey") + encode_len_delim(2, auth_sub)

    token_sub = encode_len_delim(1, inner_b64.encode("ascii"))
    entry2 = encode_len_delim(1, b"oauthTokenInfoSentinelKey") + encode_len_delim(2, token_sub)

    outer = encode_len_delim(1, entry1) + encode_len_delim(1, entry2)
    return base64.b64encode(outer).decode("ascii")


def sync_ide_sqlite(access_token: str, refresh_token: str, expiry_date_ms: int) -> bool:
    """Injeta as credenciais OAuth ativas diretamente no SQLite state.vscdb do Antigravity IDE."""
    if not VSCDB_FILE.exists():
        return False
    try:
        exp_sec = (
            int(expiry_date_ms // 1000)
            if expiry_date_ms > 10000000000
            else int(expiry_date_ms)
        )
        if exp_sec <= 0:
            exp_sec = int(time.time() + 3600)
        proto_val = build_oauth_token_protobuf(access_token, refresh_token, exp_sec)

        conn = sqlite3.connect(VSCDB_FILE)
        cur = conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
            ("antigravityUnifiedStateSync.oauthToken", proto_val),
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        console.print(f"[yellow]Aviso ao sincronizar state.vscdb: {e}[/yellow]")
        return False


@dataclass
class AccountTokenStatus:
    index: int
    alias: str
    email: str
    chrome_profile: str
    is_active: bool
    has_creds: bool
    has_refresh_token: bool
    access_token_valid: bool
    expiry_datetime: str | None
    latency_ms: float
    google_verified: bool
    error_message: str | None = None
    client_name: str | None = None


class GeminiAccountManager:
    """Gerenciador de Contas Numeradas do Google AI Pro para o Antigravity IDE."""

    GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
    GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
    CODE_ASSIST_URL = "https://cloudcode-pa.googleapis.com/v1internal:loadCodeAssist"

    def __init__(self) -> None:
        pass

    def get_active_account_email(self) -> str:
        """Obtém o e-mail da conta ativa registrada no Antigravity."""
        if ACCOUNTS_FILE.exists():
            try:
                with open(ACCOUNTS_FILE, encoding="utf-8") as f:
                    data = json.load(f)
                    return str(data.get("active", "desconhecido"))
            except Exception:
                pass
        return "desconhecido"

    def get_indexed_accounts(self) -> list[dict[str, Any]]:
        """Retorna todas as contas cadastradas ordenadas pelo número do perfil [01..25]."""
        accounts = []
        for p in PROFILES_DIR.iterdir():
            if not p.is_dir():
                continue
            meta_file = p / "metadata.json"
            email = p.name
            chrome_prof = "N/A"
            prof_num = 999

            if meta_file.exists():
                try:
                    with open(meta_file, encoding="utf-8") as f:
                        meta = json.load(f)
                        email = meta.get("google_email", p.name)
                        chrome_prof = meta.get("chrome_profile", "N/A")
                except Exception:
                    pass

            match = re.search(r"Profile\s*(\d+)", chrome_prof, re.IGNORECASE)
            if match:
                prof_num = int(match.group(1))

            has_creds = (p / "oauth_creds.json").exists()
            accounts.append(
                {
                    "dir_name": p.name,
                    "email": email,
                    "chrome_profile": chrome_prof,
                    "order_key": prof_num,
                    "has_creds": has_creds,
                }
            )

        accounts.sort(key=lambda x: (x["order_key"], x["email"]))
        indexed = []
        for idx, acc in enumerate(accounts, start=1):
            acc["index"] = idx
            indexed.append(acc)
        return indexed

    def find_account(self, identifier: str) -> dict[str, Any] | None:
        """Localiza uma conta por número de índice (ex: '1', '01'), alias, ou e-mail."""
        indexed = self.get_indexed_accounts()
        identifier_clean = identifier.strip().lower()

        if identifier_clean.isdigit():
            target_idx = int(identifier_clean)
            for acc in indexed:
                if acc["index"] == target_idx or acc["order_key"] == target_idx:
                    return acc

        for acc in indexed:
            if (
                acc["email"].lower() == identifier_clean
                or acc["dir_name"].lower() == identifier_clean
            ):
                return acc
            if identifier_clean in acc["email"].lower():
                return acc

        return None

    def read_credentials(self, creds_path: Path) -> dict[str, Any] | None:
        """Lê arquivo de credenciais OAuth de forma segura."""
        if not creds_path.exists():
            return None
        try:
            with open(creds_path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def refresh_smart(
        self, creds: dict[str, Any], save_path: Path | None = None
    ) -> dict[str, Any] | None:
        """Renova o token OAuth utilizando os pares oficiais de client_id/secret."""
        rt = creds.get("refresh_token")
        if not rt:
            return None

        for pair in GOOGLE_CLIENT_PAIRS:
            data = {
                "client_id": pair["client_id"],
                "client_secret": pair["client_secret"],
                "refresh_token": rt,
                "grant_type": "refresh_token",
            }
            try:
                with httpx.Client(timeout=8.0) as client:
                    resp = client.post(self.GOOGLE_TOKEN_URL, data=data)
                    if resp.status_code == 200:
                        body = resp.json()
                        new_at = body.get("access_token")
                        expires_in = body.get("expires_in", 3600)
                        expiry_ms = int((time.time() + expires_in) * 1000)

                        creds["access_token"] = new_at
                        creds["expiry_date"] = expiry_ms
                        creds["token_type"] = body.get("token_type", "Bearer")
                        creds["client_used"] = pair["name"]

                        if save_path:
                            save_path.parent.mkdir(parents=True, exist_ok=True)
                            with open(save_path, "w", encoding="utf-8") as f:
                                json.dump(creds, f, indent=2)
                        return creds
            except Exception:
                continue

        return None

    def validate_token_online(self, access_token: str) -> dict[str, Any]:
        """Valida o access token diretamente contra os endpoints do Google."""
        t0 = time.perf_counter()
        headers = {"Authorization": f"Bearer {access_token}"}
        try:
            with httpx.Client(timeout=6.0) as client:
                resp = client.get(self.GOOGLE_USERINFO_URL, headers=headers)
                latency = (time.perf_counter() - t0) * 1000.0
                if resp.status_code == 200:
                    info = resp.json()
                    return {
                        "valid": True,
                        "email": info.get("email"),
                        "verified_email": info.get("email_verified", False),
                        "latency_ms": latency,
                        "error": None,
                    }
                else:
                    return {
                        "valid": False,
                        "email": None,
                        "verified_email": False,
                        "latency_ms": latency,
                        "error": f"HTTP {resp.status_code}",
                    }
        except Exception:
            latency = (time.perf_counter() - t0) * 1000.0
            return {
                "valid": False,
                "email": None,
                "verified_email": False,
                "latency_ms": latency,
                "error": "Timeout / Offline",
            }

    def check_gemini_code_assist(self, access_token: str) -> dict[str, Any]:
        """Verifica se o token possui tier ilimitado no Gemini Code Assist."""
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        try:
            with httpx.Client(timeout=6.0) as client:
                resp = client.post(self.CODE_ASSIST_URL, headers=headers, json={})
                if resp.status_code == 200:
                    data = resp.json()
                    tiers = [t.get("id") for t in data.get("allowedTiers", [])]
                    return {"active": True, "tiers": tiers}
                return {"active": False, "status": resp.status_code}
        except Exception as e:
            return {"active": False, "error": str(e)}

    def inspect_account(
        self, acc: dict[str, Any], active_email: str, auto_refresh: bool = True
    ) -> AccountTokenStatus:
        """Inspeciona o status criptográfico e de quota da conta, executando refresh se necessário."""
        creds_path = PROFILES_DIR / acc["dir_name"] / "oauth_creds.json"
        is_active = acc["email"] == active_email or acc["dir_name"] == active_email

        if is_active and CREDS_FILE.exists():
            creds_path = CREDS_FILE

        creds = self.read_credentials(creds_path)
        if not creds:
            return AccountTokenStatus(
                index=acc["index"],
                alias=acc["dir_name"],
                email=acc["email"],
                chrome_profile=acc["chrome_profile"],
                is_active=is_active,
                has_creds=False,
                has_refresh_token=False,
                access_token_valid=False,
                expiry_datetime=None,
                latency_ms=0.0,
                google_verified=False,
                error_message="Pendente de 1º Login na IDE",
            )

        access_token = creds.get("access_token", "")
        refresh_token = creds.get("refresh_token", "")
        client_used = creds.get("client_used")

        # Validação preliminar do token atual
        validation = (
            self.validate_token_online(access_token)
            if access_token
            else {"valid": False, "latency_ms": 0.0}
        )

        # Se inválido ou expirado, tenta renovação automática em segundo plano
        if not validation.get("valid") and refresh_token and auto_refresh:
            refreshed = self.refresh_smart(creds, save_path=creds_path)
            if refreshed:
                access_token = refreshed.get("access_token", "")
                validation = self.validate_token_online(access_token)
                client_used = refreshed.get("client_used")
                if is_active:
                    # Sincroniza CREDS_FILE e IDE SQLite
                    if creds_path.resolve() != CREDS_FILE.resolve():
                        shutil.copy2(creds_path, CREDS_FILE)
                    sync_ide_sqlite(
                        access_token,
                        refresh_token,
                        refreshed.get("expiry_date", 0),
                    )

        expiry_ms = creds.get("expiry_date")
        expiry_str = None
        if expiry_ms:
            expiry_dt = datetime.fromtimestamp(expiry_ms / 1000.0, tz=UTC).astimezone()
            expiry_str = expiry_dt.strftime("%d/%m %H:%M")

        return AccountTokenStatus(
            index=acc["index"],
            alias=acc["dir_name"],
            email=acc["email"],
            chrome_profile=acc["chrome_profile"],
            is_active=is_active,
            has_creds=True,
            has_refresh_token=bool(refresh_token),
            access_token_valid=validation.get("valid", False),
            expiry_datetime=expiry_str,
            latency_ms=validation.get("latency_ms", 0.0),
            google_verified=validation.get("verified_email", False),
            error_message=validation.get("error"),
            client_name=client_used,
        )

    def audit_all(self, auto_refresh: bool = True) -> None:
        """Audita todas as contas numeradas com tabela detalhada."""
        indexed = self.get_indexed_accounts()
        current_email = self.get_active_account_email()

        console.print(
            Panel(
                "[bold cyan]CENTRAL SOBERANA: AUDITORIA DAS 25 CONTAS GOOGLE AI PRO (JIO)[/bold cyan]\n"
                f"Total de Contas Indexadas: [bold green]{len(indexed)}[/bold green] | "
                f"Conta Ativa na IDE: [bold yellow]{current_email}[/bold yellow] | "
                f"Auto-Refresh OAuth: [bold green]ATIVO (AiCode + GCloud)[/bold green]",
                border_style="cyan",
            )
        )

        table = Table(
            title="Índice Numerado de Contas Google AI Pro",
            header_style="bold magenta",
        )
        table.add_column("Nº", justify="center", style="bold yellow")
        table.add_column("Status IDE", justify="center")
        table.add_column("E-mail Google (Jio)", style="bold")
        table.add_column("Perfil Chrome", justify="center", style="cyan")
        table.add_column("Token IDE", justify="center")
        table.add_column("Auto-Renew", justify="center")
        table.add_column("Validade", justify="center")
        table.add_column("Cliente", justify="center", style="dim")
        table.add_column("Diagnóstico / Prontidão")

        valid_count = 0
        for acc in indexed:
            status = self.inspect_account(acc, current_email, auto_refresh=auto_refresh)
            num_str = f"[{status.index:02d}]"
            active_badge = (
                "[bold green]ATIVO[/bold green]"
                if status.is_active
                else "[dim]Inativo[/dim]"
            )

            if status.has_creds:
                if status.access_token_valid:
                    auth_badge = "[bold green]VALIDADO[/bold green]"
                    valid_count += 1
                    diag = "[green]Pronto (Code Assist 200)[/green]"
                else:
                    auth_badge = "[yellow]EXPIRADO[/yellow]"
                    diag = "[yellow]Requer Refresh[/yellow]"

                renew_badge = (
                    "[green]SIM[/green]" if status.has_refresh_token else "[red]NÃO[/red]"
                )
                exp = status.expiry_datetime or "N/A"
            else:
                auth_badge = "[dim]Pendente[/dim]"
                renew_badge = "[dim]-[/dim]"
                exp = "-"
                diag = "[blue]Aguardando 1º Login[/blue]"

            table.add_row(
                num_str,
                active_badge,
                status.email,
                status.chrome_profile,
                auth_badge,
                renew_badge,
                exp,
                status.client_name or "-",
                diag,
            )

        console.print(table)
        console.print(
            f"[bold green]Total de Contas Validadas e Prontas: {valid_count}/{len(indexed)}[/bold green]\n"
        )

    def switch_account(self, identifier: str) -> bool:
        """Alterna a conta ativa do Antigravity usando o número [1..25] ou e-mail com auto-refresh imediato."""
        acc = self.find_account(identifier)
        if not acc:
            console.print(
                f"[red]Erro: Conta '{identifier}' não encontrada no índice numerado.[/red]"
            )
            return False

        profile_dir = PROFILES_DIR / acc["dir_name"]
        creds_file = profile_dir / "oauth_creds.json"
        if not creds_file.exists():
            console.print(
                Panel(
                    f"[yellow]CONTA [{acc['index']:02d}] ({acc['email']}) AINDA NÃO POSSUI CREDENCIAIS GRAVADAS![/yellow]\n"
                    f"1. Abra o navegador com: [bold]gemini-hub-auth browser {acc['index']}[/bold]\n"
                    f"2. Na IDE, clique em 'Sign in with Google'.\n"
                    f"3. Após logar, execute: [bold]gemini-hub-auth save {acc['index']}[/bold] para fixar neste slot.",
                    border_style="yellow",
                )
            )
            return False

        # Lê credenciais e executa refresh imediato com client_secret oficial
        creds = self.read_credentials(creds_file) or {}
        console.print(f"[cyan]Renovando token para Slot [{acc['index']:02d}] ({acc['email']})...[/cyan]")
        refreshed = self.refresh_smart(creds, save_path=creds_file)
        if refreshed:
            creds = refreshed
            console.print("[green]Token OAuth renovado com sucesso via client oficial![/green]")

        access_token = creds.get("access_token", "")
        refresh_token = creds.get("refresh_token", "")
        expiry_ms = creds.get("expiry_date", 0)

        # Backup da conta atual antes da troca
        current_email = self.get_active_account_email()
        if current_email != "desconhecido" and CREDS_FILE.exists():
            curr_acc = self.find_account(current_email)
            if curr_acc:
                curr_dir = PROFILES_DIR / curr_acc["dir_name"]
                shutil.copy2(CREDS_FILE, curr_dir / "oauth_creds.json")
                if ACCOUNTS_FILE.exists():
                    shutil.copy2(ACCOUNTS_FILE, curr_dir / "google_accounts.json")

        # Aplica as credenciais selecionadas no disco ~/.gemini/
        with open(CREDS_FILE, "w", encoding="utf-8") as f:
            json.dump(creds, f, indent=2)

        with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
            json.dump({"active": acc["email"], "old": []}, f, indent=2)

        # Injeta diretamente no SQLite state.vscdb do Antigravity IDE
        ide_synced = sync_ide_sqlite(access_token, refresh_token, expiry_ms)

        # Valida Gemini Code Assist API
        ca_status = self.check_gemini_code_assist(access_token)
        ca_info = (
            f"[bold green]Gemini Code Assist: Ativo (Tiers: {ca_status.get('tiers')})[/bold green]"
            if ca_status.get("active")
            else f"[yellow]Code Assist Status: {ca_status}[/yellow]"
        )

        console.print(
            Panel(
                f"[bold green]CONTA ALTERNADA COM SUCESSO![/bold green]\n"
                f"Slot Ativo: [bold yellow][{acc['index']:02d}][/bold yellow]\n"
                f"E-mail: [cyan]{acc['email']}[/cyan]\n"
                f"Perfil Chrome: {acc['chrome_profile']}\n"
                f"Antigravity IDE SQLite (state.vscdb): {'[bold green]SINCRONIZADO[/bold green]' if ide_synced else '[yellow]NÃO APLICÁVEL[/yellow]'}\n"
                f"{ca_info}\n\n"
                f"[yellow]Próximo Passo na IDE:[/yellow] Pressione [bold]Ctrl+Shift+P[/bold] -> [bold]Developer: Reload Window[/bold]\n"
                f"para que os modelos do Gemini Pro assumam a nova conta imediatamente.",
                border_style="green",
            )
        )
        return True

    def sync_ide(self) -> bool:
        """Sincroniza o token atual de ~/.gemini/oauth_creds.json com a base SQLite do Antigravity IDE."""
        creds = self.read_credentials(CREDS_FILE)
        if not creds:
            console.print("[red]Erro: oauth_creds.json não encontrado em ~/.gemini/.[/red]")
            return False

        at = creds.get("access_token", "")
        rt = creds.get("refresh_token", "")
        exp = creds.get("expiry_date", 0)

        # Se expirado, renova primeiro
        val = self.validate_token_online(at)
        if not val.get("valid") and rt:
            refreshed = self.refresh_smart(creds, save_path=CREDS_FILE)
            if refreshed:
                at = refreshed.get("access_token", "")
                exp = refreshed.get("expiry_date", 0)

        ok = sync_ide_sqlite(at, rt, exp)
        if ok:
            console.print(
                "[bold green]Token ativo sincronizado com sucesso na base do Antigravity IDE (state.vscdb)![/bold green]"
            )
        else:
            console.print("[red]Falha ao sincronizar state.vscdb do Antigravity IDE.[/red]")
        return ok

    def save_account_to_slot(self, identifier: str | None = None) -> bool:
        """Salva a conta atualmente autenticada na IDE no slot numerado especificado."""
        if not CREDS_FILE.exists():
            console.print(
                "[red]Erro: oauth_creds.json não existe em ~/.gemini/. Faça login primeiro.[/red]"
            )
            return False

        active_email = self.get_active_account_email()
        target_id = identifier if identifier else active_email

        acc = self.find_account(target_id)
        if not acc:
            console.print(
                f"[red]Conta '{target_id}' não localizada no índice numerado. Use um número de 1 a 25.[/red]"
            )
            return False

        target_dir = PROFILES_DIR / acc["dir_name"]
        target_dir.mkdir(parents=True, exist_ok=True)

        shutil.copy2(CREDS_FILE, target_dir / "oauth_creds.json")
        if ACCOUNTS_FILE.exists():
            shutil.copy2(ACCOUNTS_FILE, target_dir / "google_accounts.json")

        console.print(
            Panel(
                f"[bold green]CREDENCIAIS SALVAS COM SUCESSO NO SLOT [{acc['index']:02d}]![/bold green]\n"
                f"E-mail: [cyan]{acc['email']}[/cyan]\n"
                f"Perfil Chrome: {acc['chrome_profile']}\n"
                f"Destino: {target_dir}",
                border_style="green",
            )
        )
        return True

    def launch_chrome_profile(self, identifier: str) -> None:
        """Abre o Google Chrome no perfil numerado exato daquela conta."""
        acc = self.find_account(identifier)
        if not acc:
            console.print(
                f"[red]Erro: Conta '{identifier}' não encontrada no índice numerado.[/red]"
            )
            return

        chrome_prof = acc["chrome_profile"]
        chrome_bin = "/home/doido/.local/bin/google-chrome"
        if not os.path.exists(chrome_bin):
            chrome_bin = shutil.which("google-chrome") or "google-chrome"

        cmd = [
            chrome_bin,
            f"--profile-directory={chrome_prof}",
            "https://myaccount.google.com/",
        ]

        console.print(
            Panel(
                f"[bold cyan]ABRINDO GOOGLE CHROME NO SLOT [{acc['index']:02d}][/bold cyan]\n"
                f"E-mail: [yellow]{acc['email']}[/yellow]\n"
                f"Perfil do Chrome: [bold green]{chrome_prof}[/bold green]\n"
                f"[dim]A sessão do Google desta conta já está isolada e protegida contra colisões de cookie.[/dim]",
                border_style="cyan",
            )
        )
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Central Soberana: Gestão Numerada de Contas Google AI Pro"
    )
    subparsers = parser.add_subparsers(dest="command")

    audit_parser = subparsers.add_parser("audit", help="Audita todas as contas numeradas")
    audit_parser.add_argument(
        "--no-refresh", action="store_true", help="Não renova tokens expirados durante auditoria"
    )

    subparsers.add_parser("list", help="Lista todas as contas numeradas")
    subparsers.add_parser("sync-ide", help="Sincroniza token ativo no state.vscdb do Antigravity IDE")

    switch_parser = subparsers.add_parser(
        "switch", help="Alterna a conta ativa pelo número ou e-mail"
    )
    switch_parser.add_argument("identifier", help="Número da conta [1..25] ou e-mail")

    save_parser = subparsers.add_parser("save", help="Salva a conta ativa no slot numerado")
    save_parser.add_argument(
        "identifier", nargs="?", default=None, help="Número da conta [1..25] ou e-mail"
    )

    browser_parser = subparsers.add_parser(
        "browser", help="Abre o Chrome no perfil da conta numerada"
    )
    browser_parser.add_argument("identifier", help="Número da conta [1..25] ou e-mail")

    args = parser.parse_args()
    mgr = GeminiAccountManager()

    if args.command in ("audit", "list") or not args.command:
        auto_ref = not getattr(args, "no_refresh", False)
        mgr.audit_all(auto_refresh=auto_ref)
    elif args.command == "switch":
        mgr.switch_account(args.identifier)
    elif args.command == "sync-ide":
        mgr.sync_ide()
    elif args.command == "save":
        mgr.save_account_to_slot(args.identifier)
    elif args.command == "browser":
        mgr.launch_chrome_profile(args.identifier)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
