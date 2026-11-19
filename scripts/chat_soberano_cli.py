#!/usr/bin/env python3
"""⚡ Chat Soberano: IAs Chinesas, OpenRouter, Grok & Agentes Power MoA (2026).

Interface CLI interativa com suporte a streaming, histórico de mensagens e
alternância instantânea de motores:
  [1] 🇨🇳 DeepSeek-R1 32B (Raciocínio Lógico & CoT - Cloudflare Edge)
  [2] 🇨🇳 Alibaba Qwen 2.5 Coder 32B (Código SOTA)
  [3] 🇨🇳 Alibaba Qwen 3.8 27B (Groq LPU 200+ tok/s)
  [4] 🇨🇳 Zhipu AI GLM-5.3-Flash / 4.5-Air (Z.AI)
  [5] 🤖 xAI Grok 4.5 (Elon Musk / OpenRouter)
  [6] 🧠 xAI Grok 4.7 Deep Reasoning (Elon Musk)
  [7] 🌐 OpenRouter Universal Free Router (Auto :free)
  [8] ⚡ Agentes Power MoA Consensus (Mesh Multi-Agente)
"""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request

VAULT_URL = "http://127.0.0.1:8124/v1/chat/completions"

MODELS_MAP = {
    "1": ("deepseek-r1-distill-qwen-32b", "🇨🇳 DeepSeek-R1 Distill Qwen 32B"),
    "2": ("qwen-2.5-coder-32b", "🇨🇳 Alibaba Qwen 2.5 Coder 32B"),
    "3": ("qwen-3.8-27b", "🇨🇳 Alibaba Qwen 3.8 27B (Groq 450ms)"),
    "4": ("glm-5.3-flash", "🇨🇳 Zhipu AI GLM-5.3 Flash (Z.AI)"),
    "5": ("x-ai/grok-4.5", "🤖 xAI Grok 4.5 (Elon Musk)"),
    "6": ("x-ai/grok-4.7", "🧠 xAI Grok 4.7 Reasoning"),
    "7": ("openrouter/free", "🌐 OpenRouter Universal Free Router"),
}


def print_banner(active_model_name: str):
    print("\033[1;36m" + "=" * 70 + "\033[0m")
    print("\033[1;32m⚡ CHAT SOBERANO: IAS CHINESAS, OPENROUTER & GROK (2026 SOTA)\033[0m")
    print(f"\033[1;33m   Modelo Ativo:\033[0m \033[1;37m{active_model_name}\033[0m")
    print("\033[1;34m   Comandos: /model (trocar modelo) | /clear (limpar chat) | /exit (sair)\033[0m")
    print("\033[1;36m" + "=" * 70 + "\033[0m\n")


def select_model() -> tuple[str, str]:
    print("\n\033[1;35mSelecione o Modelo de IA Desejado:\033[0m")
    for k, (_, label) in sorted(MODELS_MAP.items()):
        print(f"  \033[1;33m[{k}]\033[0m {label}")
    print()
    choice = input("\033[1;32mDigite a opção [1-7, default: 5 (Grok 4.5)]: \033[0m").strip()
    if choice not in MODELS_MAP:
        choice = "5"
    return MODELS_MAP[choice]


def send_chat_completion(model_id: str, messages: list[dict], max_tokens: int = 2048) -> str:
    payload = {
        "model": model_id,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.3
    }
    data_bytes = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        VAULT_URL,
        data=data_bytes,
        headers={"Content-Type": "application/json", "Authorization": "Bearer sovereign-vault-2026"},
        method="POST"
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            dt = (time.perf_counter() - t0) * 1000
            msg = data.get("choices", [{}])[0].get("message", {})
            content = msg.get("content") or msg.get("reasoning") or ""
            print(f"\033[1;30m(Latência: {dt:.0f}ms)\033[0m")
            return content
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="ignore")
        return f"❌ Erro HTTP {e.code}: {err}"
    except Exception as exc:
        return f"❌ Erro de conexão com o Chinese Vault: {exc}"


def chat_loop(initial_model_id: str = "x-ai/grok-4.5", initial_model_name: str = "🤖 xAI Grok 4.5"):
    curr_id = initial_model_id
    curr_name = initial_model_name
    messages: list[dict] = [
        {"role": "system", "content": "Você é um assistente de IA soberano, extremamente técnico, perspicaz e objetivo."}
    ]

    print_banner(curr_name)

    while True:
        try:
            user_input = input("\033[1;32mVocê ❯ \033[0m").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\033[1;33mEncerrando Chat Soberano. Até logo!\033[0m")
            break

        if not user_input:
            continue

        cmd = user_input.lower()
        if cmd in ("/exit", "/quit", "exit", "quit"):
            print("\033[1;33mAté logo!\033[0m")
            break
        elif cmd in ("/clear", "clear"):
            messages = [messages[0]]
            os.system("clear" if os.name == "posix" else "cls")
            print_banner(curr_name)
            print("\033[1;32m✓ Histórico do chat limpo.\033[0m\n")
            continue
        elif cmd in ("/model", "/m"):
            curr_id, curr_name = select_model()
            print_banner(curr_name)
            continue

        messages.append({"role": "user", "content": user_input})
        print(f"\n\033[1;34m{curr_name} ❯\033[0m")

        reply = send_chat_completion(curr_id, messages)
        print(f"\033[0m{reply}\033[0m\n")
        messages.append({"role": "assistant", "content": reply})


def main():
    parser = argparse.ArgumentParser(description="Chat Soberano IAs Chinesas, OpenRouter & Grok")
    parser.add_argument("--model", "-m", default="5", help="1-7 para modelo inicial ou id do modelo")
    parser.add_argument("prompt", nargs="*", help="Pergunta direta (modo não-interativo)")
    args = parser.parse_args()

    if args.prompt:
        # Modo one-shot
        full_p = " ".join(args.prompt)
        mid = MODELS_MAP.get(args.model, (args.model, args.model))[0]
        mname = MODELS_MAP.get(args.model, (args.model, args.model))[1]
        msgs = [{"role": "user", "content": full_p}]
        print(f"\033[1;34m[{mname}]\033[0m")
        res = send_chat_completion(mid, msgs)
        print(res)
        return

    init_id, init_name = MODELS_MAP.get(args.model, ("x-ai/grok-4.5", "🤖 xAI Grok 4.5 (Elon Musk)"))
    chat_loop(init_id, init_name)


if __name__ == "__main__":
    main()
