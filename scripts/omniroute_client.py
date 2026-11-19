#!/usr/bin/env python3
"""Authenticated OmniRoute / Cheaper Inference client for the AI Engineer Skills Hub."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

HUB_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(HUB_ROOT / ".env")


def resolve_config() -> tuple[str, str]:
    """Selects active OmniRoute or Cheaper Inference endpoint and key from .env."""
    omni_key = os.getenv("OMNIROUTE_API_KEY", "").strip()
    omni_url = os.getenv("OMNIROUTE_BASE_URL", "http://127.0.0.1:20128/v1").strip().rstrip("/")
    ci_key = os.getenv("CHEAPERINFERENCE_API_KEY", "").strip()
    ci_url = os.getenv("CHEAPERINFERENCE_BASE_URL", "https://cheaperinference.com/v1").strip().rstrip("/")

    if omni_key:
        return omni_url, omni_key
    if ci_key:
        return ci_url, ci_key
    return omni_url, ""


def main() -> int:
    parser = argparse.ArgumentParser(description="OmniRoute Sovereign Client")
    parser.add_argument("prompt", nargs="?", help="Prompt para enviar ao OmniRoute")
    parser.add_argument("--model", default="auto/coding", help="Modelo ou combo (ex: auto, auto/coding, auto/fast)")
    parser.add_argument("--list-models", action="store_true", help="Lista os modelos disponiveis no endpoint")
    args = parser.parse_args()

    base_url, api_key = resolve_config()
    if not api_key:
        print("Defina OMNIROUTE_API_KEY ou CHEAPERINFERENCE_API_KEY no .env antes de executar.", file=sys.stderr)
        return 1

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    with httpx.Client(timeout=30.0) as client:
        if args.list_models:
            r = client.get(f"{base_url}/models", headers=headers)
            print(f"Status: {r.status_code}")
            print(json.dumps(r.json(), indent=2, ensure_ascii=False)[:4000])
            return 0 if r.status_code == 200 else 1

        if not args.prompt:
            parser.print_help()
            return 1

        payload = {
            "model": args.model,
            "messages": [{"role": "user", "content": args.prompt}],
            "temperature": 0.1,
            "stream": False,
        }
        r = client.post(f"{base_url}/chat/completions", headers=headers, json=payload)
        if r.status_code != 200:
            print(f"Erro HTTP {r.status_code}: {r.text[:400]}", file=sys.stderr)
            return 1
        data = r.json()
        print(data.get("choices", [{}])[0].get("message", {}).get("content", ""))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

