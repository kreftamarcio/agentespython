# 🌐 SOTA Multi-Agent Supervisor Patterns (World-Tier Intelligence)

Extrato condensado dos 5 melhores repositórios do mundo raspados pelo `ai-repo-scraper`:
- **LangGraph** (`langchain-ai/langgraph`)
- **CrewAI** (`crewAIInc/crewAI`)
- **AutoGen** (`microsoft/autogen`)
- **MetaGPT** (`geekan/MetaGPT`)
- **OpenAI Swarm** (`openai/swarm`)

---

## 1. Topologia de Supervisão Hierárquica (LangGraph & CrewAI)
- **LangGraph Router Node:** O Supervisor atua como nó de decisão em grafo acíclico dirigido (DAG). A transição para o próximo agente é determinada condicionalmente:
  ```python
  def supervisor_node(state: State) -> Command[Literal["coder", "researcher", "__end__"]]:
      ...
  ```
- **CrewAI Manager LLM:** Processo hierárquico com autoridade de planejamento, delegação e veto:
  - O `manager_agent` define a ordem de execução.
  - Rejeita tarefas incompletas enviando feedback direcionado para retrabalho.
  - Interrompe a execução caso atinja `max_iter` ou o orçamento de tokens.

## 2. Prevenção de Loops e Deadlocks (AutoGen & Swarm)
- **Triage & Dynamic Handoff (Swarm):** Funções explícitas de transferência (`transfer_to_*`) evitam broadcast caótico.
- **Matriz de Transição Permitida (AutoGen):**
  - O `GroupChatManager` proíbe que dois agentes de raciocínio entrem em ciclo vicioso se não houver produção de código ou mutação de estado.
  - Circuit Breakers baseados em janela deslizante de hashes de resposta.

## 3. Procedimentos Operacionais Padrão (SOPs) & Evidence Gate (MetaGPT)
- **Contratos de Ação (MetaGPT):** Todo agente publica artefatos estruturados (código, teste, schema), nunca respostas puramente discursivas.
- **Evidence-First Gatekeeper:** O Diretor Geral só considera um marco concluído se houver evidência de verificação (ex: teste passando, arquivo gerado no disco ou retorno JSON válido).

## 4. Telemetria e Monitoramento de Concorrência
- **Watchdog de Heartbeat:** Medição de latência por agente, com timeout adaptativo e fallback automático para modelos de menor latência se o primário degradar.
- **Garbage Collection de Processos:** Auditoria periódica de processos filhos e daemons MCP órfãos para evitar exaustão de descritores de arquivo ou portas de rede.
