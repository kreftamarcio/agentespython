#!/usr/bin/env python3
"""Testes determinísticos L9 para otimizações do ClickUp, Brain MAX e Proxy :8123."""

from __future__ import annotations

import asyncio
import contextlib
import json
import sys
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import httpx
from fastapi.testclient import TestClient

HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))

import src.clickup_brain_proxy as proxy_mod  # noqa: E402
from src.masterclass_clickup_brainmax_optimization_engine import (  # noqa: E402
    ClickUpOptimizationMath,
    audit_clickup_brainmax_ecosystem,
    migrate_clickup_to_ssd,
    prune_old_ide_extensions,
)


def test_iter_text_chunks_preserves_python_indentation_and_newlines() -> None:
    sample = "def turbo_fn(x: int) -> int:\n    if x > 0:\n        return x * 2\n    return 0\n" * 4
    rebuilt = "".join(proxy_mod._iter_text_chunks(sample, chunk_chars=24))
    assert rebuilt == sample


def test_lru_cache_promotes_recently_used_entry(monkeypatch: Any) -> None:
    proxy_mod._BRAIN_RESPONSE_CACHE.clear()
    monkeypatch.setenv("CLICKUP_BRAIN_CACHE_MAX_ITEMS", "32")
    monkeypatch.setenv("CLICKUP_BRAIN_CACHE_TTL", "120")

    for i in range(32):
        proxy_mod._cache_put(f"k{i}", f"v{i}", 120.0)

    # Acessar k0 deve promovê-lo ao topo do LRU
    assert proxy_mod._cache_get("k0", 120.0) == "v0"
    proxy_mod._cache_put("k32", "v32", 120.0)

    assert len(proxy_mod._BRAIN_RESPONSE_CACHE) == 32
    assert proxy_mod._cache_get("k0", 120.0) == "v0"
    assert proxy_mod._cache_get("k1", 120.0) is None


def test_single_flight_coalescing_deduplicates_concurrent_ask_ai(monkeypatch: Any) -> None:
    proxy_mod._BRAIN_RESPONSE_CACHE.clear()
    proxy_mod._IN_FLIGHT_FUTURES.clear()
    before_coalesced = proxy_mod._PROXY_METRICS["coalesced_hits"]

    calls = 0

    async def fake_roundtrip(prompt: str) -> str:
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.05)
        return f"OK:{prompt[:16]}"

    monkeypatch.setattr(proxy_mod, "_execute_ask_ai_roundtrip", fake_roundtrip)

    async def _run() -> list[str]:
        return await asyncio.gather(
            proxy_mod.query_clickup_brain("otimizar clickup prompt unico"),
            proxy_mod.query_clickup_brain("otimizar clickup prompt unico"),
            proxy_mod.query_clickup_brain("otimizar clickup prompt unico"),
        )

    results = asyncio.run(_run())
    assert calls == 1
    assert results == ["OK:otimizar clickup"] * 3
    assert proxy_mod._PROXY_METRICS["coalesced_hits"] >= before_coalesced + 2


def test_mcp_call_atomic_ids_and_circuit_breaker(monkeypatch: Any) -> None:
    proxy_mod._MCP_CONSECUTIVE_FAILURES = 0
    proxy_mod._MCP_CIRCUIT_OPEN_UNTIL = 0.0

    seen_ids: list[int] = []

    class FakeOkClient:
        async def post(self, url: str, **kwargs: Any) -> httpx.Response:
            payload = kwargs["json"]
            seen_ids.append(payload["id"])
            return httpx.Response(
                200,
                json={"jsonrpc": "2.0", "id": payload["id"], "result": {"structuredContent": {"ok": True}}},
            )

    async def _ok_calls() -> None:
        c = FakeOkClient()
        await proxy_mod.mcp_call(c, "tool_a", {})  # type: ignore[arg-type]
        await proxy_mod.mcp_call(c, "tool_b", {})  # type: ignore[arg-type]

    asyncio.run(_ok_calls())
    assert len(seen_ids) == 2
    assert seen_ids[1] > seen_ids[0]

    # Simular 5 falhas seguidas para acionar o circuit breaker
    fake_err_client = AsyncMock()
    fake_err_client.post.side_effect = httpx.ConnectError("upstream down")

    async def _trip_breaker() -> int:
        for _ in range(5):
            with contextlib.suppress(httpx.ConnectError):
                await proxy_mod.mcp_call(fake_err_client, "tool_fail", {})
        try:
            await proxy_mod.mcp_call(fake_err_client, "tool_fail", {})
        except proxy_mod.HTTPException as exc:
            return exc.status_code
        return 0

    status_code = asyncio.run(_trip_breaker())
    assert status_code == 503
    proxy_mod._MCP_CONSECUTIVE_FAILURES = 0
    proxy_mod._MCP_CIRCUIT_OPEN_UNTIL = 0.0


def test_proxy_endpoints_and_static_ui_hardening() -> None:
    client = TestClient(proxy_mod.app)
    r_health = client.get("/health")
    assert r_health.status_code == 200
    h_json = r_health.json()
    assert h_json["status"] == "healthy"
    assert "cache_entries" in h_json

    r_metrics = client.get("/metrics")
    assert r_metrics.status_code == 200
    m_json = r_metrics.json()
    assert "cache_hit_ratio" in m_json
    assert "coalesced_hits" in m_json

    ide_html = (HUB_ROOT / "src/static/clickup_ide.html").read_text(encoding="utf-8")
    assert "function escapeHtml(" in ide_html
    assert "mode === 'coder'" in ide_html
    assert "stream: true" in ide_html

    mobile_html = (HUB_ROOT / "src/static/mobile_rocket.html").read_text(encoding="utf-8")
    assert "chatHistory" in mobile_html
    assert "text/event-stream" in mobile_html
    assert "stream: true" in mobile_html


def test_masterclass_math_and_audit_integrity() -> None:
    assert ClickUpOptimizationMath.generalized_amdahl([(0.5, 4.0), (0.5, 1.0)]) == 1.6
    assert ClickUpOptimizationMath.random_4k_io_latency_ms(4000, False) < ClickUpOptimizationMath.random_4k_io_latency_ms(4000, True)
    assert ClickUpOptimizationMath.v8_gc_pause_ms(1280) < ClickUpOptimizationMath.v8_gc_pause_ms(2048)
    assert ClickUpOptimizationMath.single_flight_mcp_savings(4) == 75.0

    audit = audit_clickup_brainmax_ecosystem()
    assert json.loads(json.dumps(audit))["storage_topology"]
    assert audit["memory_zram"]["mem_total_mb"] > 0

    ssd_dry = migrate_clickup_to_ssd(dry_run=True)
    assert ssd_dry["ok"] is True and ssd_dry["dry_run"] is True
    ext_dry = prune_old_ide_extensions(dry_run=True)
    assert ext_dry["ok"] is True and ext_dry["dry_run"] is True
