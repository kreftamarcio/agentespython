"""
agentespython.tiers
===================
⚡ HIERARQUIA CONCATENADA DE TIERS DO AGENTES POWER & MULTIAGENTES SOTA
Unifica as capacidades de:
- /agentes1 (Tier 1: Raciocínio Profundo, CoT Rigoroso, Provas Formais)
- /agentes2 (Tier 2: Engenharia de Código Ultra-Rápida & LPUs)
- /agentes3 (Tier 3: ModelScope Fleet, Ingestão Massiva & Grounding Web)
- /agentes-power (Orquestrador MoA Mestre)
"""

from __future__ import annotations

import asyncio
import os
import time
from typing import Any, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class TierResult:
    tier: str
    engine: str
    model: str
    content: str
    latency_ms: float
    success: bool
    error: Optional[str] = None


class AgentesTier1:
    """Tier 1: Deduções formais, provas matemáticas e raciocínio CoT em primeiros princípios."""

    def __init__(self, timeout: float = 40.0) -> None:
        self.timeout = timeout

    async def execute(self, prompt: str, system: Optional[str] = None, engine: str = "deepseek_r1") -> TierResult:
        t0 = time.perf_counter()
        try:
            from agentes_power import AgentesPowerOrchestrator
            orch = AgentesPowerOrchestrator(timeout=self.timeout)

            if engine == "opus":
                res = await orch.call_clickup_brain("clickup-brain-opus", prompt, system=system, role_label="Tier 1 Claude 3 Opus")
            elif engine == "grok":
                res = await orch.call_grok(prompt, system=system, role_label="Tier 1 xAI Grok 4.5")
            elif engine == "sonnet":
                res = await orch.call_clickup_brain("clickup-brain-sonnet", prompt, system=system, role_label="Tier 1 Claude 3.5 Sonnet")
            else:
                # Default: DeepSeek-R1 CoT
                res = await orch.call_deepseek_r1(prompt, system=system)

            dt = (time.perf_counter() - t0) * 1000
            return TierResult(
                tier="Tier 1 (Raciocínio & CoT)",
                engine=engine,
                model=res.model,
                content=res.content,
                latency_ms=dt,
                success=res.success,
                error=res.error
            )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return TierResult(
                tier="Tier 1 (Raciocínio & CoT)",
                engine=engine,
                model="N/A",
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc)
            )


class AgentesTier2:
    """Tier 2: Engenharia de código ultra-rápida, aceleração Groq LPUs e concorrência sem locks."""

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    async def execute(self, prompt: str, system: Optional[str] = None, engine: str = "groq") -> TierResult:
        t0 = time.perf_counter()
        try:
            from agentes_power import AgentesPowerOrchestrator
            orch = AgentesPowerOrchestrator(timeout=self.timeout)

            if engine == "codestral":
                res = await orch.call_mistral(prompt, system=system, role_label="Tier 2 Mistral Codestral")
            elif engine == "llama":
                res = await orch.call_llama33(prompt, system=system)
            elif engine == "qwen":
                res = await orch.call_modelscope(prompt, system=system, model="qwen-2.5-coder-32b")
            else:
                # Default: Groq LPU (800+ tok/s)
                res = await orch.call_groq(prompt, system=system, model="qwen/qwen3.8-27b", role_label="Tier 2 Groq LPU Qwen 3.8")

            dt = (time.perf_counter() - t0) * 1000
            return TierResult(
                tier="Tier 2 (Código & LPUs)",
                engine=engine,
                model=res.model,
                content=res.content,
                latency_ms=dt,
                success=res.success,
                error=res.error
            )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return TierResult(
                tier="Tier 2 (Código & LPUs)",
                engine=engine,
                model="N/A",
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc)
            )


class AgentesTier3:
    """Tier 3: Frota Alibaba ModelScope (4 tokens pool), Gemini 1M+ tokens e Grounding Web."""

    def __init__(self, timeout: float = 35.0) -> None:
        self.timeout = timeout

    async def execute(self, prompt: str, system: Optional[str] = None, engine: str = "modelscope") -> TierResult:
        t0 = time.perf_counter()
        try:
            from agentes_power import AgentesPowerOrchestrator
            orch = AgentesPowerOrchestrator(timeout=self.timeout)

            if engine == "web" or engine == "tavily":
                res = await orch.call_web_grounding(prompt[:150])
            elif engine == "gemini":
                res = await orch.call_gemini(model="gemini-3-flash-preview", prompt=prompt, system=system)
            elif engine == "kaggle":
                res = await orch.call_kaggle_benchmarks_model(prompt=prompt, system=system)
            else:
                # Default: ModelScope 4-Token Fleet
                res = await orch.call_modelscope(prompt=prompt, system=system, model="qwen-2.5-coder-32b")

            dt = (time.perf_counter() - t0) * 1000
            return TierResult(
                tier="Tier 3 (ModelScope & Big Context)",
                engine=engine,
                model=res.model,
                content=res.content,
                latency_ms=dt,
                success=res.success,
                error=res.error
            )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return TierResult(
                tier="Tier 3 (ModelScope & Big Context)",
                engine=engine,
                model="N/A",
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc)
            )

