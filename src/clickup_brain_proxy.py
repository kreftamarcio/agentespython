"""
⚡ ClickUp Brain OpenAI-Compatible Proxy (Sovereign Python Hub)
Bridges Continue.dev, Antigravity, and OpenAI-compatible clients to ClickUp Brain AI
via the internal ClickUp ASK_AI channel (2kzn1z2c-2378) using authenticated MCP/REST API.
"""

import asyncio
import hashlib
import importlib.util
import itertools
import json
import logging
import os
import random
import time
import uuid
from collections import OrderedDict
from collections.abc import AsyncGenerator, Iterator
from contextlib import asynccontextmanager
from typing import Any

import httpx
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

try:
    import orjson

    class FastJSONResponse(JSONResponse):
        """Zero-overhead orjson JSONResponse without FastAPI ORJSONResponse deprecation."""

        media_type = "application/json"

        def render(self, content: Any) -> bytes:
            return orjson.dumps(
                content,
                option=orjson.OPT_NON_STR_KEYS | orjson.OPT_SERIALIZE_NUMPY,
            )

    _DEFAULT_RESPONSE_CLASS: type[JSONResponse] = FastJSONResponse
except Exception:
    _DEFAULT_RESPONSE_CLASS = JSONResponse

# Load .env from hub root
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("clickup_brain_proxy")

# Configuration constants
CLICKUP_API_KEY = os.getenv("CLICKUP_API_KEY", "")
WORKSPACE_ID = "90182843468"
ASK_AI_CHANNEL_ID = "2kzn1z2c-2378"
CLICKUP_MCP_URL = "https://mcp.clickup.com/mcp"
CLICKUP_BRAIN_BOT_ID = "-4"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
CHINESE_VAULT_URL = "http://127.0.0.1:8124/v1/chat/completions"

HEADERS = {
    "Authorization": f"Bearer {CLICKUP_API_KEY}",
    "x-workspace-id": WORKSPACE_ID,
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}

_http_client: httpx.AsyncClient | None = None
_RPC_ID_COUNTER = itertools.count(1)
_MCP_CONSECUTIVE_FAILURES = 0
_MCP_CIRCUIT_OPEN_UNTIL = 0.0
_PROXY_STARTED_AT = time.monotonic()
_PROXY_METRICS: dict[str, Any] = {
    "requests_total": 0,
    "cache_hits": 0,
    "cache_misses": 0,
    "coalesced_hits": 0,
    "fast_path_hits": 0,
    "mcp_calls": 0,
    "rate_limit_retries": 0,
    "circuit_breaks": 0,
    "mcp_latency_samples": 0,
    "mcp_latency_total_ms": 0.0,
    "last_mcp_latency_ms": 0.0,
}


def get_http_client() -> httpx.AsyncClient:
    """Retorna cliente httpx persistente com HTTP/2 multiplexado e keep-alive tunado."""
    global _http_client
    if _http_client is None or _http_client.is_closed:
        _http_client = httpx.AsyncClient(
            http2=True,
            timeout=httpx.Timeout(30.0, connect=6.0),
            limits=httpx.Limits(
                max_keepalive_connections=24,
                max_connections=48,
                keepalive_expiry=60.0,
            ),
        )
    return _http_client


@asynccontextmanager
async def lifespan(_app: FastAPI):
    get_http_client()
    yield
    global _http_client
    if _http_client is not None and not _http_client.is_closed:
        await _http_client.aclose()
        _http_client = None


app = FastAPI(
    title="ClickUp Brain Sovereign Proxy",
    description="OpenAI-compatible endpoint bridging ClickUp Brain AI to Continue.dev and Antigravity",
    version="1.2.0",
    lifespan=lifespan,
    default_response_class=_DEFAULT_RESPONSE_CLASS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=512)


@app.middleware("http")
async def optional_proxy_token_guard(request: Request, call_next):
    """Exige Bearer/x-api-key apenas quando CLICKUP_BRAIN_PROXY_TOKEN estiver definido (LAN/mobile)."""
    expected = os.getenv("CLICKUP_BRAIN_PROXY_TOKEN", "").strip()
    if expected and request.url.path not in ("/health", "/metrics"):
        auth = request.headers.get("authorization", "")
        bearer = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
        x_key = request.headers.get("x-api-key", "").strip()
        if bearer != expected and x_key != expected:
            return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
    return await call_next(request)


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="allow")
    role: str
    content: Any = ""
    name: str | None = None
    tool_calls: list[dict[str, Any]] | None = None
    tool_call_id: str | None = None


class ChatCompletionRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    model: str = "clickup-brain-opus"
    messages: list[ChatMessage]
    temperature: float | None = 0.2
    max_tokens: int | None = 4096
    stream: bool | None = False
    tools: list[dict[str, Any]] | None = None
    tool_choice: Any = None


def _normalize_message_content(content: Any) -> str:
    """Normaliza content string ou lista multi-part OpenAI (Kilo Code / AI SDK) para texto."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                if "text" in item and item["text"] is not None:
                    parts.append(str(item["text"]))
                elif item.get("type") == "image_url":
                    parts.append("[image]")
        return "\n".join(p for p in parts if p)
    if isinstance(content, dict) and "text" in content:
        return str(content["text"])
    return str(content)


class AnthropicMessage(BaseModel):
    model_config = ConfigDict(extra="allow")
    role: str
    content: Any


class AnthropicMessagesRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    model: str = "claude-3-5-sonnet"
    messages: list[AnthropicMessage]
    system: Any | None = None
    max_tokens: int | None = 4096
    temperature: float | None = 0.2
    stream: bool | None = False
    tools: list[dict[str, Any]] | None = None
    tool_choice: Any = None


class ModelCard(BaseModel):
    id: str
    object: str = "model"
    created: int = Field(default_factory=lambda: int(time.time()))
    owned_by: str = "clickup-brain"


def _extract_mcp_payload(response: httpx.Response) -> dict[str, Any]:
    """Extrai structuredContent (ou fallback SSE/content JSON) da resposta MCP."""
    ct = response.headers.get("content-type", "")
    if "text/event-stream" in ct:
        data_lines = [ln[6:] for ln in response.text.splitlines() if ln.startswith("data: ")]
        data = json.loads(data_lines[-1]) if data_lines else {}
    else:
        data = response.json()
    result = data.get("result", {})
    if isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    for item in result.get("content", []):
        if isinstance(item, dict) and item.get("text"):
            try:
                parsed = json.loads(item["text"])
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                pass
    return {}


async def mcp_call(
    client: httpx.AsyncClient, tool: str, arguments: dict[str, Any]
) -> dict[str, Any]:
    global _MCP_CONSECUTIVE_FAILURES, _MCP_CIRCUIT_OPEN_UNTIL
    now_mono = time.monotonic()
    if now_mono < _MCP_CIRCUIT_OPEN_UNTIL:
        _PROXY_METRICS["circuit_breaks"] += 1
        retry_after = max(1, int(_MCP_CIRCUIT_OPEN_UNTIL - now_mono))
        raise HTTPException(
            status_code=503,
            detail=f"ClickUp MCP circuit breaker open; retry in {retry_after}s",
            headers={"Retry-After": str(retry_after)},
        )

    payload = {
        "jsonrpc": "2.0",
        "id": next(_RPC_ID_COUNTER),
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }
    t0 = time.perf_counter()
    try:
        response = await client.post(CLICKUP_MCP_URL, headers=HEADERS, json=payload, timeout=30.0)
        if response.status_code == 429:
            _PROXY_METRICS["rate_limit_retries"] += 1
            raw_retry = response.headers.get("Retry-After", "1.5")
            try:
                wait_s = min(5.0, max(0.3, float(raw_retry)))
            except ValueError:
                wait_s = 1.5
            await asyncio.sleep(wait_s)
            payload["id"] = next(_RPC_ID_COUNTER)
            response = await client.post(CLICKUP_MCP_URL, headers=HEADERS, json=payload, timeout=30.0)

        if response.status_code >= 400:
            req_obj = response._request or httpx.Request("POST", CLICKUP_MCP_URL)
            raise httpx.HTTPStatusError(
                f"ClickUp MCP HTTP {response.status_code}",
                request=req_obj,
                response=response,
            )
        _MCP_CONSECUTIVE_FAILURES = 0
        _MCP_CIRCUIT_OPEN_UNTIL = 0.0
        dt_ms = (time.perf_counter() - t0) * 1000.0
        _PROXY_METRICS["mcp_calls"] += 1
        _PROXY_METRICS["mcp_latency_samples"] += 1
        _PROXY_METRICS["mcp_latency_total_ms"] += dt_ms
        _PROXY_METRICS["last_mcp_latency_ms"] = round(dt_ms, 2)
        return _extract_mcp_payload(response)
    except HTTPException:
        raise
    except Exception:
        _MCP_CONSECUTIVE_FAILURES += 1
        if _MCP_CONSECUTIVE_FAILURES >= 5:
            _MCP_CIRCUIT_OPEN_UNTIL = time.monotonic() + 8.0
        raise


def format_messages_for_clickup(messages: list[ChatMessage], model: str) -> str:
    system_prompts = []
    conversation = []

    m_lower = model.lower()
    if "o1" in m_lower or "o3" in m_lower:
        system_prompts.append(
            "Atue no modo OpenAI o1/o3-mini Reasoning: Decomposição axiomática profunda, verificação causal de hipóteses e dedução matemática formal."
        )
    elif "opus" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Claude 3 Opus: Raciocínio cognitivo profundo em primeiros princípios, arquitetura formal de sistemas, verificação matemática e zero-drift."
        )
    elif "sonnet" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Claude 3.5 Sonnet v2: Engenheiro de Software SOTA Staff-level, geração de código de alta densidade, tipagem estrita e refatoração precisa."
        )
    elif "haiku" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Claude 3.5 Haiku: Respostas ultrarrápidas de latência sub-segundo, concisas, focadas em micro-ajustes e sem preâmbulos."
        )
    elif "gpt-4o-mini" in m_lower or "mini" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo GPT-4o Mini: Alta agilidade, síntese rápida de dados e código direto ao ponto."
        )
    elif "gpt-4-turbo" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo GPT-4 Turbo: Raciocínio lógico estruturado, síntese enciclopédica e validação algorítmica rigorosa."
        )
    elif "gpt" in m_lower or "4o" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo GPT-4o Enterprise (ClickUp Enterprise Unlimited): Alta densidade analítica, lógica computacional rigorosa, código limpo de produção e conformidade técnica."
        )
    elif "gemini-2" in m_lower or "gemini-2-5" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Google Gemini 2.5 Pro: Janela de contexto massiva, síntese multimodal profunda e raciocínio sistêmico ultra denso."
        )
    elif "gemini-1-5-pro" in m_lower or "gemini-pro" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Google Gemini 1.5 Pro: Janela de contexto massiva de 2M tokens, síntese multimodal profunda e raciocínio sistêmico."
        )
    elif "gemini-3" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Google Gemini 3 Flash Preview: Arquitetura DeepMind em TPU v5e, ultra-velocidade e raciocínio de alta precisão."
        )
    elif "gemini" in m_lower:
        system_prompts.append(
            "Atue estritamente no modo Google Gemini Flash: Execução veloz, streaming de baixa latência e síntese ágil."
        )
    elif "coder" in m_lower:
        system_prompts.append(
            "Atue como Staff Coder & Systems Architect: TDD, padrões limpos de produção (Python 3.12+, FastAPI, Rust), concorrência assíncrona e segurança OWASP."
        )
    elif "research" in m_lower:
        system_prompts.append(
            "Atue como Deep Research Specialist: Análise exaustiva de bibliotecas, documentações SOTA, benchmarking e síntese técnica sem alucinações."
        )
    elif "workspace" in m_lower:
        system_prompts.append(
            "Atue como Inteligência Corporativa do Workspace: Analise tarefas, documentos, discussões e contexto empresarial do ClickUp Enterprise."
        )
    elif "mobile" in m_lower or "rocket" in m_lower:
        system_prompts.append(
            "Atue no modo Mobile Rocket Shannon-MDI: ZERO preâmbulo, ZERO repetição, "
            "máxima densidade por token, respostas curtas e acionáveis otimizadas para 4G/5G e tela mobile."
        )
    else:
        system_prompts.append(
            "Atue no modo ClickUp Brain Enterprise Unlimited SOTA: Inteligência universal de engenharia de software e raciocínio avançado de fronteira."
        )

    for msg in messages:
        text = _normalize_message_content(msg.content)
        if msg.role in ("system", "developer"):
            if text:
                system_prompts.append(text)
        elif msg.role == "user":
            if text:
                conversation.append(f"Usuário: {text}")
        elif msg.role == "assistant":
            if text:
                conversation.append(f"Assistente: {text}")
            elif msg.tool_calls:
                conversation.append(f"Assistente (tool_calls): {json.dumps(msg.tool_calls, ensure_ascii=False)}")
        elif msg.role == "tool":
            label = msg.name or msg.tool_call_id or "tool"
            conversation.append(f"Ferramenta [{label}]: {text}")

    prompt_parts = []
    if system_prompts:
        sys_text = "\n".join(system_prompts)
        if len(sys_text) > 7000:
            sys_text = sys_text[:3500] + "\n...[contexto truncado]...\n" + sys_text[-2500:]
        prompt_parts.append("[Instruções do Sistema]:\n" + sys_text)
    if conversation:
        conv_text = "\n".join(conversation)
        if len(conv_text) > 7000:
            conv_text = "...[histórico anterior truncado]...\n" + conv_text[-7000:]
        prompt_parts.append(conv_text)

    return "\n\n".join(prompt_parts)


_BG_CLEANUP_TASKS: set[asyncio.Task] = set()
_BRAIN_RESPONSE_CACHE: OrderedDict[str, tuple[float, str]] = OrderedDict()
_IN_FLIGHT_FUTURES: dict[str, asyncio.Future[str]] = {}


def _is_ephemeral_enabled() -> bool:
    return os.getenv("CLICKUP_BRAIN_EPHEMERAL", "1").strip().lower() not in ("0", "false", "no")


def _get_cache_ttl() -> float:
    try:
        return max(0.0, float(os.getenv("CLICKUP_BRAIN_CACHE_TTL", "300.0")))
    except ValueError:
        return 300.0


def _get_cache_max_items() -> int:
    try:
        return max(32, int(os.getenv("CLICKUP_BRAIN_CACHE_MAX_ITEMS", "512")))
    except ValueError:
        return 512


def _cache_get(cache_key: str, cache_ttl: float) -> str | None:
    if not cache_key or cache_ttl <= 0:
        return None
    entry = _BRAIN_RESPONSE_CACHE.get(cache_key)
    if entry is None:
        return None
    cached_at, cached_reply = entry
    if time.monotonic() - cached_at <= cache_ttl:
        _BRAIN_RESPONSE_CACHE.move_to_end(cache_key)
        return cached_reply
    _BRAIN_RESPONSE_CACHE.pop(cache_key, None)
    return None


def _cache_put(cache_key: str, content: str, cache_ttl: float) -> None:
    if not cache_key or not content or cache_ttl <= 0:
        return
    max_items = _get_cache_max_items()
    if cache_key in _BRAIN_RESPONSE_CACHE:
        _BRAIN_RESPONSE_CACHE.move_to_end(cache_key)
    _BRAIN_RESPONSE_CACHE[cache_key] = (time.monotonic(), content)
    while len(_BRAIN_RESPONSE_CACHE) > max_items:
        _BRAIN_RESPONSE_CACHE.popitem(last=False)


async def _delete_ephemeral_message(message_id: str) -> None:
    """Remove mensagem temporaria do canal ASK_AI para evitar bloat no Mobile/Desktop."""
    try:
        client = get_http_client()
        await mcp_call(
            client,
            "clickup_delete_chat_message",
            {"message_id": message_id, "workspace_id": WORKSPACE_ID},
        )
        logger.debug(f"Ephemeral ASK_AI cleanup removed thread {message_id}")
    except Exception as exc:
        logger.debug(f"Ephemeral ASK_AI cleanup skipped for {message_id}: {exc}")


def _schedule_ephemeral_cleanup(message_id: str) -> None:
    if not message_id or not _is_ephemeral_enabled():
        return
    task = asyncio.create_task(_delete_ephemeral_message(message_id))
    _BG_CLEANUP_TASKS.add(task)
    task.add_done_callback(_BG_CLEANUP_TASKS.discard)


async def _execute_ask_ai_roundtrip(prompt: str) -> str:
    client = get_http_client()
    send_res = await mcp_call(
        client,
        "clickup_send_chat_message",
        {
            "channel_id": ASK_AI_CHANNEL_ID,
            "content": prompt,
            "workspace_id": WORKSPACE_ID,
        },
    )

    message_id = send_res.get("message_id")
    if not message_id:
        raise HTTPException(
            status_code=502, detail=f"Failed to post to ClickUp Brain: {send_res}"
        )

    logger.info(f"Posted message {message_id} to ClickUp ASK_AI channel. Awaiting reply...")

    # Polling adaptativo M/M/1 com jitter ±10% (evita rajadas vazias nos primeiros 400ms)
    start_time = time.monotonic()
    timeout = 120.0
    schedule = (0.42, 0.36, 0.42, 0.55, 0.75, 1.00, 1.25)
    attempt = 0

    try:
        while time.monotonic() - start_time < timeout:
            base_wait = schedule[min(attempt, len(schedule) - 1)]
            jittered_wait = max(0.20, base_wait * random.uniform(0.90, 1.10))
            await asyncio.sleep(jittered_wait)
            attempt += 1
            try:
                replies_res = await mcp_call(
                    client,
                    "clickup_get_chat_message_replies",
                    {"message_id": message_id, "workspace_id": WORKSPACE_ID},
                )
                replies = replies_res.get("replies", [])
                for reply in replies:
                    if str(reply.get("user_id")) == CLICKUP_BRAIN_BOT_ID:
                        content = reply.get("content", "")
                        logger.info(f"Received ClickUp Brain reply ({len(content)} chars)")
                        return content
            except HTTPException:
                raise
            except Exception as e:
                logger.warning(f"Error checking replies: {e}")

        raise HTTPException(status_code=504, detail="ClickUp Brain response timed out after 120s")
    finally:
        _schedule_ephemeral_cleanup(message_id)


async def query_clickup_brain(prompt: str) -> str:
    cache_ttl = _get_cache_ttl()
    flight_key = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

    cached = _cache_get(flight_key, cache_ttl)
    if cached is not None:
        _PROXY_METRICS["cache_hits"] += 1
        logger.info("ClickUp Brain LRU cache hit (<0.1ms, zero ASK_AI write)")
        return cached

    existing = _IN_FLIGHT_FUTURES.get(flight_key)
    if existing is not None and not existing.done():
        _PROXY_METRICS["coalesced_hits"] += 1
        logger.info("ClickUp Brain single-flight coalesced request")
        return await asyncio.shield(existing)

    _PROXY_METRICS["cache_misses"] += 1
    loop = asyncio.get_running_loop()
    future: asyncio.Future[str] = loop.create_future()
    _IN_FLIGHT_FUTURES[flight_key] = future

    try:
        content = await _execute_ask_ai_roundtrip(prompt)
        _cache_put(flight_key, content, cache_ttl)
        if not future.done():
            future.set_result(content)
        return content
    except BaseException as exc:
        if not future.done():
            future.set_exception(exc)
        raise
    finally:
        if _IN_FLIGHT_FUTURES.get(flight_key) is future:
            _IN_FLIGHT_FUTURES.pop(flight_key, None)


async def query_fast_or_brain(prompt: str, model: str) -> str:
    """Roteador inteligente: Groq LPU (Sub-800ms) / Chinese Vault (Sub-500ms) para consultas rápidas."""
    m_lower = model.lower()
    is_fast = any(k in m_lower for k in ("instant", "fast", "groq", "qwen3.8", "haiku", "mini", "flash"))

    if is_fast:
        if GROQ_API_KEY:
            try:
                client = get_http_client()
                t0 = time.perf_counter()
                res = await client.post(
                    GROQ_URL,
                    headers={
                        "Authorization": f"Bearer {GROQ_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "qwen/qwen3.8-27b",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.2,
                    },
                    timeout=5.0,
                )
                if res.status_code == 200:
                    dt = (time.perf_counter() - t0) * 1000
                    content = res.json()["choices"][0]["message"]["content"]
                    _PROXY_METRICS["fast_path_hits"] += 1
                    logger.info(f"⚡ Fast-Path Groq LPU response in {dt:.1f}ms ({len(content)} chars)")
                    return content
            except Exception as e:
                logger.warning(f"Fast-path Groq error, tentando fallback: {e}")

        try:
            client = get_http_client()
            t0 = time.perf_counter()
            res = await client.post(
                CHINESE_VAULT_URL,
                json={
                    "model": "qwen-2.5-coder-32b",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.2,
                },
                timeout=3.0,
            )
            if res.status_code == 200:
                dt = (time.perf_counter() - t0) * 1000
                content = res.json()["choices"][0]["message"]["content"]
                _PROXY_METRICS["fast_path_hits"] += 1
                logger.info(f"⚡ Fast-Path Chinese Vault response in {dt:.1f}ms ({len(content)} chars)")
                return content
        except Exception as e:
            logger.warning(f"Fast-path Chinese Vault error: {e}")

    return await query_clickup_brain(prompt)


def _proxy_metrics_snapshot() -> dict[str, Any]:
    samples = _PROXY_METRICS["mcp_latency_samples"]
    avg_ms = (_PROXY_METRICS["mcp_latency_total_ms"] / samples) if samples else 0.0
    hits = _PROXY_METRICS["cache_hits"]
    misses = _PROXY_METRICS["cache_misses"]
    total_lookups = hits + misses
    hit_ratio = (hits / total_lookups) if total_lookups else 0.0
    return {
        "uptime_s": round(time.monotonic() - _PROXY_STARTED_AT, 2),
        "event_loop": type(asyncio.get_running_loop()).__module__,
        "orjson_enabled": _DEFAULT_RESPONSE_CLASS is not JSONResponse,
        "cache_entries": len(_BRAIN_RESPONSE_CACHE),
        "cache_max_items": _get_cache_max_items(),
        "cache_ttl_s": _get_cache_ttl(),
        "cache_hit_ratio": round(hit_ratio, 4),
        "in_flight": len(_IN_FLIGHT_FUTURES),
        "circuit_open": time.monotonic() < _MCP_CIRCUIT_OPEN_UNTIL,
        "avg_mcp_latency_ms": round(avg_ms, 2),
        **_PROXY_METRICS,
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "ClickUp Brain OpenAI Proxy",
        "version": "1.2.0",
        "channel": ASK_AI_CHANNEL_ID,
        "workspace": WORKSPACE_ID,
        "event_loop": type(asyncio.get_running_loop()).__module__,
        "cache_entries": len(_BRAIN_RESPONSE_CACHE),
        "in_flight": len(_IN_FLIGHT_FUTURES),
        "circuit_open": time.monotonic() < _MCP_CIRCUIT_OPEN_UNTIL,
    }


@app.get("/metrics")
async def metrics():
    return _proxy_metrics_snapshot()


@app.get("/v1/models")
async def list_models():
    models = [
        # Claude Suite (Brain AI & Claude Code Aliases)
        ModelCard(id="clickup-brain-opus"),
        ModelCard(id="clickup-brain-sonnet"),
        ModelCard(id="clickup-brain-haiku"),
        ModelCard(id="claude-3-5-sonnet-20241022"),
        ModelCard(id="claude-3-7-sonnet-20250219"),
        ModelCard(id="claude-3-opus-20240229"),
        # OpenAI Reasoning & Frontier (ClickUp Enterprise Unlimited)
        ModelCard(id="clickup-brain-o1"),
        ModelCard(id="clickup-brain-o3-mini"),
        ModelCard(id="clickup-brain-gpt-4o"),
        ModelCard(id="clickup-brain-gpt-4o-mini"),
        ModelCard(id="clickup-brain-gpt-4-turbo"),
        # Gemini Suite (Brain AI + Antigravity)
        ModelCard(id="clickup-brain-gemini-2-5-pro"),
        ModelCard(id="clickup-brain-gemini-1-5-pro"),
        ModelCard(id="clickup-brain-gemini-1-5-flash"),
        ModelCard(id="clickup-brain-gemini-3-flash"),
        # Specialized Brain Engines (Enterprise Unlimited)
        ModelCard(id="clickup-brain-coder"),
        ModelCard(id="clickup-brain-workspace"),
        ModelCard(id="clickup-brain-deep-research"),
        ModelCard(id="clickup-brain-enterprise-unlimited"),
        ModelCard(id="clickup-brain-mobile-rocket"),
        ModelCard(id="clickup-brain-instant"),
        ModelCard(id="clickup-brain-groq-qwen"),
        ModelCard(id="clickup-brain-sota"),
    ]
    return {"object": "list", "data": [m.model_dump() for m in models]}


def _iter_text_chunks(text: str, chunk_chars: int = 96) -> Iterator[str]:
    """Fatia texto em O(1) preservando integralmente quebras de linha e indentacao."""
    if not text:
        return
    step = max(16, chunk_chars)
    for idx in range(0, len(text), step):
        yield text[idx : idx + step]


async def stream_completion(
    response_text: str, model: str, completion_id: str
) -> AsyncGenerator[str, None]:
    created = int(time.time())

    for chunk_content in _iter_text_chunks(response_text, chunk_chars=96):
        chunk_data = {
            "id": completion_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "delta": {"content": chunk_content},
                    "finish_reason": None,
                }
            ],
        }
        yield f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0)

    final_data = {
        "id": completion_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": {},
                "finish_reason": "stop",
            }
        ],
    }
    yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"
    yield "data: [DONE]\n\n"


def _build_fast_payload(req: ChatCompletionRequest) -> tuple[bool, list[dict[str, Any]], dict[str, Any]]:
    m_lower = req.model.lower()
    is_fast = any(k in m_lower for k in ("instant", "fast", "groq", "qwen3.8", "haiku", "mini", "flash"))
    norm_msgs: list[dict[str, Any]] = []
    for m in req.messages:
        entry: dict[str, Any] = {
            "role": "system" if m.role == "developer" else m.role,
            "content": _normalize_message_content(m.content),
        }
        if m.tool_calls is not None:
            entry["tool_calls"] = m.tool_calls
        if m.tool_call_id is not None:
            entry["tool_call_id"] = m.tool_call_id
        if m.name is not None:
            entry["name"] = m.name
        norm_msgs.append(entry)

    payload: dict[str, Any] = {
        "model": "qwen/qwen3.8-27b",
        "messages": norm_msgs,
        "temperature": req.temperature if req.temperature is not None else 0.2,
    }
    if req.max_tokens:
        payload["max_tokens"] = req.max_tokens
    if req.tools:
        payload["tools"] = req.tools
        if req.tool_choice is not None:
            payload["tool_choice"] = req.tool_choice
    return is_fast, norm_msgs, payload


async def _try_fast_openai_passthrough(req: ChatCompletionRequest) -> dict[str, Any] | None:
    """Encaminha modelos fast-path ou tool-calling para Groq / Chinese Vault preservando tool_calls."""
    m_lower = req.model.lower()
    is_fast, _, payload = _build_fast_payload(req)
    if not is_fast and not req.tools:
        return None

    client = get_http_client()
    if is_fast and GROQ_API_KEY:
        try:
            t0 = time.perf_counter()
            res = await client.post(
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=20.0,
            )
            if res.status_code == 200:
                dt = (time.perf_counter() - t0) * 1000
                data = res.json()
                choice = (data.get("choices") or [{}])[0]
                msg = choice.get("message", {})
                if msg.get("content") or msg.get("tool_calls"):
                    _PROXY_METRICS["fast_path_hits"] += 1
                    logger.info(f"⚡ Fast-Path Groq LPU response in {dt:.1f}ms")
                    return {
                        "content": msg.get("content") or "",
                        "tool_calls": msg.get("tool_calls"),
                        "finish_reason": choice.get("finish_reason") or "stop",
                    }
            else:
                logger.warning(f"Fast-path Groq HTTP {res.status_code}: {res.text[:160]}")
        except Exception as e:
            logger.warning(f"Fast-path Groq error, tentando fallback: {e}")

    vault_model = "x-ai/grok-4.5" if "grok" in m_lower else ("qwen-2.5-coder-32b" if "coder" in m_lower else "qwen-3.8-27b")
    try:
        vault_payload = {**payload, "model": vault_model}
        t0 = time.perf_counter()
        res = await client.post(CHINESE_VAULT_URL, json=vault_payload, timeout=35.0)
        if res.status_code == 200:
            dt = (time.perf_counter() - t0) * 1000
            data = res.json()
            choice = (data.get("choices") or [{}])[0]
            msg = choice.get("message", {})
            if msg.get("content") or msg.get("tool_calls"):
                _PROXY_METRICS["fast_path_hits"] += 1
                logger.info(f"⚡ Fast-Path Chinese Vault ({vault_model}) response in {dt:.1f}ms")
                return {
                    "content": msg.get("content") or "",
                    "tool_calls": msg.get("tool_calls"),
                    "finish_reason": choice.get("finish_reason") or "stop",
                }
        else:
            logger.warning(f"Fast-path Chinese Vault HTTP {res.status_code}: {res.text[:160]}")
    except Exception as e:
        logger.warning(f"Fast-path Chinese Vault error: {e}")
    return None


async def _stream_fast_or_fallback(
    req: ChatCompletionRequest, completion_id: str
) -> AsyncGenerator[str, None]:
    """Faz streaming SSE real do fast-path (TTFT minimo) com fallback automatico para Brain."""
    is_fast, _, base_payload = _build_fast_payload(req)
    emitted_any = False

    if is_fast and GROQ_API_KEY and not req.tools:
        client = get_http_client()
        try:
            async with client.stream(
                "POST",
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={**base_payload, "stream": True},
                timeout=25.0,
            ) as resp:
                if resp.status_code == 200:
                    _PROXY_METRICS["fast_path_hits"] += 1
                    async for line in resp.aiter_lines():
                        if not line or not line.startswith("data: "):
                            continue
                        emitted_any = True
                        yield f"{line}\n\n"
                        if line == "data: [DONE]":
                            return
                    if emitted_any:
                        yield "data: [DONE]\n\n"
                        return
        except Exception as exc:
            logger.warning(f"Fast-path SSE stream error (emitted={emitted_any}): {exc}")
            if emitted_any:
                yield "data: [DONE]\n\n"
                return

    prompt = format_messages_for_clickup(req.messages, req.model)
    response_content = await query_fast_or_brain(prompt, req.model)
    async for chunk in stream_completion(response_content, req.model, completion_id):
        yield chunk


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest, request: Request):
    _PROXY_METRICS["requests_total"] += 1
    completion_id = f"chatcmpl-{uuid.uuid4().hex[:12]}"
    logger.info(f"Received completion request for model '{req.model}' (stream={req.stream})")

    if req.stream and not req.tools:
        m_lower = req.model.lower()
        if any(k in m_lower for k in ("instant", "fast", "groq", "qwen3.8", "haiku", "mini", "flash")) and GROQ_API_KEY:
            return StreamingResponse(
                _stream_fast_or_fallback(req, completion_id),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no",
                },
            )

    fast_res = await _try_fast_openai_passthrough(req)
    if fast_res is not None:
        response_content = fast_res["content"]
        tool_calls = fast_res.get("tool_calls")
        finish_reason = fast_res.get("finish_reason") or ("tool_calls" if tool_calls else "stop")
        prompt_len = sum(len(_normalize_message_content(m.content).split()) for m in req.messages)
    else:
        prompt = format_messages_for_clickup(req.messages, req.model)
        response_content = await query_fast_or_brain(prompt, req.model)
        tool_calls = None
        finish_reason = "stop"
        prompt_len = len(prompt.split())

    if req.stream:
        if tool_calls:
            async def _stream_with_tools() -> AsyncGenerator[str, None]:
                created = int(time.time())
                if response_content:
                    yield f"data: {json.dumps({'id': completion_id, 'object': 'chat.completion.chunk', 'created': created, 'model': req.model, 'choices': [{'index': 0, 'delta': {'content': response_content}, 'finish_reason': None}]})}\n\n"
                indexed_calls = [{**tc, "index": idx} if "index" not in tc else tc for idx, tc in enumerate(tool_calls)]
                yield f"data: {json.dumps({'id': completion_id, 'object': 'chat.completion.chunk', 'created': created, 'model': req.model, 'choices': [{'index': 0, 'delta': {'tool_calls': indexed_calls}, 'finish_reason': None}]})}\n\n"
                yield f"data: {json.dumps({'id': completion_id, 'object': 'chat.completion.chunk', 'created': created, 'model': req.model, 'choices': [{'index': 0, 'delta': {}, 'finish_reason': finish_reason}]})}\n\n"
                yield "data: [DONE]\n\n"

            return StreamingResponse(
                _stream_with_tools(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
            )
        return StreamingResponse(
            stream_completion(response_content, req.model, completion_id),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    msg_obj: dict[str, Any] = {"role": "assistant", "content": response_content}
    if tool_calls:
        msg_obj["tool_calls"] = tool_calls

    return _DEFAULT_RESPONSE_CLASS(
        content={
            "id": completion_id,
            "object": "chat.completion",
            "created": int(time.time()),
            "model": req.model,
            "choices": [
                {
                    "index": 0,
                    "message": msg_obj,
                    "finish_reason": finish_reason,
                }
            ],
            "usage": {
                "prompt_tokens": prompt_len,
                "completion_tokens": len(response_content.split()),
                "total_tokens": prompt_len + len(response_content.split()),
            },
        }
    )


async def stream_anthropic_sse(
    response_text: str, model: str, msg_id: str
) -> AsyncGenerator[str, None]:
    """Emite eventos SSE compatíveis com o SDK nativo da Anthropic / Claude Code."""
    yield f"event: message_start\ndata: {json.dumps({'type': 'message_start', 'message': {'id': msg_id, 'type': 'message', 'role': 'assistant', 'content': [], 'model': model, 'stop_reason': None, 'stop_sequence': None, 'usage': {'input_tokens': 15, 'output_tokens': 1}}})}\n\n"
    yield f"event: content_block_start\ndata: {json.dumps({'type': 'content_block_start', 'index': 0, 'content_block': {'type': 'text', 'text': ''}})}\n\n"

    for chunk in _iter_text_chunks(response_text, chunk_chars=96):
        delta_payload = {
            "type": "content_block_delta",
            "index": 0,
            "delta": {"type": "text_delta", "text": chunk},
        }
        yield f"event: content_block_delta\ndata: {json.dumps(delta_payload, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0)

    yield f"event: content_block_stop\ndata: {json.dumps({'type': 'content_block_stop', 'index': 0})}\n\n"
    yield f"event: message_delta\ndata: {json.dumps({'type': 'message_delta', 'delta': {'stop_reason': 'end_turn', 'stop_sequence': None}, 'usage': {'output_tokens': len(response_text.split())}})}\n\n"
    yield f"event: message_stop\ndata: {json.dumps({'type': 'message_stop'})}\n\n"


@app.api_route("/api/hello", methods=["GET", "HEAD"])
@app.api_route("/v1/api/hello", methods=["GET", "HEAD"])
async def anthropic_hello():
    """Health/connectivity probe used by Claude Code CLI before streaming."""
    return FastJSONResponse({"status": "ok", "service": "ClickUp Brain Anthropic Proxy"})


@app.post("/v1/messages/count_tokens")
@app.post("/v1/v1/messages/count_tokens")
@app.post("/messages/count_tokens")
async def anthropic_count_tokens(request: Request):
    """Fast local token estimation for Claude Code CLI."""
    body = await request.body()
    return FastJSONResponse({"input_tokens": max(1, len(body) // 4)})


@app.post("/v1/messages")
@app.post("/v1/v1/messages")
@app.post("/messages")
async def anthropic_messages(req: AnthropicMessagesRequest, request: Request):
    """Endpoint nativo da Anthropic Messages API para Claude Code CLI e SDKs."""
    _PROXY_METRICS["requests_total"] += 1
    msg_id = f"msg_{uuid.uuid4().hex[:20]}"

    converted_messages: list[ChatMessage] = []
    if req.system:
        system_text = req.system if isinstance(req.system, str) else json.dumps(req.system)
        converted_messages.append(ChatMessage(role="system", content=system_text))

    for m in req.messages:
        content_text = ""
        if isinstance(m.content, str):
            content_text = m.content
        elif isinstance(m.content, list):
            parts = []
            for item in m.content:
                if isinstance(item, dict) and item.get("type") == "text":
                    parts.append(item.get("text", ""))
                elif isinstance(item, str):
                    parts.append(item)
            content_text = "\n".join(parts)
        converted_messages.append(ChatMessage(role=m.role, content=content_text))

    prompt = format_messages_for_clickup(converted_messages, req.model)
    logger.info(f"Anthropic /messages request for model '{req.model}' (stream={req.stream})")
    response_content = await query_fast_or_brain(prompt, req.model)

    if req.stream:
        return StreamingResponse(
            stream_anthropic_sse(response_content, req.model, msg_id),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    return _DEFAULT_RESPONSE_CLASS(
        content={
            "id": msg_id,
            "type": "message",
            "role": "assistant",
            "model": req.model,
            "content": [{"type": "text", "text": response_content}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {
                "input_tokens": len(prompt.split()),
                "output_tokens": len(response_content.split()),
            },
        }
    )


STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
MOBILE_HTML_PATH = os.path.join(STATIC_DIR, "mobile_rocket.html")
IDE_HTML_PATH = os.path.join(STATIC_DIR, "clickup_ide.html")
_mobile_html_cache: str | None = None
_ide_html_cache: str | None = None


@app.get("/mobile", response_class=HTMLResponse)
@app.get("/", response_class=HTMLResponse)
async def mobile_rocket_interface():
    """Entrega o PWA nativo ultra-leve Brain MAX Mobile Pocket Rocket."""
    global _mobile_html_cache
    if _mobile_html_cache is None:
        if os.path.exists(MOBILE_HTML_PATH):
            with open(MOBILE_HTML_PATH, encoding="utf-8") as f:
                _mobile_html_cache = f.read()
        else:
            return HTMLResponse("<h3>Brain MAX Mobile Pocket Rocket (static file missing)</h3>", status_code=404)
    return HTMLResponse(content=_mobile_html_cache, media_type="text/html; charset=utf-8")


@app.get("/ide", response_class=HTMLResponse)
async def clickup_ide_interface():
    """Entrega a Workstation Soberana ClickUp IDE (ClickUp + Code Server + Brain AI)."""
    global _ide_html_cache
    if _ide_html_cache is None:
        if os.path.exists(IDE_HTML_PATH):
            with open(IDE_HTML_PATH, encoding="utf-8") as f:
                _ide_html_cache = f.read()
        else:
            return HTMLResponse("<h3>ClickUp IDE (static file missing)</h3>", status_code=404)
    return HTMLResponse(content=_ide_html_cache, media_type="text/html; charset=utf-8")


def run_server(
    host: str | None = None,
    port: int | None = None,
):
    resolved_host = host or os.getenv("CLICKUP_BRAIN_HOST", "127.0.0.1")
    resolved_port = port or int(os.getenv("CLICKUP_BRAIN_PORT", "8123"))
    loop_impl = "uvloop" if importlib.util.find_spec("uvloop") else "asyncio"
    http_impl = "httptools" if importlib.util.find_spec("httptools") else "h11"
    logger.info(
        f"Starting ClickUp Brain Proxy (HTTP/2+GZip+ORJSON, loop={loop_impl}, http={http_impl}) "
        f"on http://{resolved_host}:{resolved_port}"
    )
    uvicorn.run(
        app,
        host=resolved_host,
        port=resolved_port,
        log_level="info",
        loop=loop_impl,
        http=http_impl,
        backlog=2048,
        timeout_keep_alive=30,
    )


if __name__ == "__main__":
    run_server()
