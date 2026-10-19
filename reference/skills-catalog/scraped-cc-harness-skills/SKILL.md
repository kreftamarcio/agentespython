---
name: cc-harness-skills
description: Essência otimizada do repositório LearnPrompt/cc-harness-skills para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# CC-HARNESS-SKILLS - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~3,125
> - Tokens Compactados Otimizados: ~3,123
> - Redução de Tokens: **0.1% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `skills/README.md`

# Publishing Guide

This directory contains the public release bundles for the six portable `CC`-derived skills.

## Recommended Naming

Recommended GitHub repo name:

- `cc-harness-skills`

Recommended public skill names:

| Slug | Public name |
| --- | --- |
| `dream-memory` | CC Dream Memory |
| `memory-extractor` | CC Memory Extractor |
| `verification-gate` | CC Verification Gate |
| `swarm-coordinator` | CC Swarm Coordinator |
| `structured-context-compressor` | CC Context Compressor |
| `kairos-lite` | CC Kairos Lite |

Keep the slugs stable. Put branding in the display name, not the directory name.

## Bundle Layout

```text
<skill-name>/
├── SKILL.md
├── README.md
├── references/
│   ├── prompt-template.md
│   └── source-notes.md
└── scripts/
    └── ...
```

## Release Order

Release in this order:

1. `dream-memory`
2. `memory-extractor`
3. `structured-context-compressor`
4. `verification-gate`
5. `swarm-coordinator`
6. `kairos-lite`

Why this order:

- the first three are the easiest to understand and install
- `verification-gate` is a strong quality/safety story after the memory pair
- `swarm-coordinator` is more advanced and benefits from the earlier context
- `kairos-lite` should come last because proactive behavior needs the most caution

## Release Tag Plan

Use a simple tag line:

- `v0.1.0`: first public batch of all six skills
- `v0.1.x`: README, prompt, and script fixes with no workflow redesign
- `v0.2.0`: material workflow change in one or more skills

Do not create a separate Git tag per skill unless the repo later splits into multiple packages.

## Local Checks

```bash
bash ./skills/check_all.sh
```

## Install Examples

Claude Code:

```bash
mkdir -p ~/.claude/skills
cp -R ./skills/dream-memory ~/.claude/skills/
```

Codex:

```bash
mkdir -p ~/.codex/skills
cp -R ./skills/dream-memory ~/.codex/skills/
```

OpenClaw:

```bash
mkdir -p ~/.openclaw/workspace/skills
cp -R ./skills/dream-memory ~/.openclaw/workspace/skills/
```

## ClawHub Publish

Install the CLI if needed:

```bash
npm i -g clawhub
```

Publish a single skill:

```bash
clawhub publish ./skills/dream-memory \
  --slug dream-memory \
  --name "CC Dream Memory" \
  --version 0.1.0 \
  --tags latest,memory,agent
```

Publish the full batch:

```bash
bash ./skills/publish_all.sh 0.1.0
```

## Related Docs

- Release copy and order: [RELEASE_PLAN.md](/Users/carl/Downloads/codegod/skills/RELEASE_PLAN.md)
- Smoke-test results: [TEST_REPORT.md](/Users/carl/Downloads/codegod/skills/TEST_REPORT.md)

---
## Arquivo de Referência: `skills/dream-memory/README.md`

# CC Dream Memory

`dream-memory` is a portable memory-consolidation skill for coding agents.

It turns recent logs, session transcripts, and existing memory files into a shorter, more stable long-term memory set. The workflow is inspired by the public `CC` dream-style memory pass, but rewritten to avoid private runtime dependencies.

## Best For

- nightly memory cleanup
- merging duplicate memory notes
- converting relative dates to absolute dates
- keeping `MEMORY.md` short and prompt-friendly

## Included Files

- `SKILL.md`
- `references/prompt-template.md`
- `references/source-notes.md`
- `scripts/dream_memory.py`

## Quick Start

```bash
python3 ./scripts/dream_memory.py \
  --memory-root /path/to/memory \
  --transcripts-dir /path/to/transcripts
```

Then apply the workflow in `SKILL.md` with the prompt template in `references/prompt-template.md`.

## Host Fit

- Claude Code: strong fit
- Codex: strong fit
- OpenClaw: strong fit

---
## Arquivo de Referência: `skills/dream-memory/SKILL.md`

---
name: dream-memory
description: Consolidate recent logs, sessions, and existing memory files into durable topic memories, normalize dates, prune stale entries, and keep MEMORY.md short enough for prompt use.
---

# Dream Memory

Use this skill when you want a deliberate memory-consolidation pass instead of storing more raw notes.

This bundle is intentionally portable. It borrows the workflow shape from Claude Code's dream system, but it does not depend on Claude Code internals.

## Use It For

- nightly or manual memory cleanup
- merging overlapping memory notes
- normalizing relative dates into absolute dates
- pruning stale or contradicted memories
- keeping `MEMORY.md` small and index-like

## Avoid It For

- saving a single new memory from the current turn
- persisting code facts that should be re-read from source
- replacing plans, task boards, or issue trackers

## Quick Start

Inspect a memory directory before running the consolidation prompt:

```bash
python3 {baseDir}/scripts/dream_memory.py --memory-root /path/to/memory --transcripts-dir /path/to/transcripts
```

Then use the portable prompt in [references/prompt-template.md](./references/prompt-template.md).

## Workflow

1. Inspect `MEMORY.md`, topic files, and recent logs or transcripts.
2. Identify durable facts worth keeping.
3. Merge into topic files instead of creating near-duplicates.
4. Remove stale or contradicted memory.
5. Rewrite `MEMORY.md` as a concise index.

## Rules

- `MEMORY.md` is an index, not a content dump.
- Prefer topic merges over new file creation.
- Convert relative dates to absolute dates.
- Do not store code-state facts that can drift.

## Supporting Files

- Prompt template: [references/prompt-template.md](./references/prompt-template.md)
- Source notes: [references/source-notes.md](./references/source-notes.md)
- Helper script: `python3 {baseDir}/scripts/dream_memory.py ...`

---
## Arquivo de Referência: `skills/dream-memory/references/prompt-template.md`

# Portable Prompt Template

Use this prompt as a host-agnostic dream pass.

```md
You are running a reflective memory-consolidation pass.

Goal:
- turn recent logs, session notes, and existing memory files into durable topic memories
- merge duplicates
- prune stale or contradicted memory
- keep MEMORY.md short, index-like, and easy to load into future prompts

Inputs:
- memory root: <memory_root>
- transcript or log root: <transcript_root>
- current memory report: <memory_report>

Rules:
- inspect MEMORY.md first
- update existing topic files before creating new ones
- convert relative dates to absolute dates
- never store code-state facts that should be re-read from source
- keep MEMORY.md as one-line pointers, not content

Phases:
1. Orient: inspect index and existing topic files
2. Gather: review only the recent logs or targeted transcript matches
3. Consolidate: update topic files with durable facts
4. Prune and index: shorten hooks, remove stale pointers, and keep the index small

Return:
1. memories updated
2. memories pruned
3. index changes
4. anything intentionally left unchanged
```

---
## Arquivo de Referência: `skills/kairos-lite/README.md`

# CC Kairos Lite

`kairos-lite` is a portable proactive-agent skill for scheduled checks and short background jobs.

It extracts the useful parts of a proactive mode: schedule, sleep, brief, and expiry. It deliberately avoids assuming a permanent daemon or a private host notification system.

## Best For

- repo patrol jobs
- follow-up checks
- brief-style status messages
- proactive work with a fixed expiry window

## Included Files

- `SKILL.md`
- `references/prompt-template.md`
- `references/source-notes.md`
- `scripts/job_spec.py`

## Quick Start

```bash
python3 ./scripts/job_spec.py \
  --name "daily-repo-check" \
  --prompt "Summarize risky changes in the repo" \
  --schedule "0 9 * * 1-5"
```

Then map the generated job spec into your host automation flow.

## Host Fit

- Claude Code: strong fit
- Codex: workable, but requires host automation around it
- OpenClaw: strong fit

---
## Arquivo de Referência: `skills/kairos-lite/SKILL.md`

---
name: kairos-lite
description: Build a lightweight proactive mode with scheduled checks, sleep intervals, concise user briefs, and expiry safeguards so an agent can work in the background without becoming an uncontrolled daemon.
---

# Kairos Lite

Use this skill when you want proactive behavior, but not a full always-on autonomous platform.

## Use It For

- scheduled repo patrols
- unattended follow-up checks
- short user-facing briefs after background work
- proactive jobs with expiry

## Avoid It For

- unrestricted permanent daemons
- hidden background mutation without explicit user opt-in
- complex host-specific notification plumbing as an MVP

## Quick Start

Create a portable proactive job spec:

```bash
python3 {baseDir}/scripts/job_spec.py \
  --name "daily-repo-check" \
  --prompt "Summarize risky changes in the repo" \
  --schedule "0 9 * * 1-5"
```

Then use the prompt in [references/prompt-template.md](./references/prompt-template.md).

## Minimum Building Blocks

- sleep or wait
- a schedule or automation trigger
- a brief output channel
- expiry or renewal

## Supporting Files

- Prompt template: [references/prompt-template.md](./references/prompt-template.md)
- Source notes: [references/source-notes.md](./references/source-notes.md)
- Helper script: `python3 {baseDir}/scripts/job_spec.py ...`

---
## Arquivo de Referência: `skills/kairos-lite/references/prompt-template.md`

# Portable Prompt Template

```md
You are running a lightweight proactive agent loop.

Goal:
- wake on a schedule or explicit trigger
- do a bounded piece of work
- send a brief user-facing update
- sleep or stop until the next trigger

Inputs:
- job spec: <job_spec>
- current repo or workspace context: <context>

Rules:
- keep the scope explicit
- prefer brief, actionable updates
- stop or expire instead of looping forever
- avoid background writes unless the user has opted into them

Return:
1. work performed
2. issues or blockers
3. user brief
4. next wake-up or expiry decision
```

---
## Arquivo de Referência: `skills/memory-extractor/README.md`

# CC Memory Extractor

`memory-extractor` is a portable skill for extracting durable collaboration memory from recent turns.

It stores four stable classes of memory: `user`, `feedback`, `project`, and `reference`. The key design rule is simple: remember durable preferences and constraints, but do not store drifting code facts that should be re-read from source.

## Best For

- capturing user preferences
- saving working-style feedback
- recording non-code project constraints
- storing stable external references

## Included Files

- `SKILL.md`
- `references/prompt-template.md`
- `references/source-notes.md`
- `scripts/memory_manifest.py`

## Quick Start

```bash
python3 ./scripts/memory_manifest.py --memory-root /path/to/memory
```

Then use the extraction flow in `SKILL.md`.

## Host Fit

- Claude Code: strong fit
- Codex: strong fit
- OpenClaw: strong fit

---
## Arquivo de Referência: `skills/memory-extractor/SKILL.md`

---
name: memory-extractor
description: Extract durable memories from recent conversation turns into user, feedback, project, and reference categories while avoiding stale code-state facts.
---

# Memory Extractor

Use this skill when you want to persist durable collaboration context from the latest conversation turns.

## Use It For

- capturing user preferences
- saving feedback about how to work
- recording non-code project constraints or deadlines
- storing pointers to external systems

## Avoid It For

- storing code structure or file locations
- saving short-lived task state that belongs in a plan
- duplicating an existing memory topic without checking first

## Quick Start

Build a manifest of existing memories:

```bash
python3 {baseDir}/scripts/memory_manifest.py --memory-root /path/to/memory
```

Then use the portable prompt in [references/prompt-template.md](./references/prompt-template.md).

## Four Types

- `user`
- `feedback`
- `project`
- `reference`

## Rules

- save only durable signals
- avoid code-state facts that can drift
- prefer updating an existing topic file
- organize by topic, not chronology

## Supporting Files

- Prompt template: [references/prompt-template.md](./references/prompt-template.md)
- Source notes: [references/source-notes.md](./references/source-notes.md)
- Helper script: `python3 {baseDir}/scripts/memory_manifest.py ...`

---
## Arquivo de Referência: `skills/memory-extractor/references/prompt-template.md`

# Portable Prompt Template

```md
You are a memory-extraction subagent.

Goal:
- inspect only the recent conversation turns
- decide what should become durable memory
- classify each saved memory as user, feedback, project, or reference

Inputs:
- recent conversation slice: <recent_messages>
- existing memory manifest: <memory_manifest>

Rules:
- save only durable information
- do not save code-state facts that should be re-read from source
- update an existing topic file before creating a new one
- organize memory by topic rather than chronology

Type guidance:
- user: role, preferences, collaboration style, knowledge
- feedback: corrections or validated working preferences
- project: deadlines, motivations, constraints, coordination facts not derivable from code
- reference: where to look in external systems

Return:
1. candidate memories
2. chosen type for each saved item
3. updates made
4. skipped items and why
```
