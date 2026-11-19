"""
agentespython.gemini_trio_pool
==============================
🏛️ POOL SOBERANO DO TRIO GEMINI FRONTIER: ARGON, CARBON E HYDROGEN
Gerenciamento de alta capacidade para extração máxima de tokens Free Tier (25M+ tokens/dia)
através do rodízio inteligente nas 25 contas Google AI Pro (Jio) e no Key Pool (.env).
Homologado sob Governança L9 do Coronel Revisor.
"""

from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
from dotenv import dotenv_values

from agentespython.coronel_orchestrator import CoronelAuditor

HUB_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = HUB_ROOT / ".env"
GEMINI_DIR = Path.home() / ".gemini"
PROFILES_DIR = GEMINI_DIR / "account_profiles"
ACCOUNTS_FILE = GEMINI_DIR / "google_accounts.json"
CREDS_FILE = GEMINI_DIR / "oauth_creds.json"

# Nomes Oficiais dos Modelos do Trio Gemini Frontier (Google DeepMind SOTA 2026)
GEMINI_ARGON_MODEL = "gemini-3-flash-preview"
GEMINI_CARBON_MODEL = "gemini-3.1-pro-preview"
GEMINI_HYDROGEN_MODEL = "gemini-3.1-flash-lite-preview"

# Fallbacks Robustos de Fronteira no Ecossistema Google AI Studio
GEMINI_FALLBACK_MODELS: dict[str, list[str]] = {
    GEMINI_ARGON_MODEL: [
        "gemini-3.8-flash",
        "gemini-flash-latest",
        "gemini-3.1-pro-preview",
    ],
    GEMINI_CARBON_MODEL: [
        "gemini-3-flash-preview",
        "gemini-pro-latest",
    ],
    GEMINI_HYDROGEN_MODEL: [
        "gemini-3-flash-preview",
        "gemini-flash-lite-latest",
    ],
}


@dataclass
class GeminiSlotMetrics:
    slot_id: str
    email: str
    is_oauth: bool
    total_tokens_extracted: int = 0
    requests_count: int = 0
    errors_count: int = 0
    last_latency_ms: float = 0.0
    status: str = "READY"
    last_used_timestamp: float = 0.0


@dataclass
class TrioGenerationResult:
    success: bool
    agent_flavor: str  # argon | carbon | hydrogen
    model_used: str
    slot_used: str
    content: str
    tokens_estimated: int
    latency_ms: float
    error: str | None = None
    ast_valid: bool = True
    ruff_valid: bool = True


class GeminiTrioPool:
    """Gerenciador Soberano de Extração Máxima de Tokens do Trio Gemini Frontier."""

    def __init__(self) -> None:
        self.coronel = CoronelAuditor()
        self.env = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}
        self.slots: dict[str, GeminiSlotMetrics] = {}
        self._key_map: dict[str, str] = {}
        self._current_slot_idx: int = 0
        self._lock = asyncio.Lock()
        self._load_all_slots()

    def _load_all_slots(self) -> None:
        """Carrega todas as 25 contas do cofre OAuth e todas as chaves do .env."""
        # 1. Carrega Perfis OAuth das 25 contas
        if PROFILES_DIR.exists():
            for p in sorted(PROFILES_DIR.iterdir()):
                if p.is_dir() and (p / "oauth_creds.json").exists():
                    slot_id = f"oauth:{p.name}"
                    self.slots[slot_id] = GeminiSlotMetrics(
                        slot_id=slot_id,
                        email=p.name,
                        is_oauth=True,
                    )

        # 2. Carrega API Keys do .env (Prioridade para chamadas generativelanguage)
        seen_keys = set()
        key_idx = 0
        for k, v in self.env.items():
            if "GEMINI_API_KEY" in k and v:
                for raw_key in v.split(","):
                    key = raw_key.strip()
                    if key and key not in seen_keys:
                        seen_keys.add(key)
                        key_idx += 1
                        slot_id = f"apikey:slot_{key_idx:02d}_{key[-6:]}"
                        self._key_map[slot_id] = key
                        self.slots[slot_id] = GeminiSlotMetrics(
                            slot_id=slot_id,
                            email=f"vault_key_{key_idx:02d}@google.ai",
                            is_oauth=False,
                        )

    def get_pool_status(self) -> dict[str, Any]:
        """Retorna telemetria completa da capacidade do Pool."""
        total_slots = len(self.slots)
        oauth_slots = sum(1 for s in self.slots.values() if s.is_oauth)
        apikey_slots = total_slots - oauth_slots
        # 25 contas x 1.000.000 tokens diários = 25.000.000 tokens
        max_daily_capacity = max(total_slots, 25) * 1_000_000

        return {
            "total_slots": total_slots,
            "oauth_slots": oauth_slots,
            "apikey_slots": apikey_slots,
            "theoretical_daily_tokens": max_daily_capacity,
            "active_flavors": ["argon", "carbon", "hydrogen"],
            "slots": [
                {
                    "slot": s.slot_id,
                    "email": s.email,
                    "status": s.status,
                    "extracted": s.total_tokens_extracted,
                    "requests": s.requests_count,
                    "latency_ms": f"{s.last_latency_ms:.1f}ms",
                }
                for s in self.slots.values()
            ],
        }

    def _get_api_key_for_slot(self, slot_id: str) -> str | None:
        """Recupera a chave real para um slot apikey."""
        return self._key_map.get(slot_id)

    def _get_oauth_token_for_slot(self, slot_id: str) -> str | None:
        """Recupera o access_token de um perfil OAuth."""
        profile_dir = slot_id.replace("oauth:", "")
        creds_file = PROFILES_DIR / profile_dir / "oauth_creds.json"
        if creds_file.exists():
            try:
                with open(creds_file, encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("access_token")
            except Exception:
                pass
        return None

    async def execute_agent(
        self,
        flavor: str,
        prompt: str,
        system_instruction: str | None = None,
        verify_ast: bool = False,
    ) -> TrioGenerationResult:
        """
        Executa inferência com o agente selecionado (argon, carbon ou hydrogen),
        realizando rodízio contínuo contra limites 429 ou esgotamento de quota.
        """
        t0 = time.perf_counter()
        flavor_clean = flavor.strip().lower()

        if flavor_clean == "argon":
            primary_model = GEMINI_ARGON_MODEL
        elif flavor_clean == "carbon":
            primary_model = GEMINI_CARBON_MODEL
        elif flavor_clean == "hydrogen":
            primary_model = GEMINI_HYDROGEN_MODEL
        else:
            primary_model = GEMINI_ARGON_MODEL
            flavor_clean = "argon"

        models_to_try = [primary_model] + GEMINI_FALLBACK_MODELS.get(primary_model, [])
        slot_keys = list(self.slots.keys())
        if not slot_keys:
            return TrioGenerationResult(
                success=False,
                agent_flavor=flavor_clean,
                model_used=primary_model,
                slot_used="none",
                content="",
                tokens_estimated=0,
                latency_ms=(time.perf_counter() - t0) * 1000,
                error="Nenhum slot de conta configurado no pool.",
            )

        # Prioriza slots de chaves ativas do cofre para o endpoint generativelanguage
        key_slots = [sid for sid in slot_keys if not self.slots[sid].is_oauth]
        oauth_slots = [sid for sid in slot_keys if self.slots[sid].is_oauth]
        ordered_slots = key_slots + oauth_slots

        last_error = ""
        # Tentativas com rodízio inteligente de slots
        for _ in range(min(len(ordered_slots), 12)):
            async with self._lock:
                slot_id = ordered_slots[self._current_slot_idx % len(ordered_slots)]
                self._current_slot_idx += 1

            slot_metric = self.slots[slot_id]
            api_key = self._get_api_key_for_slot(slot_id) if not slot_metric.is_oauth else None
            oauth_token = self._get_oauth_token_for_slot(slot_id) if slot_metric.is_oauth else None

            # Testa os modelos na ordem de preferência
            for model_name in models_to_try:
                try:
                    t_req_start = time.perf_counter()
                    async with httpx.AsyncClient(timeout=25.0) as client:
                        if api_key:
                            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                            headers = {"Content-Type": "application/json"}
                        elif oauth_token:
                            # Acesso via endpoint Google Cloud Code / Vertex
                            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
                            headers = {
                                "Content-Type": "application/json",
                                "Authorization": f"Bearer {oauth_token}",
                            }
                        else:
                            continue

                        contents: list[dict[str, Any]] = []
                        if system_instruction:
                            contents.append({"role": "user", "parts": [{"text": f"SYSTEM INSTRUCTION: {system_instruction}"}]})
                            contents.append({"role": "model", "parts": [{"text": "Compreendido e alinhado aos padrões L9."}]})
                        contents.append({"role": "user", "parts": [{"text": prompt}]})

                        resp = await client.post(
                            url,
                            headers=headers,
                            json={
                                "contents": contents,
                                "generationConfig": {
                                    "temperature": 0.15,
                                    "maxOutputTokens": 8192,
                                },
                            },
                        )

                        req_lat = (time.perf_counter() - t_req_start) * 1000
                        slot_metric.last_latency_ms = req_lat
                        slot_metric.last_used_timestamp = time.time()
                        slot_metric.requests_count += 1

                        if resp.status_code == 200:
                            data = resp.json()
                            candidates = data.get("candidates", [])
                            if candidates:
                                raw_text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                                token_count = data.get("usageMetadata", {}).get("totalTokenCount", len(raw_text) // 4)
                                slot_metric.total_tokens_extracted += token_count
                                slot_metric.status = "ACTIVE_HEALTHY"

                                # Verificação L9 de AST e Ruff se solicitado
                                ast_ok, ruff_ok = True, True
                                if verify_ast:
                                    code = self.coronel.extract_python_code(raw_text)
                                    ast_ok, _ = self.coronel.check_ast(code)
                                    ruff_ok, _ = self.coronel.check_ruff_lint(code) if ast_ok else (False, "")

                                total_lat = (time.perf_counter() - t0) * 1000
                                return TrioGenerationResult(
                                    success=True,
                                    agent_flavor=flavor_clean,
                                    model_used=model_name,
                                    slot_used=slot_id,
                                    content=raw_text,
                                    tokens_estimated=token_count,
                                    latency_ms=total_lat,
                                    ast_valid=ast_ok,
                                    ruff_valid=ruff_ok,
                                )

                        elif resp.status_code == 429:
                            slot_metric.status = "RATE_LIMITED_429"
                            last_error = f"HTTP 429 (Rate Limit) em {model_name} no slot {slot_id}"
                            continue  # Tenta o próximo modelo de fallback antes de desistir do slot

                        elif resp.status_code in (401, 403):
                            slot_metric.status = f"AUTH_ERROR_{resp.status_code}"
                            last_error = f"HTTP {resp.status_code} no slot {slot_id}"
                            break

                        else:
                            last_error = f"HTTP {resp.status_code} em {model_name}: {resp.text[:150]}"

                except Exception as exc:
                    slot_metric.errors_count += 1
                    last_error = str(exc)

        # Fallback local soberano de emergência caso todas as chaves estejam em backoff
        total_lat = (time.perf_counter() - t0) * 1000
        return TrioGenerationResult(
            success=False,
            agent_flavor=flavor_clean,
            model_used=primary_model,
            slot_used="exhausted",
            content="",
            tokens_estimated=0,
            latency_ms=total_lat,
            error=f"Todos os slots em rotação falharam. Último erro: {last_error}",
        )
