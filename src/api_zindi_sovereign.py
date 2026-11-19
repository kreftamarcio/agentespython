#!/usr/bin/env python3
"""⚡ Zindi Sovereign REST API & Automation Gateway (2026 SOTA).

Porta Local: 8125 (http://127.0.0.1:8125)
Documentação Swagger/OpenAPI: http://127.0.0.1:8125/docs

Serviço de alta performance para a plataforma Zindi:
- Autenticação e gestão de tokens dinâmicos
- Radar de competições, premiações em USD/EUR e pontos
- Consulta de Leaderboard e métricas em tempo real
- Submissão automatizada de previsões com verificação
- Inscrição em competições e checagem de limites diários
"""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path

import requests
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ZindiSovereignAPI")

HUB_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = HUB_ROOT / ".env"

BASE_API = "https://api.zindi.africa/v1/competitions"
DEFAULT_HEADERS = {
    "authority": "api.zindi.africa",
    "accept": "application/json, text/plain, */*",
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "origin": "https://zindi.africa",
    "referer": "https://zindi.africa/competitions",
}


def load_env_token() -> str:
    token = os.environ.get("ZINDI_AUTH_TOKEN", "")
    if not token and ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                if line.startswith("ZINDI_AUTH_TOKEN="):
                    token = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    return token


def save_env_token(token: str):
    token = token.strip()
    os.environ["ZINDI_AUTH_TOKEN"] = token
    lines = []
    found = False
    if ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                if line.startswith("ZINDI_AUTH_TOKEN="):
                    lines.append(f'ZINDI_AUTH_TOKEN="{token}"\n')
                    found = True
                else:
                    lines.append(line)
    if not found:
        lines.append(f'ZINDI_AUTH_TOKEN="{token}"\n')
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.writelines(lines)
    logger.info("ZINDI_AUTH_TOKEN atualizado no .env com sucesso.")


# ==============================================================================
# Modelos Pydantic
# ==============================================================================
class LoginRequest(BaseModel):
    username: str = Field(..., description="E-mail ou nome de usuário da Zindi")
    password: str = Field(..., description="Senha da conta Zindi")


class TokenRequest(BaseModel):
    auth_token: str = Field(..., description="Token de autenticação da Zindi (zus.v1...)")


class SubmitRequest(BaseModel):
    filepath: str = Field(..., description="Caminho absoluto do arquivo CSV de submissão")
    comment: str = Field(default="SOTA submission via Agentes Power", description="Comentário da submissão")


# ==============================================================================
# Aplicação FastAPI
# ==============================================================================
app = FastAPI(
    title="⚡ Zindi Sovereign REST API (Agentes Power 2026)",
    description="API de automação de alto nível para a plataforma de competições Zindi.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
@app.get("/v1/health")
def health():
    return {
        "status": "healthy",
        "service": "Zindi Sovereign API",
        "timestamp": time.time(),
        "token_active": bool(load_env_token()),
    }


@app.post("/v1/auth/login")
def login(req: LoginRequest):
    """Autentica na Zindi com usuário e senha, salvando o token no .env."""
    url = "https://api.zindi.africa/v1/auth/signin"
    try:
        res = requests.post(
            url,
            data={"username": req.username, "password": req.password},
            headers=DEFAULT_HEADERS,
            timeout=15,
        )
        if res.ok:
            data = res.json().get("data", res.json())
            token = data.get("auth_token") or data.get("token")
            if token:
                save_env_token(token)
                return {
                    "success": True,
                    "message": "Autenticado com sucesso na Zindi!",
                    "auth_token": token,
                    "user": data.get("username", req.username),
                }
        raise HTTPException(status_code=401, detail=f"Falha na autenticação Zindi: {res.text}")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/v1/auth/token")
def set_token(req: TokenRequest):
    """Define e salva um auth_token diretamente no ambiente."""
    save_env_token(req.auth_token)
    return {"success": True, "message": "Token configurado com sucesso!"}


@app.get("/v1/auth/status")
def auth_status():
    """Consulta se o token atual está configurado e válido."""
    token = load_env_token()
    if not token:
        return {"authenticated": False, "message": "Nenhum token configurado. Use POST /v1/auth/login ou /v1/auth/token."}

    # Testa o token no endpoint de perfil
    try:
        headers = {**DEFAULT_HEADERS, "auth-token": token}
        res = requests.get(f"{BASE_API}?active=true&page=0&per_page=1", headers=headers, timeout=10)
        return {
            "authenticated": res.ok,
            "token_preview": f"{token[:10]}..." if token else None,
            "status_code": res.status_code,
        }
    except Exception as e:
        return {"authenticated": False, "error": str(e)}


@app.get("/v1/competitions")
def list_competitions(
    active: bool = True,
    kind: str = "competition",
    prize: str | None = Query(None, description="prize, points, knowledge"),
    query: str | None = None,
    page: int = 0,
    per_page: int = 20,
):
    """Lista competições ativas com suporte a filtros e paginação."""
    params = {
        "active": str(active).lower(),
        "kind[]": kind,
        "page": page,
        "per_page": per_page,
    }
    if prize:
        params["prize"] = prize
    if query:
        params["query"] = query

    token = load_env_token()
    headers = dict(DEFAULT_HEADERS)
    if token:
        headers["auth-token"] = token

    try:
        res = requests.get(BASE_API, headers=headers, params=params, timeout=15)
        if res.ok:
            data = res.json().get("data", [])
            return {"success": True, "count": len(data), "competitions": data}
        raise HTTPException(status_code=res.status_code, detail=res.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/competitions/{challenge_id}")
def get_competition_details(challenge_id: str):
    """Consulta detalhes aprofundados de uma competição específica."""
    token = load_env_token()
    headers = dict(DEFAULT_HEADERS)
    if token:
        headers["auth-token"] = token

    try:
        url = f"{BASE_API}/{challenge_id}"
        res = requests.get(url, headers=headers, timeout=15)
        if res.ok:
            data = res.json().get("data", res.json())
            return {"success": True, "competition": data}
        raise HTTPException(status_code=res.status_code, detail=res.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/competitions/{challenge_id}/leaderboard")
def get_leaderboard(challenge_id: str, page: int = 0, per_page: int = 50):
    """Obtém as entradas do Leaderboard oficial da competição."""
    token = load_env_token()
    headers = dict(DEFAULT_HEADERS)
    if token:
        headers["auth-token"] = token

    url = f"{BASE_API}/{challenge_id}/participations"
    try:
        res = requests.get(url, headers=headers, params={"page": page, "per_page": per_page}, timeout=15)
        if res.ok:
            data = res.json().get("data", [])
            return {"success": True, "count": len(data), "leaderboard": data}
        raise HTTPException(status_code=res.status_code, detail=res.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/competitions/{challenge_id}/limits")
def get_submission_limits(challenge_id: str):
    """Consulta a cota e limite diário de submissões restantes."""
    token = load_env_token()
    if not token:
        raise HTTPException(status_code=401, detail="Requer autenticação (auth_token).")

    url = f"{BASE_API}/{challenge_id}/submissions/limits"
    headers = {**DEFAULT_HEADERS, "auth-token": token}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        if res.ok:
            data = res.json().get("data", res.json())
            return {"success": True, "limits": data}
        raise HTTPException(status_code=res.status_code, detail=res.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/v1/competitions/{challenge_id}/join")
def join_competition(challenge_id: str, secret_code: str | None = None):
    """Inscreve o usuário autenticado na competição."""
    token = load_env_token()
    if not token:
        raise HTTPException(status_code=401, detail="Requer autenticação.")

    url = f"{BASE_API}/{challenge_id}/participations"
    headers = {**DEFAULT_HEADERS, "auth-token": token}
    params = {"secret_code": secret_code} if secret_code else None

    try:
        res = requests.post(url, headers=headers, params=params, timeout=15)
        data = res.json().get("data", res.json())
        return {"success": True, "result": data}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/v1/competitions/{challenge_id}/submit")
def submit_prediction(challenge_id: str, req: SubmitRequest):
    """Envia arquivo CSV de predições diretamente para o Leaderboard da Zindi."""
    token = load_env_token()
    if not token:
        raise HTTPException(status_code=401, detail="Requer autenticação.")

    p = Path(req.filepath)
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"Arquivo não encontrado: {req.filepath}")

    from zindi.utils import upload
    url = f"{BASE_API}/{challenge_id}/submissions"
    headers = {**DEFAULT_HEADERS, "auth_token": token}

    try:
        logger.info(f"Despachando submissão {p.name} para desafio {challenge_id}...")
        res = upload(
            filepath=str(p),
            comment=req.comment,
            url=url,
            headers=headers,
        )
        return {"success": True, "result": res}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/competitions/{challenge_id}/download/{filename}")
def download_competition_file(challenge_id: str, filename: str, destination: str | None = None):
    """Faz o download de um arquivo específico de dataset da Zindi."""
    token = load_env_token()
    if not token:
        raise HTTPException(status_code=401, detail="Requer autenticação.")

    url = f"{BASE_API}/{challenge_id}/files/{filename}"
    headers = {
        "user-agent": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
        "auth-token": token,
    }
    try:
        res = requests.get(url, headers=headers, params={"auth_token": token}, stream=True, timeout=120)
        if not res.ok:
            raise HTTPException(status_code=res.status_code, detail=f"Erro ao baixar arquivo: {res.text[:200]}")

        target_dir = Path(destination) if destination else HUB_ROOT / "datasets" / challenge_id
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / filename

        with open(target_file, "wb") as f:
            for chunk in res.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)

        return {
            "success": True,
            "filename": filename,
            "filepath": str(target_file),
            "size_bytes": target_file.stat().st_size,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# ==============================================================================
# Execução Direta
# ==============================================================================
if __name__ == "__main__":
    port = int(os.environ.get("ZINDI_API_PORT", 8125))
    logger.info(f"🚀 Iniciando Zindi Sovereign REST API na porta {port}...")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")
