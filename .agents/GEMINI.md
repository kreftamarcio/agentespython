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
