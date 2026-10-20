# 🚀 AI Prompt Engineer Skills & Prompts Hub

> O repositório definitivo com as melhores **Agent Skills**, **System Prompts** e **Padrões de Engenharia de Prompt e Sistemas com IA** do mundo, extraído dos maiores projetos open-source globais (*Superpowers by obra*, *Fabric by Daniel Miessler* e comunidade).

---

## 📌 Por que este repositório existe?
A maioria dos usuários ainda usa prompts genéricos ("crie uma função em Python"). Engenheiros de prompt de alta performance utilizam **Agent Skills estruturadas** com restrições rígidas, metodologias consolidadas (TDD, Especificações Formais, Git Worktrees) e prompts de revisão sistemática.

Este repositório é uma coletânea modular pronta para ser usada em qualquer agente de IA ou IDE moderna:
* **Cursor / Windsurf**
* **Claude Code / Antigravity / Codex**
* **ChatGPT / Google Gemini / Perplexity**
* **Aider / OpenCode**

---

## 📂 Estrutura do Repositório

```text
ai-engineer-skills-hub/
├── skills/                  # Metodologias e Habilidades para Agentes de Código
│   ├── test-driven-development/       # TDD rigoroso (Red -> Green -> Refactor)
│   ├── systematic-debugging/          # Isolamento sistemático de bugs antes de alterar código
│   ├── subagent-driven-development/   # Disparo e coordenação de subagentes paralelos
│   ├── writing-plans/                 # Criação de planos de implementação sem saltos lógicos
│   ├── executing-plans/               # Execução sequencial com gates de verificação
│   ├── requesting-code-review/        # Solicitação disciplinada de code review
│   ├── receiving-code-review/         # Incorporação metódica de feedback de review
│   ├── using-git-worktrees/           # Isolamento de branches usando git worktrees
│   ├── verification-before-completion/# Verificação estrita antes de finalizar tarefas
│   └── brainstorming/                 # Exploração arquitetural com prós e contras
│
├── prompts/                 # Padrões de Prompts para Engenharia de Prompt e IA
│   ├── review_code/                   # Code review aprofundado com análise de vulnerabilidades
│   ├── create_design_document/        # Geração de documentos formais de arquitetura de software
│   ├── create_git_diff_commit/        # Geração de mensagens de commit semânticas via git diff
│   ├── create_stride_threat_model/    # Modelagem de ameaças cibernéticas (STRIDE)
│   ├── create_mermaid_visualization/  # Geração de diagramas de arquitetura em Mermaid
│   ├── explain_code/                  # Explicação técnica de códigos e algoritmos complexos
│   ├── create_coding_project/         # Bootstrap estruturado de novos projetos de software
│   ├── create_prd/                    # Elaboração de Product Requirement Documents (PRDs)
│   └── generate_code_rules/           # Geração de regras e padrões de código para o time
│
├── LICENSE                  # Licença MIT Permissiva (100% Legal)
└── README.md                # Guia Completo de Uso
```

---

## 🛠️ Como Usar no seu Fluxo de Trabalho

### 1. No Cursor / Claude Code / Antigravity
Basta apontar ou referenciar o arquivo `SKILL.md` desejado no contexto da conversa ou configurar na pasta `.agent/skills` ou `.cursorrules`:
```markdown
Siga rigorosamente as instruções da skill:
@skills/test-driven-development/SKILL.md
```

### 2. No ChatGPT / Gemini / Claude Web
Copie o conteúdo do arquivo `system.md` do prompt desejado (ex: `prompts/review_code/system.md`) e cole como **Instruções Personalizadas** ou no início da conversa.

---

## ⚖️ Licença e Legalidade (100% Legal)

Este projeto é disponibilizado sob a licença **MIT**, derivada de fontes abertas sob licenças permissivas:
* **Superpowers:** Copyright (c) 2025 Jesse Vincent ([MIT License](https://github.com/obra/superpowers))
* **Fabric:** Copyright (c) Daniel Miessler and contributors ([MIT License](https://github.com/danielmiessler/fabric))

Você tem permissão legal total para clonar, criar um fork, modificar e hospedar em sua conta pessoal do GitHub, desde que mantenha os créditos aos autores originais conforme expresso no arquivo `LICENSE`.
