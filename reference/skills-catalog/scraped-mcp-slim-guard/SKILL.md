---
name: mcp-slim-guard
description: Essência otimizada do repositório lennney/mcp-slim-guard para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# MCP-SLIM-GUARD - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~2,617
> - Tokens Compactados Otimizados: ~2,616
> - Redução de Tokens: **0.0% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `AGENTS.md`

# Slim Guard Agent Contract

This file defines the public repository rules for coding agents. It is a
short operational contract. Human contribution rules remain in
[CONTRIBUTING.md](CONTRIBUTING.md), security reporting remains in
[SECURITY.md](SECURITY.md), and architecture details remain in
[docs/architecture-mcp-slim-guard.md](docs/architecture-mcp-slim-guard.md).

## Scope and source of truth

- Start from the latest `main` and inspect the current worktree before editing.
- Keep one change focused on one user-visible behavior or one maintenance goal.
- Treat existing uncommitted work as user-owned. Do not reset, clean, migrate,
  or overwrite unrelated changes.
- This public repository is not the source for private workbench plans,
  hidden evaluation cases, launch drafts, credentials, or private evidence.
- Do not commit, push, publish, tag, or change external settings unless the
  user explicitly authorizes that action.

## Repository map

- `src/` contains the TypeScript runtime and public exports.
- `tests/` contains unit, integration, policy, fixture, and adversarial tests.
- `scripts/candidate/` contains candidate and package-boundary checks.
- `scripts/integration/` contains protocol, Host, and package smoke checks.
- `scripts/benchmark/` contains measurement tools. Run them only when the
  change affects a measured claim.
- `docs/` contains public architecture, setup, roadmap, and evidence.

Read the relevant source and tests before changing a public interface. Do not
move evaluation or release evidence into runtime modules.

When a directory, command, dependency, public interface, or implementation
rule changes, update this file and the relevant human-facing documentation in
the same change. Keep this file as the source of truth for agent-facing rules.

## Product invariants

Every change must preserve these boundaries:

- Authorization rejects undiscovered and unauthorized Tools.
- A business Tool call reaches the upstream server at most once.
- `read_result` never executes the upstream business Tool.
- Exact upstream results remain recoverable when delivery is projected.
- Delivery, storage, observer, or audit failures return the exact upstream
  result.
- Logs and shareable reports exclude credentials, raw arguments, result bodies,
  local paths, and private capability references.

Authorization and policy failures fail closed. Result-delivery failures fail
open to the exact upstream result.

## Code style

- Use TypeScript strict mode and preserve the existing ESM module layout.
- Use kebab-case file names, `PascalCase` for classes and types, and
  `camelCase` for variables, functions, and fields.
- Use `unknown` at untrusted boundaries. Do not add `any` without a focused
  justification and a test for the boundary behavior.
- Use Prettier for formatting and ESLint for TypeScript source checks. Do not
  hand-format generated files or weaken a rule to hide a warning.
- Keep CLI orchestration, protocol transport, policy checks, recovery storage,
  and evaluation measurement in their existing modules.
- Do not log secrets, credentials, raw Tool arguments, or full result bodies.
  Errors should identify the failed boundary without exposing sensitive data.
- Add or update a focused test with every behavior change. Prefer deterministic
  fixtures and exact assertions over timing or model-dependent assertions.

## Verification matrix

Run the smallest complete set for the changed surface:

- Fast local gate: `npm run validate`.
- Pre-push or release-candidate gate: `npm run ci`.
- Documentation or configuration: `npm run format:check`.
- TypeScript or tests: `npm run build`, `npm run typecheck`, `npm run lint`,
  `npm run format:check`, and `npm test`.
- Repository rules or package metadata: `npm run verify:governance` and
  `npm run verify:package-boundary` when package contents can change.
- CLI, routing, or stdio behavior: add `npm run smoke:protocol` or the
  relevant Host smoke.
- Compression, latency, token, or accuracy claims: run the relevant benchmark
  and include its evidence. Do not infer provider billing from local estimates.

Report exact commands, results, and skipped checks in the pull request. A
passing local check does not authorize a release.

For code review, prioritize correctness and security, then type safety, test
coverage, package boundaries, and documentation consistency. Do not use a
format-only change to hide an unrelated behavior change.

## Git and review

Use the branch, worktree, commit, tag, and pull request rules in
[CONTRIBUTING.md](CONTRIBUTING.md). Keep branches short-lived and commits
focused. Do not include private paths or internal evidence in public history.

Before editing, confirm the branch and worktree. Before handoff, show the
changed files, verification results, and any remaining uncertainty. Stop and
ask for direction when a required credential, external service, or permission
is missing.

---
## Arquivo de Referência: `README.md`

# MCP Slim Guard

MCP Slim Guard gives a host one deliberate way to reach authorized upstream
tools. It keeps input schemas intact, validates calls before the upstream is
invoked, and can recover an oversized result exactly without repeating that
invocation.

## Choose a mode

| Mode    | What the host sees                                                                                                 | Best fit                                                         |
| ------- | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------- |
| Native  | Authorized original tool names and full schemas, plus `read_result`                                                | Hosts that work well with a normal MCP catalog, including Codex  |
| Compact | `find_tool`, `call_tool`, and `read_result`; discovery returns each match's full original schema                   | A small, predictable host surface                                |
| Extreme | The Compact tool surface and schemas; only sufficiently large results receive a shorter recoverable first delivery | Context-sensitive hosts where a smaller first result is valuable |

Compact is the default for `start`. Native is the default installation plan for
Codex. Compact is the default for Claude Code; Claude Code supports Compact and
Extreme installation plans, not Native.

All modes apply the same allow/deny authorization. Compact and Extreme return at
most three discovery matches, each with the original required fields, enums, and
nested schema. A call is validated against that original schema before the
upstream server is contacted.

`find_tool` rejects unknown fields and queries longer than 256 Unicode code
points locally. It searches only the current authorized catalog and never falls
back to an unauthorized entry.

## Quick start

`0.1.1-alpha.2` is a source candidate and is not published to npm yet. From a
reviewed checkout of this candidate:

```bash
npm ci
npm run build
npm link
cd /path/to/project-with-mcp-config
mcp-slim-guard init
mcp-slim-guard validate

# Run the default Compact mode.
mcp-slim-guard start
```

`init` writes `mcp-slim-guard.yml` with version `2`. The file contains upstream
and security settings only. Select a mode in the host command, not in YAML.

```bash
# Inspect a host-specific plan without changing host files.
mcp-slim-guard plan --host codex
mcp-slim-guard plan --host claude-code --mode extreme

# Verify the configured runtime without changing Host configuration or calling a business Tool.
mcp-slim-guard verify --host codex

# Apply a reviewed plan.
mcp-slim-guard install --host codex --mode native
```

## Host entries

For Codex, use Native when you want the normal authorized MCP catalog:

```toml
[mcp_servers.slim_guard]
command = "mcp-slim-guard"
args = ["start", "--mode", "native"]
cwd = "/absolute/path/to/project"
```

For Claude Code, use Compact by default:

```json
{
  "mcpServers": {
    "slim-guard": {
      "command": "mcp-slim-guard",
      "args": ["start", "--mode", "compact"],
      "cwd": "/absolute/path/to/project"
    }
  }
}
```

See [host setup](docs/host-setup.md) for the full configuration and verification
steps.

## Configuration

```yaml
version: 2
tools:
  allow:
    - "upstream_*"
  deny:
    - "*_delete_*"
ssrf:
  mode: block
  block_private_ips: true
  allow_domains: []
  block_domains: []
rate_limit:
  default: "60/min"
injection_detection:
  enabled: true
  sensitivity: medium
  mode: block
audit:
  output: file
  filePath: mcp-slim-guard-audit.log
servers:
  upstream:
    command: npx
    args: ["-y", "@your/mcp-server"]
```

Version 1 configuration is intentionally unsupported. The removed `compressor`
section is rejected rather than migrated automatically.

## Repair an invalid call

If arguments do not match an authorized tool's original schema, Slim Guard
returns a normal MCP tool error with `structuredContent` that identifies the
schema failure and confirms that the upstream tool was not invoked. Correct the
arguments and retry; submitted argument values are not echoed in that error.

## Result recovery

When a response needs recoverable delivery, the first response includes a
`result_ref`. Use `read_result` with `query` to locate up to three bounded local
fragments, or omit `query` and follow `next_cursor` to recover the exact snapshot.
Both paths use the same immutable capture and never invoke the upstream tool again.
Do not combine `query` with `cursor`. Native and Compact use the standard delivery
boundary. Extreme uses a smaller boundary only when the initial delivered response
is at least half the size of the exact response; otherwise it passes the exact
response through unchanged.

## Evidence and checks

The repository includes a 24-task mode comparison, result-recovery fixtures,
and a 100-tool / 8,000-row stress fixture. Run the current artifacts with:

```bash
npm run build
npm run bench:task
npm run bench:compression
npm run bench:stress
npm run bench:compression:verify
```

Their reports are mode-specific and are generated locally; do not treat older
alpha benchmark figures as claims for this product line.

## Development

```bash
npm run build
npm run typecheck
npm run lint
npm test
npm run verify:package-boundary
npm run smoke:package
```

This project is an alpha. Review authorization patterns and upstream settings
before using it with privileged tools.

---
## Arquivo de Referência: `CLAUDE.md`

@./AGENTS.md @./README.md
