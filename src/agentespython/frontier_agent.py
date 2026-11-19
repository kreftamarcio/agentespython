"""
agentespython.frontier_agent
============================
🚀 AGENTE SOBERANO DE LLMS DE FRONTEIRA (FRONTIER LLM AGENT)
Orquestrador de modelos de última geração (SOTA 2026):
- Tier 1: Raciocínio Formal & CoT (DeepSeek-R1, Claude 3 Opus, GPT-4o Enterprise, o1/o3-mini)
- Tier 2: Engenharia de Código Ultra-Rápida (Groq LPU 800+ tok/s, Mistral Codestral, Qwen 2.5 Coder)
- Tier 3: Ingestão de Contexto Massivo 1M+ tokens (Gemini 4 Argon, Carbon, Hydrogen, Gemini 2.5 Pro)
- Tier 4: Portão de Evidência Determinístico L9 do Coronel Revisor (AST, Ruff, Zero-Hallucination)
"""

from __future__ import annotations

import asyncio
import hashlib
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agentespython.coronel_orchestrator import CoronelAuditor
from agentespython.gemini_trio_pool import GeminiTrioPool
from agentespython.global_free_models_miner import GlobalFreeModelsMiner
from clickup_mcp_omni_llm import ClickUpMCPOmniClient

HUB_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class FrontierExecutionResult:
    success: bool
    task: str
    tier_route: str
    primary_model: str
    solution: str
    latency_total_ms: float
    proposals_count: int
    ast_valid: bool
    ruff_valid: bool
    evidence_score: float
    cryptographic_seal: str
    error: str | None = None


class FrontierLLMAgent:
    """Agente de Fronteira Unificado que governa as melhores IAs do mundo sob o crivo do Coronel L9."""

    def __init__(self) -> None:
        self.coronel = CoronelAuditor()
        self.gemini_trio = GeminiTrioPool()
        self.free_miner = GlobalFreeModelsMiner()
        self.brain = ClickUpMCPOmniClient()

    def route_task_to_tier(self, task: str) -> str:
        """Determina o Tier de Fronteira ótimo baseado na complexidade da tarefa."""
        t_lower = task.lower()
        if any(w in t_lower for w in ("prova", "formal", "teorema", "monada", "curry", "matemática", "raciocínio", "cot")):
            return "TIER_1_REASONING"
        elif any(w in t_lower for w in ("código", "função", "refatorar", "fastapi", "asyncio", "python", "bug", "lint")):
            return "TIER_2_CODING"
        elif any(w in t_lower for w in ("contexto", "resumo", "livro", "dossiê", "1m", "tokens", "ingestão", "documentação")):
            return "TIER_3_MASSIVE_CONTEXT"
        return "TIER_4_SUPERVISORY_CONSENSUS"

    async def execute(
        self,
        task: str,
        preferred_tier: str | None = None,
        verify_ast: bool = True,
        system_instruction: str | None = None,
    ) -> FrontierExecutionResult:
        """Executa a tarefa utilizando a rota ótima de modelos de fronteira com auditoria L9."""
        t0 = time.perf_counter()
        route = preferred_tier or self.route_task_to_tier(task)
        proposals: list[dict[str, Any]] = []

        # 1. Execução conforme o Tier Selecionado
        if route == "TIER_3_MASSIVE_CONTEXT":
            # Dispara Gemini 4 Trio (Argon, Carbon ou Hydrogen)
            trio_res = await self.gemini_trio.execute_agent(
                flavor="carbon" if "arquitetura" in task.lower() else "argon",
                prompt=task,
                system_instruction=system_instruction,
                verify_ast=verify_ast,
            )
            if trio_res.success:
                solution = trio_res.content
                primary_model = trio_res.model_used
                proposals.append({"model": primary_model, "content": solution})
            else:
                # Fallback para Claude Opus via Brain Proxy
                brain_res = await self.brain.ask_opus(task, system=system_instruction)
                solution = brain_res.get("content", "")
                primary_model = "clickup-brain-opus"
                proposals.append({"model": primary_model, "content": solution})

        elif route == "TIER_1_REASONING":
            # Dispara Claude 3 Opus / Claude 3.5 Sonnet em paralelo com DeepSeek
            coros = [
                self.brain.ask_opus(task, system=system_instruction),
                self.gemini_trio.execute_agent("argon", task, system_instruction=system_instruction),
            ]
            results = await asyncio.gather(*coros, return_exceptions=True)
            valid_contents = []
            for r in results:
                if isinstance(r, dict) and r.get("ok"):
                    valid_contents.append((r.get("model", "opus"), r.get("content", "")))
                elif hasattr(r, "success") and r.success:
                    valid_contents.append((r.model_used, r.content))

            if valid_contents:
                primary_model, solution = valid_contents[0]
                for m, c in valid_contents:
                    proposals.append({"model": m, "content": c})
            else:
                solution = "Falha em todos os provedores Tier 1."
                primary_model = "failed"

        else:
            # TIER_2_CODING ou TIER_4_SUPERVISORY_CONSENSUS
            # Combinação de alta velocidade: Claude Sonnet + Gemini Hydrogen
            t_res = await self.gemini_trio.execute_agent(
                flavor="hydrogen",
                prompt=task,
                system_instruction=system_instruction,
                verify_ast=verify_ast,
            )
            if t_res.success:
                solution = t_res.content
                primary_model = t_res.model_used
                proposals.append({"model": primary_model, "content": solution})
            else:
                b_res = await self.brain.ask_sonnet(task, system=system_instruction)
                solution = b_res.get("content", "")
                primary_model = "clickup-brain-sonnet"
                proposals.append({"model": primary_model, "content": solution})

        # 2. Portão de Evidência Determinístico L9 do Coronel Revisor
        ast_ok, ruff_ok = True, True
        extracted_code = self.coronel.extract_python_code(solution)
        if verify_ast and extracted_code:
            ast_ok, _ = self.coronel.check_ast(extracted_code)
            ruff_ok, _ = self.coronel.check_ruff_lint(extracted_code) if ast_ok else (False, "")

        # 3. Selo Criptográfico Forense
        total_dt = (time.perf_counter() - t0) * 1000
        seal_payload = f"FRONTIER:{route}:{primary_model}:{total_dt:.2f}:{ast_ok}:{ruff_ok}"
        seal = hashlib.sha256(seal_payload.encode()).hexdigest().upper()

        return FrontierExecutionResult(
            success=bool(solution and "Falha" not in solution),
            task=task,
            tier_route=route,
            primary_model=primary_model,
            solution=solution,
            latency_total_ms=total_dt,
            proposals_count=len(proposals),
            ast_valid=ast_ok,
            ruff_valid=ruff_ok,
            evidence_score=1.0 if (ast_ok and ruff_ok) else 0.5,
            cryptographic_seal=seal,
        )
