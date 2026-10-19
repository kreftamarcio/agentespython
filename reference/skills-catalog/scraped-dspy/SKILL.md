---
name: dspy
description: Essência otimizada do repositório stanfordnlp/dspy para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# DSPY - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~3,981
> - Tokens Compactados Otimizados: ~3,669
> - Redução de Tokens: **7.8% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `.agents/skills/writing-release-notes/SKILL.md`

---
name: writing-release-notes
description: Drafts DSPy release notes from maintainer-selected highlights and a verified, complete Git release range. Use when preparing or updating stable, beta, or release-candidate notes.
---

# Writing DSPy Release Notes

Ask what matters to the maintainer, then turn the complete release range into source-checked release notes in DSPy's established style.

## 1. Ask for highlights before drafting

Start by asking:

> Which PRs or features should headline this release? PR numbers, links, or feature names are fine. What version are we preparing, and is it stable, beta, or RC?

Use information already supplied rather than asking again. If highlights are missing, **wait for the maintainer's answer before drafting**. If they ask you to choose, inspect the range and propose highlights yourself. Their choices determine emphasis, not which changes are included in the full list.

Establish the previous release tag and target branch, tag, or commit. If unspecified, inspect releases and state a proposed baseline and target. Ask when multiple release lines make the scope ambiguous. Distinguish local `main` from `origin/main`; do not assume the checkout is current.

If the release label is undecided, explain briefly:

- Beta (`X.Y.Zb1`): APIs or behavior may still change based on testing and feedback.
- RC (`X.Y.Zrc1`): intended final behavior; would ship unchanged if no blockers are found.
- Both are prereleases. Do not describe either as stable.

For a first beta, normally use the preceding stable release as the baseline. For subsequent betas, RCs, and the final release, establish whether the maintainer wants cumulative notes since stable or incremental notes since the previous prerelease. Do not silently switch baselines.

## 2. Read precedents and establish the exact range

Read two or three published releases, including a comparable minor or patch release and a prerelease when relevant. Useful style references are [3.3.0](https://github.com/stanfordnlp/dspy/releases/tag/3.3.0), [3.3.1](https://github.com/stanfordnlp/dspy/releases/tag/3.3.1), and [3.2.0](https://github.com/stanfordnlp/dspy/releases/tag/3.2.0). Prefer newer comparable releases as conventions evolve.

Read `.github/.internal_dspyai/internals/release-checklist.md` for required release notices. This is a notes-writing task: report outstanding release prerequisites, but do not execute tagging, metadata refresh, publishing, or other release steps merely because the checklist mentions them.

Use Git and GitHub CLI, or equivalent read-only tools:

```bash
gh release list --repo stanfordnlp/dspy --limit 15
gh release view TAG --repo stanfordnlp/dspy --json body --jq .body
git status --short
git remote -v
git rev-parse --is-shallow-repository
# If shallow, fetch full history before inspecting the release range:
git fetch --quiet --unshallow origin
# Otherwise, or after unshallowing:
git fetch --quiet origin --tags
git rev-parse BASE_TAG TARGET_REF
git log --format='%H %s' BASE_TAG..TARGET_REF
git diff --stat BASE_TAG..TARGET_REF
```

Replace placeholders with the established refs. Record the resolved target commit as the draft cutoff. Do not reset or change the user's checkout to inspect it; use `git show TARGET_REF:path` and range diffs when the local files differ from the target.

Build an inventory of every change in the range, mapping commits to PR numbers, titles, URLs, and GitHub author logins:

```bash
gh pr view NUMBER --repo stanfordnlp/dspy --json number,title,body,author,url,mergeCommit
# For commits without a reliable PR number in the subject:
gh api repos/stanfordnlp/dspy/commits/SHA/pulls
```

Git reachability, not merge date or PR search results alone, determines inclusion. Deduplicate PRs spanning multiple commits. Account for direct commits explicitly. Investigate reverts, backports, and squash merges; do not advertise reverted functionality as shipped. Include maintenance, documentation, dependency, CI, and version-bump PRs, not just user-facing changes. Paginate API results if needed.

## 3. Verify what the release actually does

Read the highlighted PR bodies and relevant implementation, tests, and documentation at the target revision. Use PR titles as an index, not as sufficient evidence for behavioral claims. Resolve maintainer-provided feature names to actual changes in the range. Flag requested highlights that are not included rather than presenting them as shipped.

For each highlight, establish:

- What users can now do, or what failure is fixed.
- Defaults, opt-in switches, experimental status, and limits.
- Migration requirements: removed APIs versus deprecations with a future cutoff.
- Changes to return shapes, exceptions, dependencies, caching, concurrency, cost, or trust boundaries when relevant.
- Whether a previously published known issue is fixed, still present, or only partly addressed.

Do not imply async means parallel, a subprocess means a security sandbox, or a backend replacement means all legacy integrations are removed. Avoid performance or reliability claims unsupported by evidence. Attribute measurements and their conditions if included. Distinguish prior PR test reports from checks you actually run.

Use small examples checked against the target API. Do not invent credentials or make paid provider calls solely to draft notes. Syntax checks are not live-provider verification; state that limitation. Keep unresolved release-readiness concerns separate from the copy-ready release body.

## 4. Draft in DSPy's release style

Use this structure, omitting empty sections and adapting depth to the release:

```markdown
# DSPy VERSION

Short description of the release and the most consequential upgrade notice.

## Highlights

### Feature or outcome — @author

Explain the user benefit, important behavior, and limitations.
Include a short example when it makes the change easier to adopt.

PRs: linked PR numbers

## API and Compatibility Changes

Separate immediate breaks, future deprecations, dependency floors,
behavioral changes, and known limitations. Give concrete migration actions.

## Full PR List

### Category

- User-facing description by @author ([#NUMBER](https://github.com/stanfordnlp/dspy/pull/NUMBER)).

## Contributors

Thank human contributors; credit automation separately.

**Full Changelog:** https://github.com/stanfordnlp/dspy/compare/BASE_TAG...VERSION
```

Group the full list by the changes actually present: for example language models/adapters, agents/tools/interpreters, optimizers/evaluation, core APIs, documentation, and dependencies/CI/release engineering. Every PR appears exactly once **within the full list**; it may also be cited in highlights or migration notes. Grouped dependency bullets are acceptable only if each PR and its change remain identifiable. Include direct commits with commit links.

Use actual GitHub author logins, not inferred names or email addresses. Credit multiple authors where appropriate. Only add a first-time-contributors section if first contribution status has been verified against earlier repository history; absence from the preceding release is not proof.

For a beta or RC, add a prominent prerelease notice, an exact-version installation command, and focused requests for feedback. Keep the title, package version, and future comparison tag consistent. If the tag is not yet created, identify the comparison link as prospective in the handoff, not as a verified existing release.

Keep the prose focused on consequences and adoption, not implementation inventory. The full PR list supplies completeness; highlights supply emphasis. Match prior notes without copying stale limitations, version-specific promises, or unverified claims.

## 5. Audit completeness and hand off

Before delivering:

1. Compare the full-list PR IDs with the inventory from the exact Git range. Check for omissions, extras, and duplicates; account for direct commits and reverts.
2. Check author credits against GitHub and ensure the contributor list covers the credited human authors.
3. Verify version strings, baseline, comparison target, links, code fences, and example syntax. Distinguish lockfile updates from changed supported dependency ranges.
4. Re-read the draft for misleading defaults, missing migration actions, and claims stronger than the evidence.
5. Report the baseline, target cutoff, coverage count, and any verification limitations. Do not claim release readiness from a notes audit alone.

If the maintainer says another PR just merged, fetch again and inspect the delta from the recorded cutoff. Integrate the new behavior in both the relevant prose and full list, refresh credits, and rerun the completeness check. Do not change the original baseline. If only the version label changes, update the title, prerelease wording, installation command, filename when applicable, and comparison target together.

Return copy-ready Markdown in the conversation unless the maintainer requests a file or the established workflow already uses one. Preserve an existing draft's location and user edits when updating it. Do not add generated notes to the repository without a reason to track them.

Drafting notes does **not** authorize pushing, creating or publishing GitHub releases, tagging, changing package versions, or triggering release workflows. Perform those actions only with explicit authorization for the specific release operation.

---
## Arquivo de Referência: `docs/docs/getting-started/program-dont-prompt.md`

# Program, don’t prompt

DSPy is a declarative way to build with LLMs. 

We describe our tasks as structured inputs and outputs. Often, we compose multiple tasks into multi-step programs and agents where each piece stays independently inspectable, swappable, and tunable. DSPy handles prompt construction, context management, and optimization that tunes each step to improve the whole program.

When a step needs to act on the world (to search, fetch, or compute), we give it tools as plain Python functions. Functions also serve as metrics: you define one to grade the output, and DSPy generates a better program accordingly. The optimizer tunes the prompt for any model you pick, so a small, cheap model can often match or beat a hand-prompted frontier one..

DSPy helps us program LLMs, rather than prompting them, creating modular, maintainable and optimizable AI software.

## What we’ll learn today

In this tutorial we’ll build a haiku-writing program that starts with four lines of Python and grows into a tool-using, prompt-optimized agent. Along the way we’ll touch each of DSPy’s core components. We’ll learn:

- How to install DSPy, configure a **language model** and write a simple DSPy program.  
- What a **Signature** is, and why DSPy uses signatures instead of hand-written prompt strings.  
- What a **Module** is, how `Predict`, `ChainOfThought`, and `ReAct` differ, and when to reach for each.  
- How to compose a custom `dspy.Module` that decomposes a task into named, independent stages.  
- How to write **metrics** and use **optimizers** to compile better versions of our program.  
- How to save optimized programs and reload them.

---

**Next:** [Setting up DSPy →](installation.md)

---
## Arquivo de Referência: `README.md`

## DSPy: _Programming_—not prompting—Foundation Models

**Documentation:** [DSPy Docs](https://dspy.ai/)

----

DSPy is the framework for _programming—rather than prompting—language models_. It allows you to iterate fast on **building modular AI systems** and offers algorithms for **optimizing their prompts and weights**, whether you're building simple classifiers, sophisticated RAG pipelines, or Agent loops.

DSPy stands for Declarative Self-improving Python. Instead of brittle prompts, you write compositional _Python code_ and use DSPy to **teach your LM to deliver high-quality outputs**. Learn more via our [official documentation site](https://dspy.ai/) or meet the community, seek help, or start contributing via this GitHub repo and our [Discord server](https://discord.gg/XCGy2WDCQB).

## Documentation: [dspy.ai](https://dspy.ai)

**Please go to the [DSPy Docs at dspy.ai](https://dspy.ai)**

## Installation

```bash
pip install dspy
```

To install the very latest from `main`:

```bash
pip install git+https://github.com/stanfordnlp/dspy.git
```

## 📜 Citation & Reading More

If you're looking to understand the framework, please go to the [DSPy Docs at dspy.ai](https://dspy.ai).

If you're looking to understand the underlying research, this is a set of our papers:

**[Jul'25] [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://arxiv.org/abs/2507.19457)**       
**[Jun'24] [Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs](https://arxiv.org/abs/2406.11695)**       
**[Oct'23] [DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines](https://arxiv.org/abs/2310.03714)**     
[Jul'24] [Fine-Tuning and Prompt Optimization: Two Great Steps that Work Better Together](https://arxiv.org/abs/2407.10930)     
[Jun'24] [Prompts as Auto-Optimized Training Hyperparameters](https://arxiv.org/abs/2406.11706)    
[Feb'24] [Assisting in Writing Wikipedia-like Articles From Scratch with Large Language Models](https://arxiv.org/abs/2402.14207)         
[Jan'24] [In-Context Learning for Extreme Multi-Label Classification](https://arxiv.org/abs/2401.12178)       
[Dec'23] [DSPy Assertions: Computational Constraints for Self-Refining Language Model Pipelines](https://arxiv.org/abs/2312.13382)   
[Dec'22] [Demonstrate-Search-Predict: Composing Retrieval & Language Models for Knowledge-Intensive NLP](https://arxiv.org/abs/2212.14024.pdf)

To stay up to date or learn more, follow [@DSPyOSS](https://twitter.com/DSPyOSS) on Twitter or the DSPy page on LinkedIn.

The **DSPy** logo is designed by **Chuyi Zhang**.

If you use DSPy or DSP in a research paper, please cite our work as follows:

```
@inproceedings{khattab2024dspy,
  title={DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines},
  author={Khattab, Omar and Singhvi, Arnav and Maheshwari, Paridhi and Zhang, Zhiyuan and Santhanam, Keshav and Vardhamanan, Sri and Haq, Saiful and Sharma, Ashutosh and Joshi, Thomas T. and Moazam, Hanna and Miller, Heather and Zaharia, Matei and Potts, Christopher},
  journal={The Twelfth International Conference on Learning Representations},
  year={2024}
}
@article{khattab2022demonstrate,
  title={Demonstrate-Search-Predict: Composing Retrieval and Language Models for Knowledge-Intensive {NLP}},
  author={Khattab, Omar and Santhanam, Keshav and Li, Xiang Lisa and Hall, David and Liang, Percy and Potts, Christopher and Zaharia, Matei},
  journal={arXiv preprint arXiv:2212.14024},
  year={2022}
}
```
