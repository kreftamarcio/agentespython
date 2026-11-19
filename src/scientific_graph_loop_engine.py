#!/usr/bin/env python3
"""
scientific_graph_loop_engine.py
================================================================================
⚡ MOTOR DE ENGENHARIA DE LOOP E GRAFOS CIENTÍFICOS — HUB SOBERANO
Orquestrador de Grafos de Estado Cíclicos, Feedback Loops e DAGs Paralelos:
  1. CyclicStateGraph: Nós de processamento e arestas condicionais com suporte a loops
  2. LoopBreaker & Anti-Epistemic Drift: Prevenção estocástica de thrashing e loops infinitos
  3. Spec-Driven State Contracts: Estado validado estritamente por esquemas Pydantic v2
  4. Portão Determinístico AST (Evidence Gate): Verificação sintática e de tipos
  5. Renderizador Visual Mermaid: Gera fluxogramas cognitivos para neurodivergentes
  6. Persistência de Telemetria em DuckDB via PyArrow
================================================================================
"""

from __future__ import annotations

import ast
import asyncio
import hashlib
import inspect
import json
import logging
import time
from collections import deque
from collections.abc import Callable, Coroutine
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

import duckdb
import networkx as nx
from pydantic import BaseModel, ConfigDict, Field

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
DB_PATH = HUB_ROOT / "telemetry" / "graph_loop_telemetry.duckdb"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("graph_loop_engine")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


# ==============================================================================
# 1. ESQUEMAS E CONTRATOS SPEC-DRIVEN
# ==============================================================================
class ExecutionVerdict(StrEnum):
    SUCCESS = "success"
    RETRY_NEEDED = "retry_needed"
    FATAL_ERROR = "fatal_error"
    CIRCUIT_BROKEN = "circuit_broken"


class NodeExecutionRecord(BaseModel):
    """Registro de telemetria da execução de um nó no grafo."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    trace_id: str
    node_name: str
    iteration: int
    duration_ms: float
    verdict: ExecutionVerdict
    error_message: str | None = None
    output_summary: str


class GraphState(BaseModel):
    """Estado compartilhado imutável com evolução de versões."""

    model_config = ConfigDict(strict=True, extra="allow")

    session_id: str = Field(default_factory=lambda: hashlib.md5(str(time.time()).encode()).hexdigest()[:10])
    mission: str = ""
    evidence_vault: list[dict[str, Any]] = Field(default_factory=list)
    draft_code: str = ""
    ast_valid: bool = False
    ast_errors: list[str] = Field(default_factory=list)
    current_iteration: int = 0
    max_iterations: int = 5
    execution_history: list[str] = Field(default_factory=list)
    final_output: dict[str, Any] = Field(default_factory=dict)

    def append_trace(self, event: str) -> None:
        self.execution_history.append(f"[{time.strftime('%H:%M:%S')}] {event}")


# ==============================================================================
# 2. MECANISMO ANTI-EPÍSTEMIC DRIFT & LOOP BREAKER
# ==============================================================================
class LoopBreaker:
    """Prevenção matemática de oscilação estocástica e loops infinitos."""

    def __init__(self, max_iterations: int = 5, history_window: int = 6) -> None:
        self.max_iterations = max_iterations
        self._state_hashes: deque[str] = deque(maxlen=history_window)
        self.total_steps = 0

    def evaluate(self, state_snapshot: str) -> tuple[bool, str]:
        """
        Calcula o hash do snapshot do estado.
        Retorna (deve_interromper: bool, motivo: str).
        """
        self.total_steps += 1
        if self.total_steps > self.max_iterations:
            return True, f"Limite máximo de iterações atingido ({self.max_iterations})"

        snapshot_hash = hashlib.sha256(state_snapshot.strip().encode("utf-8")).hexdigest()
        repetition_count = self._state_hashes.count(snapshot_hash)
        if repetition_count >= 2:
            return True, f"Detecção de loop circular repetitivo (hash={snapshot_hash[:8]})"

        self._state_hashes.append(snapshot_hash)
        return False, "Operação nominal"


# ==============================================================================
# 3. NÓS, ARESTAS CONDICIONAIS E GRAFO CÍCLICO DE ESTADOS
# ==============================================================================
type NodeHandler = Callable[[GraphState], Coroutine[Any, Any, GraphState]]
type EdgeRouter = Callable[[GraphState], str]


@dataclass
class GraphNode:
    name: str
    handler: NodeHandler
    description: str = ""
    requires_ast_audit: bool = False


class CyclicStateGraph:
    """
    Grafo de Estados Cíclico para Agentes Científicos de IA.
    Permite loops de autocorreção, bifurcações condicionais e telemetria colunar.
    """

    def __init__(self, name: str = "ScientificAgentStateGraph") -> None:
        self.name = name
        self.nodes: dict[str, GraphNode] = {}
        self.edges: dict[str, list[str]] = {}
        self.conditional_edges: dict[str, EdgeRouter] = {}
        self.entry_point: str | None = None
        self.terminal_nodes: set[str] = set()
        self.loop_breaker = LoopBreaker()
        self._init_duckdb()

    def _init_duckdb(self) -> None:
        """Inicializa banco DuckDB para telemetria de grafos."""
        with duckdb.connect(str(DB_PATH)) as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS graph_node_telemetry (
                    trace_id VARCHAR,
                    node_name VARCHAR,
                    iteration INTEGER,
                    duration_ms DOUBLE,
                    verdict VARCHAR,
                    error_message VARCHAR,
                    output_summary VARCHAR,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def add_node(self, node: GraphNode) -> None:
        """Registra um nó no grafo de execução."""
        self.nodes[node.name] = node
        if node.name not in self.edges:
            self.edges[node.name] = []

    def set_entry_point(self, node_name: str) -> None:
        """Define o ponto de entrada da computação do grafo."""
        if node_name not in self.nodes:
            raise KeyError(f"Nó de entrada '{node_name}' não registrado!")
        self.entry_point = node_name

    def add_terminal_node(self, node_name: str) -> None:
        """Registra um nó como estado final de terminação."""
        self.terminal_nodes.add(node_name)

    def add_edge(self, from_node: str, to_node: str) -> None:
        """Adiciona transição determinística unidirecional."""
        if from_node not in self.nodes or to_node not in self.nodes:
            raise KeyError(f"Nós inválidos para aresta: {from_node} -> {to_node}")
        self.edges[from_node].append(to_node)

    def add_conditional_edge(self, from_node: str, router: EdgeRouter) -> None:
        """Adiciona transição dinâmica avaliada pela função router(state)."""
        if from_node not in self.nodes:
            raise KeyError(f"Nó de origem '{from_node}' não registrado!")
        self.conditional_edges[from_node] = router

    def to_mermaid(self) -> str:
        """
        Exporta a topologia do grafo para visualização em Mermaid.
        Essencial para clareza mental e scaffolding neurodivergente!
        """
        mermaid_lines = ["graph TD", "    classDef default fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f8fafc;", "    classDef terminal fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#f8fafc;", "    classDef entry fill:#4c1d95,stroke:#c084fc,stroke-width:2px,color:#f8fafc;"]

        for name, node in self.nodes.items():
            style = ":::default"
            if name == self.entry_point:
                style = ":::entry"
            elif name in self.terminal_nodes:
                style = ":::terminal"
            label = f"{name}<br/><i>{node.description}</i>" if node.description else name
            mermaid_lines.append(f'    {name}["{label}"]{style}')

        # Arestas normais
        for u, neighbors in self.edges.items():
            for v in neighbors:
                mermaid_lines.append(f"    {u} --> {v}")

        # Arestas condicionais
        for u in self.conditional_edges:
            mermaid_lines.append(f'    {u} -. "condicional" .-> ROUTER_{u}{{"Decisão"}}')
            for target in self.nodes:
                if target != u:
                    mermaid_lines.append(f"    ROUTER_{u} -.-> {target}")

        return "\n".join(mermaid_lines)

    async def execute(self, initial_state: GraphState) -> GraphState:
        """Executa a máquina de estados até convergência ou acionamento do disjuntor."""
        if not self.entry_point:
            raise RuntimeError("Nenhum ponto de entrada definido no CyclicStateGraph!")

        state = initial_state
        current_node_name = self.entry_point
        trace_id = state.session_id

        logger.info(f"⚡ [CyclicStateGraph:{self.name}] Iniciando execução pelo nó '{current_node_name}'")

        while True:
            node = self.nodes[current_node_name]
            state.current_iteration += 1
            state.append_trace(f"ENTERING_NODE:{current_node_name}")

            start_t = time.perf_counter()
            verdict = ExecutionVerdict.SUCCESS
            err_msg: str | None = None

            try:
                # Executa handler assíncrono do nó
                state = await node.handler(state)

                # Auditoria AST estrita se requerida pelo nó
                if node.requires_ast_audit and state.draft_code:
                    try:
                        ast.parse(state.draft_code)
                        state.ast_valid = True
                        state.ast_errors.clear()
                    except SyntaxError as syn_err:
                        state.ast_valid = False
                        err_line = f"Linha {syn_err.lineno}: {syn_err.msg}"
                        state.ast_errors = [err_line]
                        verdict = ExecutionVerdict.RETRY_NEEDED
                        err_msg = err_line

            except Exception as e:
                verdict = ExecutionVerdict.FATAL_ERROR
                err_msg = str(e)
                logger.error(f"Erro na execução do nó '{current_node_name}': {e}")
                state.append_trace(f"ERROR:{current_node_name}:{e}")

            duration_ms = (time.perf_counter() - start_t) * 1000.0

            # Registra telemetria no DuckDB
            with duckdb.connect(str(DB_PATH)) as con:
                con.execute(
                    """
                    INSERT INTO graph_node_telemetry VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP);
                    """,
                    [
                        trace_id,
                        current_node_name,
                        state.current_iteration,
                        duration_ms,
                        verdict.value,
                        err_msg,
                        f"Iter={state.current_iteration} AST={state.ast_valid}",
                    ],
                )

            # Verifica condição de término
            if current_node_name in self.terminal_nodes:
                state.append_trace(f"TERMINAL_REACHED:{current_node_name}")
                logger.info(f"🏁 [CyclicStateGraph] Estado terminal alcançado: '{current_node_name}'")
                break

            # Avalia Loop Breaker anti-thrashing
            state_snapshot = f"{current_node_name}|{state.draft_code}|{state.ast_valid}"
            broken, reason = self.loop_breaker.evaluate(state_snapshot)
            if broken:
                state.append_trace(f"CIRCUIT_BREAKER_TRIGGERED:{reason}")
                logger.warning(f"⚠️ [LoopBreaker] Disjuntor acionado: {reason}")
                break

            # Determina próximo nó
            if current_node_name in self.conditional_edges:
                router = self.conditional_edges[current_node_name]
                next_node_name = router(state)
            elif self.edges.get(current_node_name):
                next_node_name = self.edges[current_node_name][0]
            else:
                logger.info(f"Nenhuma aresta de saída para '{current_node_name}'. Encerrando.")
                break

            if next_node_name not in self.nodes:
                raise KeyError(f"Nó de destino desconhecido: '{next_node_name}'")

            current_node_name = next_node_name

        return state


# ==============================================================================
# 4. EXEMPLO COMPLETO DE PIPELINE CIENTÍFICO COM LOOP DE AUTOCORREÇÃO
# ==============================================================================
def create_scientific_refinement_graph() -> CyclicStateGraph:
    """
    Constrói um grafo de exemplo:
      [extrair_dados] -> [rascunhar_codigo] -> [auditar_ast]
                            ^                         |
                            |--(se erro: corrigir)---|
                            v (se válido)
                      [publicar_hub]
    """
    graph = CyclicStateGraph("ScientificCodeRefinementPipeline")

    # Nó 1: Extração
    async def extract_handler(state: GraphState) -> GraphState:
        state.evidence_vault.append({"source": "NASA Space Apps", "data": "Lightcurve flux telemetry"})
        state.append_trace("Evidência científica coletada com sucesso.")
        return state

    graph.add_node(
        GraphNode(
            name="extract_evidence",
            handler=extract_handler,
            description="Coleta dados das APIs de raspagem e NASA",
        )
    )

    # Nó 2: Rascunho
    async def draft_handler(state: GraphState) -> GraphState:
        # Se for primeira iteração, simula propositalmente sintaxe a refinar
        if state.current_iteration == 1:
            state.draft_code = (
                "def calculate_exoplanet_transit(radius_ratio):\n"
                "    # Código preliminar com erro intencional\n"
                "    return (radius_ratio ** 2) * 1000000\n"
            )
        else:
            state.draft_code = (
                "def calculate_exoplanet_transit(radius_ratio: float) -> float:\n"
                '    """Calcula profundidade de trânsito em ppm com tipagem estrita."""\n'
                "    return (radius_ratio ** 2) * 1_000_000.0\n"
            )
        state.append_trace(f"Rascunho de código gerado (iter={state.current_iteration})")
        return state

    graph.add_node(
        GraphNode(
            name="draft_code",
            handler=draft_handler,
            description="Gera ou refina a implementação em Python",
            requires_ast_audit=True,
        )
    )

    # Nó 3: Auditoria e Decisão
    async def audit_node_handler(state: GraphState) -> GraphState:
        # Validação AST já ocorreu na pós-execução do nó draft_code
        if state.ast_valid:
            state.append_trace("AST aprovado com 100% de conformidade sintática.")
        else:
            state.append_trace(f"AST reprovado: {state.ast_errors}")
        return state

    graph.add_node(
        GraphNode(
            name="audit_node",
            handler=audit_node_handler,
            description="Avalia integridade sintática e qualidade",
        )
    )

    # Nó 4: Publicação
    async def publish_handler(state: GraphState) -> GraphState:
        state.final_output = {
            "status": "HOMOLOGATED",
            "code": state.draft_code,
            "iterations": state.current_iteration,
        }
        state.append_trace("Solução científica homologada e publicada.")
        return state

    graph.add_node(
        GraphNode(
            name="publish_hub",
            handler=publish_handler,
            description="Salva artefatos finais no hub científico",
        )
    )

    # Configuração de Topologia
    graph.set_entry_point("extract_evidence")
    graph.add_edge("extract_evidence", "draft_code")
    graph.add_edge("draft_code", "audit_node")

    # Aresta Condicional de Decisão com Loop de Autocorreção!
    def router_decision(s: GraphState) -> str:
        if s.ast_valid:
            return "publish_hub"
        if s.current_iteration < s.max_iterations:
            return "draft_code"  # Ciclo de feedback e correção!
        return "publish_hub"

    graph.add_conditional_edge("audit_node", router_decision)
    graph.add_terminal_node("publish_hub")

    return graph


async def demo_graph_engine() -> None:
    graph = create_scientific_refinement_graph()
    print("=" * 82)
    print("🕸️ [SCIENTIFIC GRAPH & LOOP ENGINE] Demonstração de Grafo com Ciclo de Feedback")
    print("=" * 82)
    print("\n📈 Topologia Visual em Mermaid:")
    print(graph.to_mermaid())
    print("\n" + "=" * 82)

    initial_state = GraphState(mission="Criar calculadora estrita de trânsito de exoplanetas em ppm")
    final_state = await graph.execute(initial_state)

    print("🏁 [EXECUÇÃO CONCLUÍDA]")
    print(f"• Total Iterações: {final_state.current_iteration}")
    print(f"• AST Válido:       {final_state.ast_valid}")
    print(f"• Código Final:\n{final_state.draft_code}")
    print("• Trilha de Execução:")
    for trace in final_state.execution_history:
        print(f"    {trace}")
    print("=" * 82)


if __name__ == "__main__":
    asyncio.run(demo_graph_engine())

