#!/usr/bin/env python3
"""Live audit & connection test across Chinese, Emerging Regional (UAE/India/ID/BD), Kaggle & Self-Host AIs."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB_ROOT / "src"))

from global_chinese_emerging_hub import (  # noqa: E402
    call_openai_compatible,
    get_modelscope_tokens,
    get_openrouter_keys,
    verify_safe_endpoint,
)


async def main() -> None:
    ms_tokens = get_modelscope_tokens()
    or_keys = get_openrouter_keys()
    zenmux_key = os.getenv("ZENMUX_API_KEY", "").strip()

    # 1. Anti-Phishing Gate self-test
    phish_tests = [
        verify_safe_endpoint("https://api-inference.modelscope.ai/v1/chat/completions"),
        verify_safe_endpoint("https://deepseec-login-free.xyz/v1/chat/completions"),
        verify_safe_endpoint("http://openrouter.ai/api/v1/chat/completions"),
    ]
    print("=== ANTI-PHISHING GATE SELF-TEST ===")
    for ok, msg in phish_tests:
        print(f"  -> allowed={ok} | {msg}")

    # 2. Live connections to Free-Tier Chinese AIs
    probes = []
    if ms_tokens:
        probes.append((
            "ModelScope (Alibaba): DeepSeek-V4.1-Flash",
            call_openai_compatible(
                "https://api-inference.modelscope.ai/v1/chat/completions",
                ms_tokens[0],
                "deepseek-ai/DeepSeek-V4.1-Flash",
                "Reply with exactly: MODELSCOPE_DEEPSEEK_OK",
            ),
        ))
        probes.append((
            "ModelScope (Alibaba): Kimi-K3.1-Pro",
            call_openai_compatible(
                "https://api-inference.modelscope.ai/v1/chat/completions",
                ms_tokens[min(1, len(ms_tokens) - 1)],
                "moonshotai/Kimi-K3.1-Pro",
                "Reply with exactly: MODELSCOPE_KIMI_OK",
            ),
        ))
    if or_keys:
        probes.append((
            "OpenRouter Free: Baidu ERNIE-5.5-Flash",
            call_openai_compatible(
                "https://openrouter.ai/api/v1/chat/completions",
                or_keys[0],
                "baidu/ernie-5.5-flash-preview:free",
                "Reply with exactly: OPENROUTER_ERNIE_OK",
            ),
        ))
    if zenmux_key:
        probes.append((
            "ZenMux Free Whitelist: DeepSeek-V4.1-Flash",
            call_openai_compatible(
                "https://zenmux.ai/api/v1/chat/completions",
                zenmux_key,
                "deepseek/deepseek-v4.1-flash",
                "Reply with exactly: ZENMUX_DEEPSEEK_OK",
            ),
        ))
    probes.append((
        "Local Chinese Vault (:8124): Qwen-3.8-27B",
        call_openai_compatible(
            "http://127.0.0.1:8124/v1/chat/completions",
            "",
            "qwen-3.8-27b",
            "Reply with exactly: LOCAL_VAULT_QWEN_OK",
        ),
    ))

    print("\n=== LIVE FREE-TIER CHINESE AI CONNECTION PROBES ===")
    results = []
    gathered = await asyncio.gather(*(coro for _, coro in probes))
    for (label, _), res in zip(probes, gathered):
        print(f"  [{ '200 OK' if res.get('ok') else 'FAIL' }] {label} -> {res.get('response') or res.get('error')}")
        results.append({"provider": label, **res})

    out_path = HUB_ROOT / "exports" / "GLOBAL_CHINESE_EMERGING_AI_AUDIT_2026.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "audited_at": datetime.now(UTC).isoformat(),
        "modelscope_tokens_active": len(ms_tokens),
        "openrouter_keys_active": len(or_keys),
        "anti_phishing_checks": [{"allowed": ok, "detail": msg} for ok, msg in phish_tests],
        "live_probes": results,
    }
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved audit report: {out_path}")


if __name__ == "__main__":
    asyncio.run(main())

