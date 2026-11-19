"""
⚡ ClickUp Brain OpenAI-Compatible Proxy (Sovereign Python Hub)
Bridges Continue.dev, Antigravity, and OpenAI-compatible clients to ClickUp Brain AI
via the internal ClickUp ASK_AI channel (2kzn1z2c-2378) using authenticated MCP/REST API.
"""

import asyncio
import json
import logging
import os
import time
import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

import httpx
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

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


def get_http_client() -> httpx.AsyncClient:
    """Retorna cliente httpx persistente com HTTP/2 multiplexado e keep-alive."""
    global _http_client
    if _http_client is None or _http_client.is_closed:
        _http_client = httpx.AsyncClient(
            http2=True,
            timeout=httpx.Timeout(30.0, connect=8.0),
            limits=httpx.Limits(max_keepalive_connections=16, max_connections=32),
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
    version="1.1.0",
    lifespan=lifespan,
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
    if expected and request.url.path != "/health":
        auth = request.headers.get("authorization", "")
        bearer = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
        x_key = request.headers.get("x-api-key", "").strip()
        if bearer != expected and x_key != expected:
            return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
    return await call_next(request)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "clickup-brain-opus"
    messages: list[ChatMessage]
    temperature: float | None = 0.2
    max_tokens: int | None = 4096
    stream: bool | None = False


class AnthropicMessage(BaseModel):
    role: str
    content: Any


class AnthropicMessagesRequest(BaseModel):
    model: str = "claude-3-5-sonnet"
    messages: list[AnthropicMessage]
    system: Any | None = None
    max_tokens: int | None = 4096
    temperature: float | None = 0.2
    stream: bool | None = False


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
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000) % 1000000,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }
    response = await client.post(CLICKUP_MCP_URL, headers=HEADERS, json=payload, timeout=30.0)
    response.raise_for_status()
    return _extract_mcp_payload(response)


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
        if msg.role == "system":
            system_prompts.append(msg.content)
        elif msg.role == "user":
            conversation.append(f"Usuário: {msg.content}")
        elif msg.role == "assistant":
            conversation.append(f"Assistente: {msg.content}")

    prompt_parts = []
    if system_prompts:
        prompt_parts.append("[Instruções do Sistema]:\n" + "\n".join(system_prompts))
    if conversation:
        prompt_parts.append("\n".join(conversation))

    return "\n\n".join(prompt_parts)


_BG_CLEANUP_TASKS: set[asyncio.Task] = set()
_BRAIN_RESPONSE_CACHE: dict[str, tuple[float, str]] = {}


def _is_ephemeral_enabled() -> bool:
    import os
    return os.getenv("CLICKUP_BRAIN_EPHEMERAL", "1").strip().lower() not in ("0", "false", "no")


def _get_cache_ttl() -> float:
    import os
    try:
        return max(0.0, float(os.getenv("CLICKUP_BRAIN_CACHE_TTL", "300.0")))
    except ValueError:
        return 300.0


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


async def query_clickup_brain(prompt: str) -> str:
    import hashlib

    cache_ttl = _get_cache_ttl()
    cache_key = hashlib.sha256(prompt.encode("utf-8")).hexdigest() if cache_ttl > 0 else ""
    now = time.monotonic()
    if cache_key and cache_key in _BRAIN_RESPONSE_CACHE:
        cached_at, cached_reply = _BRAIN_RESPONSE_CACHE[cache_key]
        if now - cached_at <= cache_ttl:
            logger.info("ClickUp Brain cache hit (<1ms, zero ASK_AI write)")
            return cached_reply
        _BRAIN_RESPONSE_CACHE.pop(cache_key, None)

    client = get_http_client()
    # Step 1: Send message to ASK_AI channel (reutilizando pool TCP/TLS keep-alive)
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

    # Step 2: Adaptive polling otimizado de baixa latência para replies do bot -4
    start_time = time.time()
    timeout = 120.0
    schedule = (0.12, 0.16, 0.22, 0.30, 0.45, 0.70)
    attempt = 0

    try:
        while time.time() - start_time < timeout:
            await asyncio.sleep(schedule[min(attempt, len(schedule) - 1)])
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
                        if cache_key and content:
                            if len(_BRAIN_RESPONSE_CACHE) >= 256:
                                _BRAIN_RESPONSE_CACHE.pop(next(iter(_BRAIN_RESPONSE_CACHE)))
                            _BRAIN_RESPONSE_CACHE[cache_key] = (time.monotonic(), content)
                        return content
            except Exception as e:
                logger.warning(f"Error checking replies: {e}")

        raise HTTPException(status_code=504, detail="ClickUp Brain response timed out after 120s")
    finally:
        _schedule_ephemeral_cleanup(message_id)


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
                logger.info(f"⚡ Fast-Path Chinese Vault response in {dt:.1f}ms ({len(content)} chars)")
                return content
        except Exception as e:
            logger.warning(f"Fast-path Chinese Vault error: {e}")

    return await query_clickup_brain(prompt)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "ClickUp Brain OpenAI Proxy",
        "channel": ASK_AI_CHANNEL_ID,
        "workspace": WORKSPACE_ID,
    }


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


async def stream_completion(
    response_text: str, model: str, completion_id: str
) -> AsyncGenerator[str, None]:
    created = int(time.time())

    # Emite blocos maiores em velocidade máxima de rede (sem sleep artificial de 20ms)
    words = response_text.split(" ")
    chunk_size = 24

    for i in range(0, len(words), chunk_size):
        chunk_content = " ".join(words[i : i + chunk_size])
        if i + chunk_size < len(words):
            chunk_content += " "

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
        yield f"data: {json.dumps(chunk_data)}\n\n"
        await asyncio.sleep(0)

    # Final finishing chunk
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
    yield f"data: {json.dumps(final_data)}\n\n"
    yield "data: [DONE]\n\n"


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest, request: Request):
    completion_id = f"chatcmpl-{uuid.uuid4().hex[:12]}"
    prompt = format_messages_for_clickup(req.messages, req.model)

    logger.info(f"Received completion request for model '{req.model}' (stream={req.stream})")
    response_content = await query_fast_or_brain(prompt, req.model)

    if req.stream:
        return StreamingResponse(
            stream_completion(response_content, req.model, completion_id),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    return JSONResponse(
        content={
            "id": completion_id,
            "object": "chat.completion",
            "created": int(time.time()),
            "model": req.model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": response_content},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": len(response_content.split()),
                "total_tokens": len(prompt.split()) + len(response_content.split()),
            },
        }
    )


async def stream_anthropic_sse(
    response_text: str, model: str, msg_id: str
) -> AsyncGenerator[str, None]:
    """Emite eventos SSE compatíveis com o SDK nativo da Anthropic / Claude Code."""
    # 1. message_start
    yield f"event: message_start\ndata: {json.dumps({'type': 'message_start', 'message': {'id': msg_id, 'type': 'message', 'role': 'assistant', 'content': [], 'model': model, 'stop_reason': None, 'stop_sequence': None, 'usage': {'input_tokens': 15, 'output_tokens': 1}}})}\n\n"

    # 2. content_block_start
    yield f"event: content_block_start\ndata: {json.dumps({'type': 'content_block_start', 'index': 0, 'content_block': {'type': 'text', 'text': ''}})}\n\n"

    # 3. content_block_delta em velocidade máxima de rede (sem sleep artificial)
    words = response_text.split(" ")
    chunk_size = 24
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i : i + chunk_size])
        if i + chunk_size < len(words):
            chunk += " "
        delta_payload = {
            "type": "content_block_delta",
            "index": 0,
            "delta": {"type": "text_delta", "text": chunk},
        }
        yield f"event: content_block_delta\ndata: {json.dumps(delta_payload)}\n\n"
        await asyncio.sleep(0)

    # 4. content_block_stop
    yield f"event: content_block_stop\ndata: {json.dumps({'type': 'content_block_stop', 'index': 0})}\n\n"

    # 5. message_delta
    yield f"event: message_delta\ndata: {json.dumps({'type': 'message_delta', 'delta': {'stop_reason': 'end_turn', 'stop_sequence': None}, 'usage': {'output_tokens': len(response_text.split())}})}\n\n"

    # 6. message_stop
    yield f"event: message_stop\ndata: {json.dumps({'type': 'message_stop'})}\n\n"


@app.post("/v1/messages")
@app.post("/messages")
async def anthropic_messages(req: AnthropicMessagesRequest, request: Request):
    """Endpoint nativo da Anthropic Messages API para Claude Code CLI e SDKs."""
    msg_id = f"msg_{uuid.uuid4().hex[:20]}"

    # Converter mensagens Anthropic para ChatMessage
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

    return JSONResponse(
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
    logger.info(f"Starting ClickUp Brain Proxy (HTTP/2+GZip) on http://{resolved_host}:{resolved_port}")
    uvicorn.run(app, host=resolved_host, port=resolved_port, log_level="info")


if __name__ == "__main__":
    run_server()
