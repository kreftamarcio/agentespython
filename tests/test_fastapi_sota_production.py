"""
⚡ SUÍTE DE TESTES SOTA & BENCHMARK: FASTAPI PRODUCTION BLUEPRINT (2026)
========================================================================
Validação extrema de integridade, latência, injeção de dependências,
RFC 7807 e streaming SSE compatível com OpenAI/vLLM.
"""

import asyncio
import json
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import pytest
from httpx import ASGITransport

# Adiciona o diretório reference ao sys.path para importar o blueprint
REFERENCE_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub/reference")
if str(REFERENCE_DIR) not in sys.path:
    sys.path.insert(0, str(REFERENCE_DIR))

from fastapi_sota_production_blueprint import app, lifespan


@asynccontextmanager
async def create_test_client():
    """Gera um cliente de teste ASGI com ciclo de vida (lifespan) garantido."""
    async with lifespan(app):
        transport = ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            yield client


@pytest.mark.anyio
async def test_health_check_zero_copy():
    """Verifica rota /health, serialização ORJSONResponse e headers de telemetria."""
    async with create_test_client() as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        
        # Verifica headers injetados pelo middleware
        assert "x-correlation-id" in response.headers
        assert "x-process-time-ms" in response.headers
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "FastAPI SOTA" in data["engine"]
        assert data["uptime_seconds"] >= 0.0
        assert data["timestamp"] > 0.0


@pytest.mark.anyio
async def test_correlation_id_custom_propagation():
    """Garante que um X-Correlation-ID fornecido pelo cliente seja preservado."""
    custom_cid = "apex-trace-uuid-9999"
    async with create_test_client() as client:
        response = await client.get("/health", headers={"X-Correlation-ID": custom_cid})
        assert response.status_code == 200
        assert response.headers["x-correlation-id"] == custom_cid


@pytest.mark.anyio
async def test_chat_completions_non_streaming():
    """Verifica rota /v1/chat/completions no modo síncrono/não-streaming."""
    payload = {
        "model": "gemini-2.5-pro",
        "messages": [{"role": "user", "content": "Ping"}],
        "temperature": 0.5,
        "stream": False,
    }
    async with create_test_client() as client:
        response = await client.post("/v1/chat/completions", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["model"] == "gemini-2.5-pro"
        assert len(data["choices"]) == 1
        assert "Resposta síncrona gerada." in data["choices"][0]["message"]["content"]


@pytest.mark.anyio
async def test_chat_completions_sse_streaming():
    """Verifica streaming SSE token-a-token compatível com OpenAI/vLLM."""
    payload = {
        "model": "gemini-2.5-pro",
        "messages": [{"role": "user", "content": "Olá"}],
        "temperature": 0.7,
        "stream": True,
    }
    async with create_test_client() as client:
        response = await client.post("/v1/chat/completions", json=payload)
        assert response.status_code == 200
        assert "text/event-stream" in response.headers["content-type"]
        assert response.headers["x-accel-buffering"] == "no"

        chunks = []
        received_done = False
        
        # Processa os chunks de SSE
        for line in response.text.split("\n"):
            line = line.strip()
            if not line:
                continue
            if line == "data: [DONE]":
                received_done = True
                continue
            if line.startswith("data: "):
                payload_json = json.loads(line[6:])
                assert "choices" in payload_json
                delta_content = payload_json["choices"][0]["delta"]["content"]
                chunks.append(delta_content)

        assert received_done is True
        reconstructed_text = "".join(chunks)
        assert "FastAPI é o framework mais veloz do planeta!" in reconstructed_text


@pytest.mark.anyio
async def test_rfc_7807_validation_error_handler():
    """Garante que payloads inválidos disparem payload estruturado RFC 7807 (422)."""
    # Payload sem o campo obrigatório 'messages'
    invalid_payload = {
        "model": "gemini-2.5-pro",
        "temperature": 5.0,  # Ultrapassa o máximo de 2.0
    }
    async with create_test_client() as client:
        response = await client.post("/v1/chat/completions", json=invalid_payload)
        assert response.status_code == 422
        
        err = response.json()
        assert err["type"] == "https://errors.example.com/validation-error"
        assert err["title"] == "Validation Error"
        assert err["status"] == 422
        assert "correlation_id" in err
        assert len(err["detail"]) >= 1


@pytest.mark.anyio
async def test_concurrent_stress_and_latency_percentiles():
    """Executa 60 requisições simultâneas medindo p50, p95 e taxa zero de erro."""
    concurrency = 60
    
    async with create_test_client() as client:
        async def single_call(idx: int):
            t0 = time.perf_counter()
            r = await client.get("/health", headers={"X-Correlation-ID": f"stress-{idx}"})
            lat = (time.perf_counter() - t0) * 1000.0
            return r.status_code, lat

        tasks = [single_call(i) for i in range(concurrency)]
        results = await asyncio.gather(*tasks)

        statuses = [s for s, _ in results]
        latencies = sorted([l for _, l in results])

        # 100% sucesso
        assert all(s == 200 for s in statuses)
        assert len(latencies) == concurrency

        p50 = latencies[int(len(latencies) * 0.50)]
        p95 = latencies[int(len(latencies) * 0.95)]
        p99 = latencies[int(len(latencies) * 0.99)]

        print(f"\n⚡ [Stress Benchmark - 60 Concurrent Calls]")
        print(f"   • p50: {p50:.2f} ms")
        print(f"   • p95: {p95:.2f} ms")
        print(f"   • p99: {p99:.2f} ms")
        assert p99 < 50.0
