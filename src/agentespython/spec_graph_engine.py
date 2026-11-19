"""
agentespython.spec_graph_engine
================================
Motor de Engenharia de Loop, Grafos e Orquestração Spec-Driven para Multiagentes.
Combina Grafos Acíclicos Dirigidos (DAGs) baseados em NetworkX, concorrência assíncrona
com TaskGroup, compilação Spec-Driven, circuit breakers anti-looping e gates determinísticos
do Coronel Revisor.
"""

from __future__ import annotations

import asyncio
import hashlib
import inspect
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

import networkx as nx

from agentespython.coronel_orchestrator import CoronelAuditor, HomologationVerdict


class NodeStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class GraphState:
    """Estado compartilhado imutável ou versionado entre nós do grafo."""

    inputs: dict[str, Any] = field(default_factory=dict)
    outputs: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    execution_trace: list[str] = field(default_factory=list)

    def set_output(self, key: str, val: Any) -> None:
        self.outputs[key] = val
        self.execution_trace.append(f"SET_OUTPUT:{key}")

    def get_output(self, key: str, default: Any = None) -> Any:
        return self.outputs.get(key, default)


@dataclass
class AgentNode:
    """Definição de um nó de execução em um grafo multiagente."""

    name: str
    handler: Callable[[GraphState], Any]
    role: str = "Worker"
    max_retries: int = 3
    timeout_sec: float = 30.0
    requires_ast_audit: bool = False
    status: NodeStatus = NodeStatus.PENDING

    async def execute(self, state: GraphState) -> Any:
        """Executa a lógica do nó com timeout e tratamento de retries."""
        self.status = NodeStatus.RUNNING
        for attempt in range(1, self.max_retries + 1):
            try:
                res = await asyncio.wait_for(
                    self._call_handler(state), timeout=self.timeout_sec
                )
                if self.requires_ast_audit and isinstance(res, str):
                    auditor = CoronelAuditor()
                    verdict: HomologationVerdict = auditor.review_and_homologate(res, audit_report={})
                    if not verdict.homologated:
                        err_msg = f"Nó '{self.name}' reprovado pelo Coronel: {verdict.errors}"
                        state.errors.append(err_msg)
                        raise ValueError(err_msg)
                self.status = NodeStatus.COMPLETED
                return res
            except Exception as e:
                if attempt == self.max_retries:
                    self.status = NodeStatus.FAILED
                    raise RuntimeError(
                        f"Nó '{self.name}' falhou após {self.max_retries} tentativas: {e}"
                    ) from e
                await asyncio.sleep(0.2 * (2**attempt))

    async def _call_handler(self, state: GraphState) -> Any:
        if inspect.iscoroutinefunction(self.handler):
            return await self.handler(state)
        return await asyncio.to_thread(self.handler, state)


class LoopBreakerEngine:
    """Mecanismo de engenharia de loop para prevenção de loops infinitos e repetição estocástica."""

    def __init__(self, max_iterations: int = 10, window_size: int = 10):
        self.max_iterations = max_iterations
        self.window_size = window_size
        self._history: deque[str] = deque(maxlen=window_size)
        self.iterations = 0

    def step_and_check(self, state_snapshot: str) -> bool:
        """Registra o snapshot atual e retorna True se o loop for interrompido por repetição ou estouro."""
        self.iterations += 1
        if self.iterations > self.max_iterations:
            return True

        h = hashlib.sha256(state_snapshot.strip().encode("utf-8")).hexdigest()
        if self._history.count(h) >= 2:
            return True

        self._history.append(h)
        return False


class MultiAgentDAG:
    """Motor de orquestração de grafos multiagente baseado em NetworkX."""

    def __init__(self, name: str = "MultiAgentWorkflow"):
        self.name = name
        self.graph: nx.DiGraph = nx.DiGraph()
        self.nodes: dict[str, AgentNode] = {}

    def add_node(self, node: AgentNode) -> None:
        """Adiciona um nó ao grafo."""
        self.nodes[node.name] = node
        self.graph.add_node(node.name, role=node.role)

    def add_dependency(self, upstream: str, downstream: str) -> None:
        """Adiciona dependência direcionada: upstream deve concluir antes de downstream."""
        if upstream not in self.nodes or downstream not in self.nodes:
            raise KeyError(f"Nós desconhecidos: {upstream} -> {downstream}")
        self.graph.add_edge(upstream, downstream)
        if not nx.is_directed_acyclic_graph(self.graph):
            self.graph.remove_edge(upstream, downstream)
            raise ValueError(f"Ciclo detectado ao conectar {upstream} -> {downstream}!")

    def get_execution_plan(self) -> list[list[str]]:
        """Calcula camadas de nós paralelos viáveis respeitando ordenação topológica."""
        if not nx.is_directed_acyclic_graph(self.graph):
            raise ValueError("O grafo possui ciclos e não é um DAG válido!")

        # Agrupamento por camadas de dependência (Kahn / Topological generations)
        return [list(gen) for gen in nx.topological_generations(self.graph)]

    async def run(self, initial_state: GraphState | None = None) -> GraphState:
        """Executa o grafo em camadas paralelas com TaskGroup."""
        state = initial_state or GraphState()
        plan = self.get_execution_plan()

        for layer in plan:
            # Executa todos os nós da camada concorrentemente
            async with asyncio.TaskGroup() as tg:
                tasks: list[asyncio.Task[Any]] = []
                for node_name in layer:
                    node = self.nodes[node_name]
                    tasks.append(tg.create_task(node.execute(state)))

            # Coleta resultados
            for node_name, task in zip(layer, tasks, strict=True):
                res = task.result()
                state.set_output(node_name, res)

        return state


@dataclass
class FormalSpec:
    """Especificação formal exigida para compilação Spec-Driven."""

    mission: str
    target_artifacts: list[str]
    invariants: list[str]
    quality_gates: list[str] = field(default_factory=lambda: ["ast_parse", "ruff_lint", "zero_leak"])


class SpecDrivenCompiler:
    """Compilador de especificações formais em grafos multiagente executáveis."""

    @staticmethod
    def compile_spec_to_dag(spec: FormalSpec) -> MultiAgentDAG:
        """Transforma a especificação em um DAG padronizado com 4 estágios formais."""
        dag = MultiAgentDAG(name=f"DAG_{hashlib.md5(spec.mission.encode()).hexdigest()[:8]}")

        # Estágio 1: Arquiteto de Requisitos
        def architect_handler(state: GraphState) -> dict[str, Any]:
            state.metadata["mission"] = spec.mission
            state.metadata["invariants"] = spec.invariants
            return {
                "architecture_spec": f"Planejamento formal para {spec.mission}",
                "target_artifacts": spec.target_artifacts,
            }

        dag.add_node(
            AgentNode(
                name="stage1_architect",
                handler=architect_handler,
                role="Architect",
            )
        )

        # Estágio 2: Engenheiro de Implementação
        def coder_handler(state: GraphState) -> str:
            arch = state.get_output("stage1_architect")
            # Gera código esqueleto auditável
            code = (
                f"# Gerado via Spec-Driven: {spec.mission}\n"
                f"# Artefatos: {arch.get('target_artifacts')}\n\n"
                "def execute_spec_mission() -> dict[str, str]:\n"
                '    """Função gerada em conformidade com as invariantes."""\n'
                f'    return {{"status": "ok", "mission": "{spec.mission}"}}\n'
            )
            return code

        dag.add_node(
            AgentNode(
                name="stage2_coder",
                handler=coder_handler,
                role="SoftwareEngineer",
                requires_ast_audit=True,
            )
        )

        # Estágio 3: Coronel Auditor Revisor (Gate Determinístico)
        def reviewer_handler(state: GraphState) -> dict[str, Any]:
            code = state.get_output("stage2_coder")
            auditor = CoronelAuditor()
            verdict = auditor.review_and_homologate(code, audit_report={})
            return {
                "homologated": verdict.homologated,
                "ast_valid": verdict.ast_valid,
                "secret_leak_detected": verdict.secret_leak_detected,
                "errors": verdict.errors,
                "notes": verdict.auditor_notes,
            }

        dag.add_node(
            AgentNode(
                name="stage3_reviewer",
                handler=reviewer_handler,
                role="CoronelAuditor",
            )
        )

        # Estágio 4: Finalizador & Telemetria
        def publisher_handler(state: GraphState) -> dict[str, Any]:
            rev = state.get_output("stage3_reviewer")
            return {
                "status": "APPROVED" if rev["homologated"] else "REJECTED",
                "timestamp": time.time(),
                "completed_artifacts": spec.target_artifacts,
            }

        dag.add_node(
            AgentNode(
                name="stage4_publisher",
                handler=publisher_handler,
                role="Publisher",
            )
        )

        # Configura o fluxo de dependências DAG
        dag.add_dependency("stage1_architect", "stage2_coder")
        dag.add_dependency("stage2_coder", "stage3_reviewer")
        dag.add_dependency("stage3_reviewer", "stage4_publisher")

        return dag
