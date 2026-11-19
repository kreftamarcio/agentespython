# COMPÊNDIO TÉCNICO E CIENTÍFICO PHD: GOOGLE ADK TOOLS & CIBERSEGURANÇA DE FRONTEIRA

> [!IMPORTANT]
> **Fonte Original do Estudo**: [https://share.gemini.google/mjhUnBtKrYrm](https://share.gemini.google/mjhUnBtKrYrm)  
> **Homologação**: Coronel Revisor L9 & Diretor Geral Supervisor  
> **Arquitetura**: Google ADK Runner + NVIDIA NeMo Guardrails + DuckDB v1.2+ & Parquet Zstd L19  
> **Custo de Operação**: R$ 0,00 (100% Zero Cost / Local Host)

---

## 1. Google ADK (Agent Development Kit): Engenharia de Ferramentas e Runtimes

O Google ADK redefine o desenvolvimento de agentes eliminando a camada excessiva de código intermediário (*glue code*) exigida por bibliotecas como LangChain ou CrewAI.

```mermaid
flowchart TD
    subgraph Client["Ambiente Local (ADK Runner)"]
        User["Usuário / Consulta"] --> Runner["ADK Runner"]
        Runner --> ToolsLocal["Function Tools Locais (get_current_time, SQLite)"]
        Runner --> ThirdParty["Third-Party Tools (LangchainTool Wrapper)"]
    end

    subgraph GeminiServer["Google AI Studio / Gemini Server-Side"]
        Runner -- "tool_request / tool_response" --> Gemini["Modelos Gemini 2.0 / 3.0"]
        Gemini --> BuiltIn["Built-in Tools (Google Search, Code Executor)"]
    end

    subgraph Sync["Sincronização de Histórico"]
        Gemini -. "include_server_side_tool_invocations=True" .-> Runner
    end
```

### 1.1 O Desafio do *Context Splitting* e a Solução Nativa
Quando um agente interage simultaneamente com ferramentas locais (executadas na máquina do cliente) e ferramentas nativas *Built-in* (executadas nos servidores do Google, como `google_search` ou `BuiltInCodeExecutor`), ocorre uma bifurcação perigosa de histórico se os eventos de servidor não retornarem ao cliente.
- **Configuração Obrigatória**:
  ```python
  from google.genai.types import GenerateContentConfig

  config = GenerateContentConfig(
      include_server_side_tool_invocations=True,
      temperature=0.0
  )
  ```

### 1.2 Auditoria do Agente de Reembolso CampusX
O estudo de caso da EdTech (banco SQLite `campusx.db`) implementa 6 ferramentas modulares:
1. `identify_student` (Anti-IDOR: o identificador deve vir de sessão JWT e não de entrada livre no chat).
2. `get_my_enrollments` (Listagem relacional de matrículas ativas).
3. `get_refund_policy` (Janela de 7 dias e conclusão inferior a 20%).
4. `check_refund_eligibility` (Cálculo determinístico no código da ferramenta, blindado contra persuasão via prompt injection).
5. `request_refund` (Alteração de estado transacional `active` -> `refund_requested` com sanitização HTML para barrar Stored XSS).
6. `get_refund_status` (Acompanhamento assíncrono de status).

---

## 2. Fundamentos Físico-Matemáticos da Cibersegurança em Transformers

### 2.1 Inseparabilidade entre Plano de Controle e Plano de Dados (LLM01)
Nos processadores clássicos (Von Neumann), existe separação rígida de hardware entre código executável e buffers de dados (bits NX, anéis de privilégio Ring 0 vs Ring 3). Em um Transformer autorregressivo, o modelo processa uma única sequência concatenada $X = [S_{\text{sys}} \mathbin{\Vert} D_{\text{rag}} \mathbin{\Vert} U_{\text{user}}]$.

Na atenção causal multi-cabeça:
$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}} + M\right) V
$$
O peso de atenção que o token $t$ atribui ao token anterior $j$ é dado por:
$$
\alpha_{tj} = \frac{\exp\left(\frac{q_t \cdot k_j}{\sqrt{d_k}}\right)}{\sum_{m=1}^{t} \exp\left(\frac{q_t \cdot k_m}{\sqrt{d_k}}\right)}
$$
Em ataques de **Prompt Injection** (seja direto por *Piggybacking* e *Role Spoofing*, ou indireto por documentos envenenados), o adversário projeta a sequência $U_{\text{adv}}$ para que seus produtos escalares $q_t \cdot k_j$ superem exponencialmente os produtos com o System Prompt $S_{\text{sys}}$:
$$
\sum_{j \in U_{\text{adv}}} \alpha_{tj} \gg \sum_{m \in S_{\text{sys}}} \alpha_{tm}
$$
Isso faz com que a distribuição condicional sobre o vocabulário $\mathcal{V}$ colapse na intenção do atacante, provando que **a injeção de prompt é uma vulnerabilidade estrutural intrínseca ao mecanismo de atenção semântica**.

### 2.2 Geometria Hiperesférica $\mathbb{S}^{d-1}$ e Envenenamento por Hubness (LLM04/LLM08)
Em sistemas RAG de alta dimensão ($d = 1536$), certos vetores tornam-se "hubs" geométricos devido à concentração de medida, surgindo como vizinhos mais próximos de um número anormal de consultas. O atacante otimiza um documento envenenado $d_{\text{poison}} = [d_{\text{trigger}} \mathbin{\Vert} d_{\text{payload}}]$ para forçar a recuperação semântica:
$$
\mathbb{E}_{q \sim \mathcal{Q}_{\text{target}}} \left[\langle f_\phi(q), f_\phi(d_{\text{poison}}) \rangle\right] > \max_{d \in \mathcal{D}_{\text{legit}}} \langle f_\phi(q), f_\phi(d) \rangle
$$
A mitigação exige:
- Assinatura criptográfica HMAC-SHA256 de proveniência na ingestão.
- Verificação de anomalia de frequência de recuperação (Hubness scoring).

### 2.3 Teoria de Grafos em *Vulnerability Chaining* $G = (V, E)$
Modelos de fronteira (como *Anthropic Mythos Preview / Project Glasswing*) superam analistas humanos ao descobrirem caminhos de exploração compostos por vulnerabilidades de baixa severidade:
$$
\mathcal{P}^* = \arg\min_{\mathcal{P}: v_{\text{ext}} \rightsquigarrow v_{\text{crown}}} \sum_{e \in \mathcal{P}} c(e)
$$
Equipes tradicionais ignoram falhas individuais com CVSS $\le 4.0$, enquanto agentes ofensivos concatenam 3 a 5 falhas moderadas em um exploit de severidade máxima em questão de minutos.

---

## 3. O Colapso do *Zero-Day Clock* e a Governança Executiva

| Ano / Era | MTTE (Mean Time to Exploit) | MTTP (Mean Time to Patch) | Probabilidade de Violação $P(\text{Breach}) = \frac{\text{MTTP}}{\text{MTTE} + \text{MTTP}}$ | Dinâmica Estrutural |
| :--- | :---: | :---: | :---: | :--- |
| **2024** | 56 dias | 30 dias | ~34.8% | *Patch Tuesday* mensal viável |
| **2025** | 23 dias | 30 dias | ~56.6% | Invasores rompem a janela mensal |
| **2026/2027** | **Minutos (~0.01 dias)** | >7 dias | **~99.9%** | **73% a 90%+ dos ataques ocorrem como Zero-Days** |

### O Modelo "Diamante de Supervisores" (McKinsey)
A pirâmide clássica de analistas N1/N2/N3 executando triagem manual é substituída pelo Diamante de Supervisores:
- **Camada Inferior**: Agentes autônomos realizam triagem contínua, correlacionam telemetria e geram propostas de patches.
- **Camada Central (Diamante)**: Especialistas humanos atuam como supervisores e avaliadores de julgamento ético e técnico.
- **Camada Superior**: CISOs e arquitetos seniores calibrando políticas de risco e limites de autonomia.

---

## 4. Arquitetura de Defesa em Profundidade com NeMo Guardrails

```
[Entrada do Usuário / Documentos Externos]
                    │
                    ▼
┌────────────────────────────────────────────────────────┐
│ CAMADA 1: Input Rails (NeMo Guardrails Colang 2.0)     │
│ • Bloqueio de Role Spoofing, Piggybacking e Insultos   │
└───────────────────┬────────────────────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────────────┐
│ CAMADA 2: Retrieval Rails (RAG Seguro & Proveniência)  │
│ • Validação HMAC-SHA256 & Filtro Anti-Poisoning       │
└───────────────────┬────────────────────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────────────┐
│ CAMADA 3: Núcleo do Modelo & Circuit Breakers (SAEs)   │
│ • Sparse Autoencoders monitorando o Residual Stream    │
└───────────────────┬────────────────────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────────────┐
│ CAMADA 4: Output Rails & Sanitização Estrita           │
│ • Bloqueio de links maliciosos em Markdown (LLM05)     │
│ • Prevenção contra vazamento de System Prompt (LLM07)  │
└────────────────────────────────────────────────────────┘
```

