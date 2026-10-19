---
name: sqz
description: Essência otimizada do repositório ojuschugh1/sqz para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# SQZ - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~11,155
> - Tokens Compactados Otimizados: ~3,643
> - Redução de Tokens: **67.3% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `README.md`

███████╗ ██████╗ ███████╗
  ██╔════╝██╔═══██╗╚══███╔╝
  ███████╗██║   ██║  ███╔╝
  ╚════██║██║▄▄ ██║ ███╔╝
  ███████║╚██████╔╝███████╗
  ╚══════╝ ╚══▀▀═╝ ╚══════╝
  </pre>

  <strong>Pre-injection context compression and session deduplication for AI coding agents</strong>

  <sub>
    <strong>Real session stats:</strong>
    3,003 compressions ·
    <strong>178,442 tokens saved</strong> ·
    24.7% avg reduction · up to
    <strong>92%</strong> on output the model already has
  </sub>

  <a href="https://thenextgentechinsider.com/pulse/sqz-tool-cuts-llm-token-use-by-92-for-file-heavy-ai-tasks"></a>
  <a href="https://hysenlabs.com/en/projects/ojuschugh1-sqz"></a>

  <a href="https://crates.io/crates/sqz-cli"></a>
  <a href="https://www.npmjs.com/package/sqz-cli"></a>
  <a href="https://pypi.org/project/sqz/"></a>
  <a href="https://marketplace.visualstudio.com/items?itemName=ojuschugh1.sqz"></a>
  <a href="https://addons.mozilla.org/en-US/firefox/addon/sqz-context-compression/"></a>
  <a href="https://plugins.jetbrains.com/plugin/31240-sqz--context-intelligence/"></a>
  <a href="https://discord.gg/j8EEyH5dSB"></a>
  <a href="https://github.com/ojuschugh1/homebrew-sqz"></a>

  <a href="https://ojuschugh1.github.io/sqz/">Docs</a> ·
  <a href="#install">Install</a> ·
  <a href="#how-it-works">How It Works</a> ·
  <a href="#supported-tools">Supported Tools</a> ·
  <a href="#compress-any-mcp-server">MCP Proxy</a> ·
  <a href="docs/quality-benchmark.md">Benchmark</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="https://discord.gg/j8EEyH5dSB">Discord</a>

[English](README.md) | [简体中文](i18n/README.zh-CN.md) | [日本語](i18n/README.ja.md) | [한국어](i18n/README.ko.md) | [Español](i18n/README.es.md) | [Português (Brasil)](i18n/README.pt-BR.md)

---

AI coding agents spend most of their input tokens on tool output: build logs, test runs, `git status`, the same file read again after every edit. All of it goes into the context window raw, and it is re-sent on every turn after that.

sqz compresses tool output before it enters the context. Per-command formatters keep what an agent acts on (the failing test, the assertion, the `file:line`) and drop what it does not. Anything the model already has in context comes back as a short reference instead of the content. Source code passes through unchanged, and so do stack traces, migrations and credential lines.

```sh
cargo install sqz-cli sqz-mcp     # or: brew install ojuschugh1/sqz/sqz · npm i -g sqz-cli · pipx install sqz
sqz init                          # hooks + MCP server + agent guidance for every client it finds
```

  

<sub>Real output from the release binary (<code>assets/demo.tape</code>). Regenerate with <code>vhs assets/demo.tape</code>.</sub>

```
Without sqz:                              With sqz:

cat auth.py (200 lines):   1,300 tokens    1,300 tokens  (source is served in full)
cargo test (1 failure):      366 tokens      185 tokens  (failure, assertion, file:line)
sed -n '41,80p' auth.py:     260 tokens       35 tokens  (§ref:…:L41-80§ to the read above)
git status, unchanged:       166 tokens       37 tokens  (§ref:…§)
─────────────────────────────────────      ─────────────
Total:                     2,092 tokens    1,557 tokens  (26% saved, nothing dropped)
```

Single Rust binary, deterministic, no LLM calls, works offline. Every compressed result can be recovered byte-exact with `sqz expand`, except output that mentions credentials, a stack trace or a migration, which sqz never caches.

> [!NOTE]
> **Name disambiguation:** this repo, [ojuschugh1/sqz](https://github.com/ojuschugh1/sqz), is an independent project and is not affiliated with any other similarly named or working tool or other compression projects that shorten "squeeze". If you installed `sqz` / `sqz-cli` / `sqz-mcp` from crates.io, npm, PyPI, or Homebrew, it comes from this repository.

## Token Savings

> **24.7%** average reduction across 3,003 real compressions ·
> **13-token** refs for output the model already has ·
> **100%** of agent-critical facts kept in the [quality benchmark](docs/quality-benchmark.md) ·
> **0%** on source code, and on stack traces and credential lines

One developer's week, measured from actual `sqz gain` output:

```
$ sqz gain
sqz token savings (last 7 days)
──────────────────────────────────────────────────
  04-13 │                              │   2,329 saved
  04-14 │                              │       0 saved
  04-15 │███                           │  12,954 saved
  04-16 │██                            │   9,223 saved
  04-17 │████                          │  14,752 saved
  04-18 │██████████████████████████████│ 105,569 saved
  04-19 │████████                      │  30,882 saved
  04-20 │█                             │   4,334 saved
──────────────────────────────────────────────────
  Total: 3,003 compressions, 178,442 tokens saved (24.7% avg reduction)
```

### Per-command compression

Single-command compression (measured via `cargo test -p sqz-engine benchmarks`):

| Content | Before | After | Saved |
|---|---:|---:|---:|
| Repeated log lines | 148 | 39 | **74%** |
| Large JSON array | 259 | 111 | **57%** |
| JSON API response | 64 | 53 | **17%** |
| Git diff | 61 | 54 | **11%** |
| Prose/docs | 124 | 122 | **2%** |
| Stack trace (safe mode) | 82 | 82 | **0%** |

### Session-level with dedup

Anything the model already has in its context comes back as a reference. Measured with the release binary against a throwaway database, using the fixtures in `sqz/tests/quality_bench.rs` and `demo/`, in cl100k tokens of everything the agent sees (the reference plus sqz's one-line note on stderr):

| Repeat | Without sqz | With sqz | Saved |
|---|---:|---:|---:|
| Unchanged `git status` run again | 166 | 37 | **78%** |
| Lines 41-80 of a 200-line file read earlier | 260 | 35 | **87%** |
| Same `cargo test` output, nothing changed | 366 | 39 | **89%** |

A word on what actually repeats. A user who counted 92 of their own Claude Code sessions (

... [Conteúdo excedente compactado para economia de tokens] ...

---
## Arquivo de Referência: `demo/README.md`

# demo fixtures

Inputs for the README recording (`assets/demo.tape`) and the repeat-read table in the README.

- `auth.py`: a 200-line generated Python module. Read in full, then lines 41-80 re-read.
- `cargo-test.txt`: captured `cargo test` output with one failure.

Regenerate the recording from the repo root after `cargo build --release`:

```sh
vhs assets/demo.tape
```

---
## Arquivo de Referência: `docs/README.md`

# sqz: context compression for AI coding agents

sqz compresses tool output before it enters the model's context window. It runs as a shell hook on Claude Code, Gemini CLI, Copilot CLI and OpenCode, as agent guidance on Kiro, Codex, Zed, Cursor, Windsurf and Cline, as an MCP server, and as a proxy in front of any other MCP server. Deterministic Rust, no LLM calls, offline, and every compressed result can be recovered byte-exact unless it mentions credentials, a stack trace or a migration, which sqz never caches.

```sh
cargo install sqz-cli sqz-mcp     # or: brew install ojuschugh1/sqz/sqz · npm i -g sqz-cli · pipx install sqz
sqz init                          # installs a hook or agent guidance, and the MCP server where it can, for each client it finds
```

Then work as usual. `sqz stats --breakdown` shows what it saved, per command, from your own sessions. `sqz doctor` verifies the whole chain: binary, database, shell hook, which clients are actually routed through sqz, and whether anything was compressed recently.

Not installed yet? If you already use Claude Code or Kiro, `sqz discover --replay` replays your existing transcripts through the engine and reports, per client, what sqz could have saved: what a hook saves with no help from the agent, and what needs the agent to route output through sqz. It's a counterfactual estimate on your own sessions, computed locally.

## Where the tokens actually go

Across 3,003 real compressions sqz saved 178,442 tokens, a 24.7% average reduction. That number is deliberately not the headline, because most of the tools in this space are graded on ratio alone, and a compressor that hits 90% by dropping the line the agent needed has made the session more expensive.

What the data shows instead:

- **Command output dominates.** Build logs, test runs, `git status`, package installs. A 366-token `cargo test` with one failure becomes the failure, the assertion and the `file:line`, 185 tokens including sqz's own stderr line (cl100k). Commands such as `git`, `cargo`, `npm`, `pytest`, `go`, `docker ps` and `terraform` have purpose-built formatters; other output goes through a generic pipeline that folds repeated lines, leaves source code alone, and passes stack traces, migrations and credential lines through unchanged.
- **Identical file re-reads are rare.** Measured on 92 Claude Code sessions by a user who counted: 1 in 542 reads. What repeats is unchanged command output (a 13-token `§ref§`), line ranges of a file already read in full (a `§ref:HASH:L40-80§`), and files re-read after a small edit (a line-level delta through the sqz MCP tools).
- **Over-compression is tracked, not hidden.** `sqz stats` reports how often the agent re-ran a command whose output had not changed, or asked for an original back. Those regret signals sit next to the savings so you can discount the number yourself.

## Guides

- [Stop AI coding agents from re-reading the same files](stop-rereading-files.md): what repeats, the three kinds of reference, and the one path sqz cannot see.
- [MCP context compression](mcp-context-compression.md): the `sqz-mcp` tools, the proxy for any MCP server, per-client configuration.
- [Context rot vs context compression](context-rot.md): why compaction arrives late and what proactive context management looks like.
- [Choosing a context compression approach](comparison.md): shell wrappers, session dedup, MCP proxies, retrieval and LLM summarisation compared by approach, plus how to compare tools yourself.

## Measurements

- [Quality benchmark](quality-benchmark.md): compression ratio against information preservation, run as a regression test on every change. Includes the zeros and the bugs it found.
- [Token savings benchmark](benchmark.md): session-level dedup numbers, measured through the shell hook path.
- [White paper](whitepaper.md): pre-injection context compression for agentic code generation.
- [Per-formatter reductions](https://github.com/ojuschugh1/sqz/blob/main/BENCHMARKS.md), backed by fixtures.

## Integrations

- [Overview](integrations/README.md): three integration levels and a config snippet for every client.
- [Claude Code](integrations/level2/claude-code.md), [Cursor](integrations/level2/cursor.md), [Codex CLI](integrations/level2/codex.md), [all platforms](integrations/level2/all-platforms.md).
- [VS Code](integrations/level3/vscode-marketplace.md), [JetBrains](integrations/level3/jetbrains-marketplace.md), [Firefox](integrations/level3/firefox-addons.md), [Chrome](integrations/level3/chrome-web-store.md), [API proxy](integrations/level3/api-proxy.md).

## Reference

- [Source and issues](https://github.com/ojuschugh1/sqz) on GitHub. If sqz mangles a command you use daily, the best report is the command and its output; it becomes a fixture in the quality benchmark.
- API docs: [sqz-engine](https://docs.rs/sqz-engine), [sqz-mcp](https://docs.rs/sqz-mcp) on docs.rs, or [this site's copy](https://ojuschugh1.github.io/sqz/api/sqz_engine/index.html).
- [Changelog](https://github.com/ojuschugh1/sqz/blob/main/CHANGELOG.md). Machine-readable index for AI tools: [llms.txt](https://github.com/ojuschugh1/sqz/blob/main/llms.txt).

---
## Arquivo de Referência: `docs/integrations/README.md`

# sqz Platform Integrations

sqz integrates with AI coding tools at three levels, depending on how deeply the platform supports MCP and shell hooks.

## Integration Levels

### Level 1 — MCP Config Only

These platforms support MCP natively. Just add the `sqz-mcp` server to their config file.

| Platform | Config file |
|---|---|
| Continue | `~/.continue/config.json` |
| Zed | `~/.config/zed/settings.json` |

See [`level1/continue.json`](./level1/continue.json) and [`level1/zed.json`](./level1/zed.json) for ready-to-paste config snippets.

### Level 2: `sqz init` + MCP

These platforms use the CLI proxy (`sqz compress`) and the MCP server. On transparent clients (Claude Code, Gemini CLI, Copilot CLI, OpenCode) `sqz init` installs a hook or plugin that routes shell commands through sqz on its own. On advisory clients (Kiro, Codex, Zed, Cursor, Windsurf, Cline) it writes agent guidance (steering, `AGENTS.md` or a rules file), and sqz saves tokens only when the agent pipes output through `sqz compress` or calls the sqz MCP tools. `sqz init` registers the MCP server for Claude Code, Kiro, Codex, Zed and OpenCode; for the other clients add the MCP config by hand. Goose, Aider and Amp are not configured by `sqz init`; they take the MCP config only.

**Setup (all Level 2 platforms):**

```sh
# Step 1: write hooks, guidance and MCP entries for the clients sqz init supports
sqz init

# Step 2: add MCP config where sqz init does not (see platform-specific guide below)
```

Platforms: Claude Code, Cursor, Copilot, Windsurf, Gemini CLI, Codex, OpenCode, Goose, Aider, Amp

`sqz doctor` shows what was configured for each client and its tier.

See [Claude Code](./level2/claude-code.md), [Cursor](./level2/cursor.md), [Codex CLI](./level2/codex.md) and [all platforms](./level2/all-platforms.md) for platform-specific guides.

### Level 3 — Native / Deep Integration

Native extensions for VS Code, JetBrains, Chrome (5 web UIs), and API proxy mode.

| Platform | Guide |
|---|---|
| VS Code Marketplace | [`level3/vscode-marketplace.md`](./level3/vscode-marketplace.md) |
| JetBrains Marketplace | [`level3/jetbrains-marketplace.md`](./level3/jetbrains-marketplace.md) |
| Chrome Web Store | [`level3/chrome-web-store.md`](./level3/chrome-web-store.md) |
| Firefox Add-ons | [`level3/firefox-addons.md`](./level3/firefox-addons.md) |
| API proxy (OpenAI, Anthropic, Google AI) | [`level3/api-proxy.md`](./level3/api-proxy.md) |

The guides in the table cover publishing to each store; [`level3/api-proxy.md`](./level3/api-proxy.md) describes `sqz proxy`, which compresses a request body and sends it back.

---

## MCP Server Config (all platforms)

The `sqz-mcp` binary is the MCP server. The config is the same across all platforms:

```json
{
  "mcpServers": {
    "sqz": {
      "command": "sqz-mcp",
      "args": ["--transport", "stdio"],
      "env": {}
    }
  }
}
```

Make sure `sqz-mcp` is on your `PATH` (it's installed alongside `sqz`).
