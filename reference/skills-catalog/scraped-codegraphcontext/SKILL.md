---
name: scraped-codegraphcontext
description: >-
  An MCP server plus a CLI tool that indexes local code into a graph database to provide context to AI assistants.
---

# SCRAPED-CODEGRAPHCONTEXT — Skill Otimizada para Google Gemini & Antigravity

> **Métricas de Economia de Tokens:**
> - Repositório Original: `https://github.com/CodeGraphContext/CodeGraphContext`
> - Tokens Brutos Originais: ~6,980
> - Tokens Compactados Otimizados: ~2,759
> - Taxa de Redução: **60.5% economizados**

---

# 🏗️ CodeGraphContext (CGC)

**Turn code repositories into a queryable graph for AI agents.**

🌐 **Languages:**
- 🇬🇧 [English](README.md)
- 🇨🇳 [中文](docs/translations/README.zh-CN.md)
- 🇰🇷 [한국어](docs/translations/README.kor.md)
- 🇺🇦 [Українська](docs/translations/README.uk.md)
- 🇷🇺 [Русский](docs/translations/README.ru-RU.md)
- 🇯🇵 [日本語](docs/translations/README.ja.md)
- 🇮🇳 [தமிழ்](docs/translations/README.ta.md)
- 🇪🇸 Español (Soon)

🌍 **Help translate CodeGraphContext to your language by raising an issue & PR on [GitHub Issues](https://github.com/CodeGraphContext/CodeGraphContext/issues)!**

<p align="center">
  <br>
  <b>Bridge the gap between deep code graphs and AI context.</b>
  <br><br>
  <a href="https://pypi.org/project/codegraphcontext/">
    
  </a>
  <a href="https://pypi.org/project/codegraphcontext/">
    
  </a>
  <a href="LICENSE">
    
  </a>
  
  <a href="https://discord.gg/VCwUdCnn">
    
  </a>
  <br><br>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/stargazers">
    
  </a>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/network/members">
    
  </a>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/issues">
    
  </a>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/pulls">
    
  </a>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/graphs/contributors">
    
  </a>
<br><br>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/actions/workflows/test.yml">
    
  </a>
  <a href="https://github.com/CodeGraphContext/CodeGraphContext/actions/workflows/e2e-tests.yml">
    
  </a>
  <a href="http://codegraphcontext.vercel.app/">
    
  </a>
  <a href="https://codegraphcontext.vercel.app/">
    
  </a>
  <a href="https://youtu.be/KYYSdxhg1xU">
    
  </a>
</p>

A powerful **MCP server** and **CLI toolkit** that indexes local code into a graph database to provide context to AI assistants and developers. Use it as a standalone CLI for comprehensive code analysis or connect it to your favorite AI IDE via MCP for AI-powered code understanding.

---

## 📍 Quick Navigation
* [🚀 Quick Start](#-installation--quick-start) 
* [📋 Prerequisites](#-prerequisites)
* [🏃 How to Run the Project Locally](#-how-to-run-the-project-locally)
* [🌐 Supported Programming Languages](#supported-programming-languages) 
* [🛠️ CLI Toolkit](#for-cli-toolkit-mode) 
* [🤖 MCP Server](#-for-mcp-server-mode) 
* [🗄️ Database Options](#database-options)
* [🔬 SCIP indexing (optional)](#scip-indexing-optional)

---

## ✨ Experience CGC

### 👨🏻‍💻 Installation and CLI
> Install in seconds with pip and unlock a powerful CLI for code graph analysis.

### 🛠️ Indexing in Seconds
> The CLI intelligently parses your tree-sitter nodes to build the graph.

### 🤖 Powering your AI Assistant
> Use natural language to query complex call-chains via MCP.

---

## Why CodeGraphContext?

CodeGraphContext is built for the moment when plain text search stops being enough. It turns a repository into a graph of files, symbols, calls, inheritance, imports, and relationships so you can move from "where is this defined?" to "how does this actually connect?" without jumping between tools.

```mermaid
flowchart LR
  A[Source code] --> B[Tree-sitter and SCIP indexers]
  B --> C[Graph database]
  C --> D[CLI queries]
  C --> E[MCP server]
  D --> F[Direct analysis]
  E --> G[AI assistants with repo context]
```

### Comparison at a glance

| Approach | Best for | Tradeoff |
| --- | --- | --- |
| `grep` / file search | Exact string lookup | Misses relationships and code structure |
| RAG over code chunks | Natural-language retrieval | Can lose symbol-level precision |
| CodeGraphContext | Repository-wide reasoning | Requires an indexing step |

### Common use cases

- Trace call chains across files and packages.
- Understand class hierarchies, imports, and module boundaries.
- Find dead code, hotspots, and unexpected dependencies.
- Give an AI assistant the same structural context a maintainer would use.

### FAQ

- **Do I need a remote service?** No. CGC works locally with embedded backends or with external graph databases when you want them.
- **Is it only for one language?** No. It supports a broad mix of mainstream languages and keeps expanding.
- **Can I use it with an AI assistant?** Yes. That is one of the main reasons the MCP server exists.

---

## Project Details
- **Version:** 0.5.1
- **Authors:** Shashank Shekhar Singh <shashankshekharsingh1205@gmail.com>
- **License:** MIT License (See [LICENSE](LICENSE) for details)
- **Website:** [CodeGraphContext](http://codegraphcontext.vercel.app/)

---

## 👨‍💻 Maintainer
**CodeGraphContext** is created and actively maintained by:

**Shashank Shekhar Singh**  
- 📧 Email: [shashankshekharsingh1205@gmail.com](mailto:shashankshekharsingh1205@gmail.com)
- 🐙 GitHub: [@Shashankss1205](https://github.com/Shashankss1205)
- 🔗 LinkedIn: [Shashank Shekhar Singh](https://www.linkedin.com/in/shashank-shekhar-singh-a67282228/)
- 🌐 Website: [codegraphcontext.vercel.app](https://codegraphcontext.vercel.app/)

*Contributions and feedback are always welcome! Feel free to reach out for questions, suggestions, or collaboration opportunities.*

---

## Star History
[Star History Chart ↗](https://www.star-history.com/#CodeGraphContext/CodeGraphContext&Date)

---

## Features
-   **Code Indexing:** Analyzes code and builds a knowledge graph of its components.
-   **Relationship Analysis:** Query for callers, callees, class hierarchies, call chains and more.
-   **Pre-indexed Bundles:** Load famous repositories instantly with `.cgc` bundles - no indexing required! ([Learn more](docs/docs/guides/bundles.md))
-   **Live File Watching:** Watch directories for changes and automatically update the graph in real-time (`cgc watch`).
-   **Interactive Setup:** A user-friendly command-line wizard for easy setup.
-   **Dual Mode:** Works as a standalone **CLI toolkit** for developers and as an **MCP server** for AI agents.
-   **Multi-Language Support:** Full support for 23 programming languages.
-   **Flexible Database Backend:** FalkorDB Lite (Default), KuzuDB, LadybugDB, FalkorDB Remote, Nornic DB, or Neo4j (all platforms via Docker/native).

---

## 🏗️ Architecture & Workflow

CodeGraphContext parses your source code and builds a comprehensive knowledge graph. This graph can be queried directly via the CLI toolkit or exposed to AI assistants through the MCP server.

```mermaid
flowchart TD
    A[Code Repository] -->|Parsed by| B[Tree-sitter / SCIP Indexing]
    B -->|Generates| C[Knowledge Graph]
    C -->|Stored in| D[(Graph Database)]
    D -->|Queried via| E[CLI Toolkit]
    D -->|Served by| F[MCP Server]
    F -->|Provides context to| G[🤖 AI Assistant]

    classDef default fill:#1f2937,stroke:#8b5cf6,stroke-width:2px,color:#fff;
    classDef db fill:#0f172a,stroke:#3b82f6,stroke-width:2px,color:#fff;
    classDef ai fill:#312e81,stroke:#a855f7,stroke-width:2px,color:#fff;
    
    D:::db
    G:::ai
```

---

## Supported Programming Languages

CodeGraphContext provides comprehensive parsing and analysis for the following languages:

| | Language | | Language | | Language |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 🐍 | **Python** | 📜 | **JavaScript** | 🔷 | **TypeScript** |
| ☕ | **Java** | 🔵 | **C** | ➕ | **C++** |
| #️⃣ | **C#** | 🐹 | **Go** | 🦀 | **Rust** |
| 💎 | **Ruby** | 🐘 | **PHP** | 🍎 | **Swift** |
| 🎨 | **Kotlin** | 🎯 | **Dart** | 🐪 | **Perl** |
| 🌙 | **Lua** | 🚀 | **Scala** | λ | **Haskell** |
| 💧 | **Elixir** | 📜 | **Emacs Lisp (elisp)** | 🌐 | **HTML** |
| 🎨 | **CSS** | ⚛️ | **TSX** | ⛓️ | **Solidity** |
| 🏗️ | **HCL (Terraform/Terragrunt)** | | | | |

Each language parser extracts functions, classes, methods, parameters, inheritance relationships, function calls, and imports to build a comprehensive code graph.

**HCL notes:** `.tf`, `.tfvars` and `.hcl` cover Terraform, OpenTofu and Terragrunt. HCL declares
rather than calls, so it contributes blocks, variables and cross-configuration imports but no
function calls. See `docs/docs/contributing_languages.md` § HCL.

**Solidity notes:** `.sol` uses Tree-sitter via `tree-sitter-language-pack` (no SCIP). Supports Foundry remappings, modifier invocations, `using Lib for T`, and `emit` / custom-error `revert` as CALLS. See `docs/docs/contributing_languages.md` § Solidity.

**Kotlin notes:** Annotations are recorded on functions and classes as `decorators`, retaining
their arguments (`@Preview(showBackground = true)`). This makes `find_dead_code`'s
`exclude_decorated_with` usable on Kotlin and Android codebases — for example excluding
`Composable`, `Preview`, `Test` and `Provides`. That filter matches on functions, so class-level
annotations do not affect it. Annotations on interfaces, objects, constructors, parameters and
properties are not yet recorded.

---

## Database Options

CodeGraphContext supports multiple graph database backends to suit your environment:

| Feature | KuzuDB | LadybugDB | FalkorDB Lite | Neo4j / Nornic DB |
| :--- | :--- | :--- | :--- | :--- |
| **Typical default** | Cross-platform fallback when FalkorDB Lite is unavailable | Optional embedded backend | **Default on Unix** (Python 3.12+, when `falkordblite` is installed) | When explicitly configured via `cgc config db` |
| **Setup** | Zero-config / Embedded | Zero-config / Embedded | Zero-config / In-process | Docker / External |
| **Platform** | **All (Windows Native, macOS, Linux)** | **All (Windows Native, macOS, Linux)** | Unix-only (Linux/macOS/WSL) | All Platforms |
| **Use Case** | Desktop, IDE, Local development | Custom research projects | Specialized Unix development | Enterprise, Massive graphs |
| **Requirement**| `pip install kuzu` | `pip install ladybug` | `pip install falkordblite` | Neo4j Server / Docker / Nornic Cloud |
| **Speed** | ⚡ Extremely Fast | ⚡ Fast | 🚀 Scalable | 🌐 Network-dependent |
| **Persistence**| Yes (to disk) | Yes (to disk) | Yes (to disk) | Yes (server-side) |

Embedded KuzuDB/LadybugDB default to a **4 GiB** buffer pool (`CGC_EMBEDDED_BUFFER_POOL_MB`). Set that env var to another MiB value, or `0` for the library default (~80% of system RAM).

---

## SCIP indexing (optional)

When `SCIP_INDEXER=true` in your CGC config (`~/.codegraphcontext/.env`), some languages use external **SCIP** indexers for more accurate calls and inheritance than Tree-sitter heuristics alone.

**C and C++** use **scip-clang**, which requires a **`compile_commands.json`** file (a [JSON compilation database](https://clang.llvm.org/docs/JSONCompilationDatabase.html)): one entry per translation unit with the real compiler command (include paths, `-D` defines, `-std`, etc.). Without it, scip-clang cannot run; CGC logs a warning and **falls back to Tree-sitter** for that repo. Typical ways to produce the file: **CMake** with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`, or wrap your real build with **[Bear](https://github.com/rizsotto/Bear)** (e.g. `bear -- make`). CGC also looks under `build/` and `cmake-build-*/` for that filename.

