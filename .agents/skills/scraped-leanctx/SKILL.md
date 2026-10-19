---
name: leanctx
description: Essência otimizada do repositório jia-gao/leanctx para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# LEANCTX - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~7,620
> - Tokens Compactados Otimizados: ~3,496
> - Redução de Tokens: **54.1% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `README.md`

# leanctx

**Drop-in prompt compression for production LLM applications.**
Cut your input-token bill by 10–40%，without sacrificing accuracy.

```python
# before
from openai import OpenAI

# after
from leanctx import OpenAI  # same interface, compressed requests
```

On the full **[LongBench v2](https://longbench2.github.io/)** set (N=503), layered on top of a compressor that is already running, leanctx removes **an extra 18.7 % of tokens** — rising to **36.7 % on prose-heavy traffic** — at a cost of 1.8 pp of accuracy. Every figure regenerates from [per-item records committed to this repo](#every-figure-here-regenerates-from-committed-data). Open-source models, runs locally, MIT-licensed. Your prompts and user data never leave your infrastructure by default.

[Quickstart](#quickstart-60-seconds) · [What makes it different](#what-makes-it-different) · [Benchmarks](#real-numbers) · [Integrations](#integrations) · [How it works](#how-it-works)

---

## What makes it different

**Loss-tolerance routing** — classify every segment of a prompt by how much
distortion it can survive, then compress each class differently.

```mermaid
flowchart TD
    A["Agent request"] --> B["Classify by loss tolerance"]
    B -->|zero tolerance| C["Verbatim<br/>byte for byte"]
    B -->|high tolerance| D["LLMLingua-2<br/>~50% removed"]
    B -->|opt-in| E["Self-LLM"]
    C --> F["Recompose + check invariants"]
    D --> F
    E --> F
    F -->|hold| G["Compressed → provider"]
    F -->|fail or timeout| H["Original → provider"]

    classDef zero fill:#e8f1fd,stroke:#2a78d6,color:#0b0b0b
    classDef high fill:#e9f4f0,stroke:#1baf7a,color:#0b0b0b
    classDef open fill:#f4f4f1,stroke:#898781,color:#0b0b0b
    class C zero
    class D high
    class H open
```

| Class | Content | Treatment | Effect |
|---|---|---|---|
| **Zero tolerance** | code, stack traces, `tool_use_id`, tool name and input, JSON | verbatim | 0 % altered |
| **High tolerance** | documentation, retrieved passages, logs, prior turns | LLMLingua-2, on-device | ~50 % removed |
| **Conditional** | low-confidence prose, oversized context | self-LLM, opt-in | 41–49 % removed |

Compression applied uniformly to a prompt will eventually damage the one part that
cannot survive being touched, and will do so unpredictably. The hard part is not
shortening text — it is deciding, inside a live request, what may be shortened at all.

---

## Quickstart (60 seconds)

```bash
pip install 'leanctx[openai,lingua]'    # or [anthropic], [gemini]
```

```python
from leanctx import OpenAI

client = OpenAI(
    leanctx_config={
        "mode": "on",
        "trigger": {"threshold_tokens": 2000},
        "routing": {"prose": "lingua"},  # route prose through LLMLingua-2
    },
)

response = client.chat.completions.create(
    model="gpt-4o-mini",
    max_tokens=512,
    messages=[{"role": "user", "content": LONG_DOCUMENT}],
)

print(response.usage.leanctx_tokens_saved)  # e.g. 1841
print(response.usage.leanctx_ratio)         # e.g. 0.49
```

> **First Lingua call loads ~1.2 GB of model weights** to `~/.cache/huggingface/`. Subsequent calls reuse the cache. Add `pip install 'leanctx[lingua]'` to opt in; without it, leanctx falls back to passthrough.

Verify the install with no API key needed:

```bash
leanctx bench list                                   # 7 registered scenarios
leanctx bench run agent-structural --workload agent  # 5 invariants enforced, exit 0 = pass
```

## Why this exists

You're building a production LLM app and your token bill is a line item:

- RAG apps with large retrieved documents
- Long-running conversational agents (LangChain / LangGraph / CrewAI)
- Document-processing pipelines
- Coding agents — Cursor-like / Claude-Code-like, with growing tool-call histories

Existing options have gaps:

- **Provider prompt caching** (Anthropic / OpenAI / Gemini) wins on stable prefixes — system prompts, tool definitions, retrieved-document pools. **It doesn't help with dynamic per-query content** (chat history, freshly retrieved docs, tool outputs). Compose with leanctx, don't choose between them.
- **Naive truncation** drops the middle of the document, exactly where many answers live. The LongBench v2 numbers above show this concretely.
- **Hosted compression APIs** (Compresr, Token Company) require sending your context to their servers. Closed-source models. leanctx is MIT-licensed, runs the model locally, and never makes outbound calls except to your existing provider.

## Real numbers

### Full LongBench v2 sweep — N=503, layered on a production compressor

The headline result. leanctx runs as a semantic pass **on top of** [ClawRouter](https://github.com/BlockRunAI/ClawRouter)'s seven structural compression layers, so the measured delta is what leanctx adds to a system that is *already* compressing. All 503 LongBench v2 questions (Tsinghua KEG, 8K–2M words), Claude Haiku 4.5 eval, temperature 0.1.

| | Avg tokens / request | vs raw | vs Leg A |
|---|---:|---:|---:|
| Raw (uncompressed) | 27,865 | — | — |
| Leg A — ClawRouter's 7 structural layers | 26,397 | −5.3 % | — |
| **Leg B — + leanctx Layer 8** | **21,470** | **−23.0 %** | **−18.7 %** |

| Accuracy | N | Leg A | Leg B | Δ |
|---|---:|---:|---:|---:|
| Overall | 503 | 45.3 % | 43.5 % | **−1.8 pp** |
| ↳ `verbatim`-routed (leanctx changed nothing) | 275 | 46.9 % | 46.9 % | 0.0 pp |
| ↳ `lingua`-routed (leanctx compressed) | 228 | 43.4 % | 39.5 % | −3.9 pp |

**Compression costs accuracy, it does not add it.** The claim is that the cost is small and bounded — 1.8 pp overall, against the −2 pp go/no-go gate set for the integration. Because 54.2 % of Layer-8 input tokens route to verbatim, the compression actually applied to eligible content is **40.8 %**; the verbatim half contributes exactly 0 to both the savings and the accuracy delta by construction.

Sub-buckets are not uniform, and the report gives all of them: `short`/`lingua` is −17.6 pp (N=68) and Single-Document QA −11.5 pp (N=78), while Lo

... [Conteúdo excedente compactado para economia de tokens] ...

---
## Arquivo de Referência: `docs/blog/data/lbv2-2026-05-03/README.md`

# LongBench v2 ablation — 2026-05-03 snapshot

Per-question JSONL records for the three runs cited in [`docs/blog/v0.3-launch.md`](../../v0.3-launch.md). Captured 2026-05-03 against `leanctx==0.3.1`.

## Setup

- **Dataset:** `THUDM/LongBench-v2`, filtered `length=short`, stratified across domains.
- **Subset:** 15 items (rate-limit-friendly; full 503-item sweep deferred to v0.3.x).
- **Eval model:** `claude-haiku-4-5`, `max_tokens=512`. Same model for all three conditions.
- **Truncation:** Head+tail to 20K tokens (mirrors LongBench's official harness for over-context items).
- **Request delay:** 30 sec between calls (50K input tokens/minute rate-limit ceiling on the test Anthropic key).
- **Reproduce:** `leanctx bench run longbench-v2` with the env vars in the blog post's "Reproduce" section.

## Files

| File | Method | Accuracy | Tokens kept |
|---|---|---:|---:|
| `baseline.jsonl` | Head+tail truncation only | 20.0 % (3/15) | 100 % of 20K cap |
| `lingua.jsonl` | leanctx Lingua, ratio=0.5 | **40.0 % (6/15)** | 43 % |
| `selfllm.jsonl` | leanctx SelfLLM (Haiku, ratio=0.3) | 26.7 % (4/15) | 1.4 % |

## Schema

Each line is one JSON object:

```
id              str    LongBench v2 _id
domain          str    one of 6 official domains
difficulty      str    easy | hard
length          str    short | medium | long
gold            str    A | B | C | D
prediction      str?   model's extracted answer or null if regex didn't match
correct         bool
pre_tokens      int    context length before compression + truncation
post_tokens     int    context length sent to the eval model
ratio           float  post_tokens / pre_tokens
duration_ms     int    per-question wall time
```

## Caveats

- n=15 is directional; statistical significance of the 20% → 40% delta is borderline (Fisher's exact two-sided p ≈ 0.18). Re-run on the full 503-item set when rate limits permit to tighten.
- Haiku at this truncation underperforms the leaderboard. Sonnet 4.5 at full context should land much higher across all conditions; the relative ordering is the load-bearing claim.
- LongBench v2 is CC BY-SA 4.0; per-question text is not redistributed here (only ids + scores).

---
## Arquivo de Referência: `integrations/clawrouter/README.md`

# ClawRouter integration — leanctx "Layer 8"

A deployable **"Layer 8"** for [ClawRouter](https://github.com/BlockRunAI/ClawRouter): a
containerized leanctx compression sidecar that adds a **semantic (LLMLingua-2) pass** on
top of ClawRouter's seven structural compression layers.

ClawRouter's `compressContext()` runs lexical/structural passes (dedup, whitespace,
dictionary, paths, JSON-compact, observation, dynamic codebook). What it intentionally
leaves untouched is the **long natural-language prose** in system/user/assistant turns —
that's exactly what leanctx compresses, while routing code, tracebacks, and structured /
tool content to **verbatim** so nothing load-bearing is dropped. The two are complementary.

```
ClawRouter request
   └─ Layers 1–7 (structural, in-process)
        └─ Layer 8  ── HTTP ──▶  leanctx sidecar (this directory)
                                   POST /compress  →  LLMLingua-2 on prose
```

This integration has two parts:

| Part | What | Status |
|------|------|--------|
| **P2a — sidecar package** | The Dockerized leanctx service here. The thing ClawRouter calls. | **here now** |
| **P2b — ClawRouter connector** | The ClawRouter-side hook that POSTs to the sidecar after Layer 7 and splices the result back. | **here now** — [`connector/`](connector/) |

> This is the *serving* sidecar. It differs from the repo-root [`Dockerfile`](../../Dockerfile),
> which is a base image that just pre-installs leanctx — this one **runs** `leanctx-serve`
> with the model baked in. Both build leanctx from the in-repo source (no PyPI release needed).

---

## Quick start (CPU)

```bash
# from the repo root
cp integrations/clawrouter/.env.example integrations/clawrouter/.env   # optional: tune ratio / threshold
docker compose -f integrations/clawrouter/docker-compose.yml up -d --build   # first build bakes the ~1.2 GB model in
./integrations/clawrouter/scripts/smoke.sh                                    # GET /health + a real /compress round-trip
```

`smoke.sh` should print something like:

```
==> GET http://localhost:8459/health
{"status":"ok","mode":"on"}
==> POST http://localhost:8459/compress  (long prose; expect output_tokens < input_tokens)
  method=lingua  in=4081  out=1744  ratio=0.427
  OK — saved 57.3% on prose
smoke: PASS
```

### GPU (production)

LLMLingua-2 is much faster on a GPU (≈ 46 ms vs. multi-second per call). Needs the
[NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html):

```bash
docker compose -f integrations/clawrouter/docker-compose.yml --profile gpu up -d --build
```

> **torch / CUDA must match your GPU.** The GPU image defaults to CUDA 12.4 (Ada/Hopper).
> For Blackwell (RTX 50-series, e.g. **5090 / sm_120**) you need torch ≥ 2.7 on CUDA 12.8:
> ```bash
> docker build -f integrations/clawrouter/Dockerfile.gpu \
>   --build-arg CUDA_IMAGE=nvidia/cuda:12.8.0-runtime-ubuntu22.04 \
>   --build-arg TORCH_INDEX_URL=https://download.pytorch.org/whl/cu128 \
>   -t leanctx-layer8:gpu .
> ```

---

## The `/compress` contract

This is the interface the **P2b connector** codes against. The service is a pure function
over a message list — same shape in, same shape out, message count preserved.

**`POST /compress`**

```jsonc
// request
{
  "messages": [
    { "role": "system",    "content": "..." },
    { "role": "user",      "content": "<long prose document>" },
    { "role": "assistant", "content": "..." },
    { "role": "tool",      "content": "<tool result>" }   // forwarded VERBATIM
  ]
}
```

```jsonc
// response
{
  "messages": [ /* same list, eligible prose turns compressed in place */ ],
  "stats": {
    "input_tokens": 2304,
    "output_tokens": 1162,
    "ratio": 0.504,            // output/input — lower is more compression
    "method": "lingua",        // or "passthrough" when nothing was eligible
    "cost_usd": 0.0            // 0 for local LLMLingua-2
  },
  "compressed_message_count": 1
}
```

**Contract guarantees** (what a connector can rely on):

- **Message count is preserved** — one-in-one-out per message; splice back by index.
- **Only `system` / `user` / `assistant` turns with *string* `content` are eligible.**
  `tool` messages and any non-string (multimodal / content-list) message are returned
  **byte-for-byte unchanged**. A lossy prose pass must never touch tool results or images.
- **Short turns are protected** — turns under `LEANCTX_SERVER_THRESHOLD` (default 1500
  tokens) pass through uncompressed, so system prompts / terse instructions are safe.
- **Fail-open is the caller's job.** If the sidecar is down or errors, the connector should
  fall back to the un-compressed messages (ClawRouter already wraps Layer 8 in try/catch).

**`GET /health`** → `{"status":"ok","mode":"on"}` — for container/orchestrator probes.

---

## Configuration

All optional; the image ships with ClawRouter-tuned defaults. Override via `.env`,
compose `environment:`, or `docker run -e`.

| Env var | Default | Meaning |
|---|---|---|
| `LEANCTX_SERVER_MODE` | `on` | `on` compresses; `off` = passthrough smoke test (no model load) |
| `LEANCTX_SERVER_THRESHOLD` | `1500` | Don't compress turns below this many tokens |
| `LEANCTX_SERVER_LINGUA_RATIO` | `0.5` | Fraction of prose tokens to **keep** (lower = more aggressive) |
| `LEANCTX_SERVER_LINGUA_DEVICE` | `cpu` / `cuda` | Inference device (GPU image sets `cuda`) |
| `LEANCTX_SERVER_DEDUP` | `off` | Leave off — ClawRouter Layer 1 already deduplicates |
| `LEANCTX_SERVER_CONFIG` | — | Full JSON Middleware config; wins over all of the above |

The same sidecar is what the
[Phase-1 benchmark](../../benchmarks/clawrouter) already measures — this directory just
packages it for deployment.
