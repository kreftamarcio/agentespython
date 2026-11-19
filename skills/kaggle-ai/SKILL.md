---
name: kaggle-ai
description: Acesso soberano às IAs gratuitas do Kaggle Models Hub (Gemma, Llama, Qwen, DeepSeek), gerenciamento do pool de 3+ contas autenticadas (90h-120h GPU Dual-T4, 60h-80h TPU v3-8 semanais e $400 USD em benchmarks) e computação em nuvem. Acionado pelo comando de barra /kaggle-ai ou /kaggle.
---

# ⚡ Kaggle AI (Sovereign Models Hub & Cloud Accelerators)

Esta skill conecta o Antigravity IDE, o Agentes Power e o terminal ao ecossistema do **Kaggle Models Hub** e ao **Pool Multi-Contas Soberano do Kaggle**, permitindo usar centenas de modelos abertos gratuitos (Gemma 4, Llama 3.1/3.3, Qwen 2.5/3, DeepSeek-R1) e aceleradores em nuvem (GPU Dual-T4 e TPU v3-8).

---

## 💎 Capacidade Agregada do Pool (Contas Autenticadas)

| Conta | Usuário | GPU Semanal | TPU Semanal | Créditos Benchmarks | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Conta 1** | `devter123456789` | 30h Dual-T4 / P100 | 20h TPU v3-8 | $100.00 USD | Autenticada |
| **Conta 2** | `kreftamarcio` | 30h Dual-T4 / P100 | 20h TPU v3-8 | $100.00 USD | Autenticada |
| **Conta 3** | `marciokreftafontella` | 30h Dual-T4 / P100 | 20h TPU v3-8 | $100.00 USD | Autenticada |
| **Conta 4** | `devtestdevtest` | 30h Dual-T4 / P100 | 20h TPU v3-8 | $100.00 USD | Autenticada |
| **TOTAL** | **4 Contas Ativas** | **120 Horas / semana** | **80 Horas / semana** | **$400.00 USD** | **100% SOTA** |

---

## 🚀 Comandos Rápidos CLI

O utilitário `kaggle-ai` está instalado no seu `PATH` (`/home/doido/bin/kaggle-ai`):

### 1. Monitorar e Alternar Contas
```bash
# Ver cotas e conta ativa no momento
kaggle-ai accounts

# Alternar para Conta 1, 2, 3 ou 4
kaggle-ai switch 1
kaggle-ai switch 2
kaggle-ai switch 3
kaggle-ai switch 4

# Rotacionar automaticamente para a próxima conta com cota
kaggle-ai switch next
```

### 2. Explorar e Baixar IAs Gratuitas (Kaggle Models Hub)
```bash
# Listar os modelos mais quentes (Gemma, Llama, Qwen, DeepSeek)
kaggle-ai models

# Pesquisar modelos por palavra-chave
kaggle-ai models -s "gemma"
kaggle-ai models -s "llama"
kaggle-ai models -s "qwen"
kaggle-ai models -s "deepseek"

# Baixar pesos e checkpoints oficiais via KaggleHub
kaggle-ai download google/gemma-4
kaggle-ai download qwen-lm/qwen2.5
kaggle-ai download metaresearch/llama-3.1
```

### 3. Inferência Direta via Fleet
```bash
# Chat com os modelos do pool de inferência
kaggle-ai chat "Explique como funciona o KV-cache paging em vLLM"
```

### 4. Modelos Pagos via Kaggle Model Proxy ($30-$40 USD/dia)
```bash
# Auditar cotas diárias e status de autenticação das contas
kaggle-ai paid

# Modelos SOTA da frota paga:
# • openai/gpt-4o
# • anthropic/claude-3-5-sonnet
# • google/gemini-2.5-pro
# • meta/llama-3.1-405b
# • deepseek/deepseek-r1
# • qwen/qwen-2.5-72b
```

---

## 🐍 Uso em Scripts Python com `kagglehub`

```python
import kagglehub

# Download direto de modelos gratuitos com autenticação ativa
path = kagglehub.model_download("google/gemma-4")
print(f"Pesos prontos em: {path}")
```
