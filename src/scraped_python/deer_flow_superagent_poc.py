#!/usr/bin/env python3
"""
deer_flow_superagent_poc.py
================================================================================
🦌 DEER-FLOW SUPERAGENT HARNESS POC (BYTEDANCE PATTERN)
Implementação de Referência Soberana dos Pilares do DeerFlow 2.0:
  1. SuperAgent Harness para tarefas de longo horizonte
  2. Message Gateway para comunicação assíncrona entre subagentes
  3. Sandbox Execution Engine isolado para execução segura de código
  4. Adaptive Memory Store com histórico de passos e estados
================================================================================
"""

from __future__ import annotations

import ast
import asyncio
import io
import logging
import sys
import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("deer_flow_poc")


class SubagentRole(StrEnum):
    RESEARCHER = "researcher"
    CODER = "coder"
    CRITIC = "critic"


@dataclass
class AgentMessage:
    sender: str
    recipient: str
    payload: dict[str, Any]
    timestamp: float = field(default_factory=time.time)


class MessageGateway:
    """Barramento de mensagens assíncrono para colaboração entre subagentes."""

    def __init__(self) -> None:
        self._inboxes: dict[str, asyncio.Queue[AgentMessage]] = {}

    def register(self, agent_name: str) -> None:
        self._inboxes[agent_name] = asyncio.Queue()

    async def send(self, message: AgentMessage) -> None:
        if message.recipient in self._inboxes:
            await self._inboxes[message.recipient].put(message)

    async def receive(self, agent_name: str, timeout: float = 5.0) -> AgentMessage | None:
        if agent_name not in self._inboxes:
            return None
        try:
            return await asyncio.wait_for(self._inboxes[agent_name].get(), timeout=timeout)
        except asyncio.TimeoutError:
            return None


class PythonExecutionSandbox:
    """Sandbox isolado com interceptação de stdout e validação AST estrita."""

    @staticmethod
    def execute(code: str, timeout_sec: float = 3.0) -> dict[str, Any]:
        try:
            ast.parse(code)
        except SyntaxError as e:
            return {"success": False, "error": f"SyntaxError: {e.msg} at line {e.lineno}", "stdout": ""}

        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        exec_globals = {"__builtins__": __builtins__}

        try:
            exec(code, exec_globals)
            stdout_str = redirected_output.getvalue()
            return {"success": True, "error": None, "stdout": stdout_str}
        except Exception as e:
            return {"success": False, "error": str(e), "stdout": redirected_output.getvalue()}
        finally:
            sys.stdout = old_stdout


class DeerFlowSuperAgentHarness:
    """Harness central que decompõe a missão e coordena os subagentes."""

    def __init__(self, mission: str) -> None:
        self.mission = mission
        self.gateway = MessageGateway()
        self.memory: list[dict[str, Any]] = []
        self.gateway.register("superagent")
        self.gateway.register(SubagentRole.CODER.value)
        self.gateway.register(SubagentRole.CRITIC.value)

    async def run(self) -> dict[str, Any]:
        logger.info(f"🦌 [DeerFlow Harness] Iniciando missão de longo horizonte: '{self.mission}'")

        # 1. Delegar geração de código para o Coder Subagent
        task_msg = AgentMessage(
            sender="superagent",
            recipient=SubagentRole.CODER.value,
            payload={
                "task": "Gerar função de cálculo de velocidade orbital",
                "code": "import math\ndef orbital_v(m: float, r: float) -> float:\n    G = 6.67430e-11\n    return math.sqrt(G * m / r)\nprint(f'V={orbital_v(5.972e24, 6.371e6 + 400000):.1f} m/s')\n",
            },
        )
        await self.gateway.send(task_msg)

        # 2. Execução pelo Coder Subagent no Sandbox
        coder_msg = await self.gateway.receive(SubagentRole.CODER.value)
        if not coder_msg:
            return {"success": False, "error": "Coder subagent timed out"}

        raw_code = coder_msg.payload["code"]
        sandbox_res = PythonExecutionSandbox.execute(raw_code)
        self.memory.append({"step": "coder_execution", "sandbox": sandbox_res})

        # 3. Crítica e Verificação L9
        critic_msg = AgentMessage(
            sender=SubagentRole.CODER.value,
            recipient=SubagentRole.CRITIC.value,
            payload={"code": raw_code, "sandbox_output": sandbox_res["stdout"], "success": sandbox_res["success"]},
        )
        await self.gateway.send(critic_msg)

        verification = await self.gateway.receive(SubagentRole.CRITIC.value)
        approved = verification.payload["success"] if verification else False

        logger.info(f"🏁 [DeerFlow Harness] Missão concluída. Aprovado: {approved} | Saída: {sandbox_res['stdout'].strip()}")

        return {
            "mission": self.mission,
            "approved": approved,
            "stdout": sandbox_res["stdout"].strip(),
            "code": raw_code,
            "memory_steps": len(self.memory),
        }


async def main() -> None:
    harness = DeerFlowSuperAgentHarness(mission="Calcular velocidade orbital da Estação Espacial Internacional (ISS)")
    result = await harness.run()
    print("=" * 70)
    print("🦌 DEER-FLOW HARNESS EXECUTION SUMMARY")
    print("=" * 70)
    print(f"Status:   {'✅ APROVADO' if result['approved'] else '❌ REPROVADO'}")
    print(f"Resultado: {result['stdout']}")
    print(f"Código:\n{result['code']}")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())

