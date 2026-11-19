# GEMINI.md — AI Engineer Skills Hub

## Contexto do Projeto
Este repositório é o **hub privado centralizado** de skills, prompts e ferramentas de engenharia de IA para uso exclusivo com **Google Antigravity IDE** e **Google Gemini Pro**.

## Estrutura
- `skills/` — Skills do Antigravity (formato SKILL.md com frontmatter YAML)
- `prompts/` — Prompts reutilizáveis para Gemini
- `scripts/` — Ferramentas CLI (ex: `ai-repo-scraper`)

## Regras do Projeto
1. Toda nova skill deve seguir o formato `skills/<nome>/SKILL.md` com frontmatter `name` e `description`.
2. Todo novo prompt deve seguir o formato `prompts/<nome>/<nome>.md`.
3. Scripts em Python devem ter type hints, docstrings e ser executáveis via `chmod +x`.
4. Priorizar economia de tokens: skills devem ser densas e sem boilerplate.
5. Usar `ai-repo-scraper` para importar padrões de repositórios externos.

## Comandos de Barra / Slash Commands Ativos
- `/agentes-power`: Orquestrador Soberano MoA Concatenado (T1 Raciocínio + T2 Código + T3 ModelScope)
- `/agentespython`: Orquestrador MoA Tier-4 Soberano do Cientista de Garagem de IA (18 Motores, GitLens Pro 36 modelos, Ollama Free)
- `/agentes1`: Tier 1 — Raciocínio Profundo, Provas Formais, CoT, Claude 3 Opus, DeepSeek-R1 Distill 32B
- `/agentes2`: Tier 2 — Engenharia de Código Ultra-Rápido, Groq LPU 800+ tok/s, Mistral Codestral, Qwen 2.5 Coder
- `/agentes3`: Tier 3 — Alibaba ModelScope Fleet (4 tokens), Grounding Web em Tempo Real (Tavily/Firecrawl/Exa)
- `/diretor-geral-supervisor` ou `/diretor-geral`: Supervisor Supremo L9, Evidence-First Gate, Auditoria AST
- `/claude-opus` ou `/opus`: Claude 3 Opus via Brain AI (:8123)
- `/claude-sonnet` ou `/sonnet`: Claude 3.5 Sonnet via Brain AI (:8123)
- `/claude-haiku` ou `/haiku`: Claude 3.5 Haiku via Brain AI (:8123)
- `/gpt-4o` ou `/gpt`: GPT-4o Enterprise via Brain AI (:8123)
- `/brain-coder` ou `/coder`: Staff Systems Architect (:8123)
- `/brain-sota` ou `/sota`: Universal Auto-Dispatcher SOTA (:8123)
- `/brain-workspace` ou `/workspace`: ClickUp Semantic Knowledge Engine (:8123)
- `/auditor-juridico-ia`: Auditor Jurídico Soberano & Blindagem Regulatória de IA

