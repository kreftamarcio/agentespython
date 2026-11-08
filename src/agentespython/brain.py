"""
agentespython.brain
===================
⚡ CLIENTE NATIVO CLICKUP BRAIN AI & CLAUDE / GPT-4O PROXY (:8123)
Unifica as capacidades de:
- /claude-opus (Claude 3 Opus - Raciocínio Profundo & Arquitetura L9)
- /claude-sonnet (Claude 3.5 Sonnet - Engenharia de Software SOTA)
- /claude-haiku (Claude 3.5 Haiku - Micro-ajustes & Respostas Instantâneas)
- /brain-ai (ClickUp Brain Multi-Model Suite)
- /brain-sota (Roteador Universal Automático)
- /brain-coder (Staff Coder & Systems Architect com AST Validation)
"""

from __future__ import annotations

import json
import time
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from agentespython.models import BrainModels


@dataclass
class BrainResult:
    success: bool
    model: str
    content: str
    latency_ms: float
    error: Optional[str] = None


class BrainAIClient:
    """Cliente para invocação do proxy local ClickUp Brain AI (:8123)."""

    def __init__(self, base_url: str = "http://127.0.0.1:8123", timeout: float = 45.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def call_model(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.2
    ) -> BrainResult:
        """Executa chamada ao endpoint OpenAI-compatible do ClickUp Brain."""
        t0 = time.perf_counter()
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = json.dumps({
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }).encode("utf-8")

        url = f"{self.base_url}/v1/chat/completions"
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    choices = data.get("choices", [])
                    content = choices[0]["message"]["content"] if choices else ""
                    dt = (time.perf_counter() - t0) * 1000
                    return BrainResult(
                        success=True,
                        model=model,
                        content=content.strip(),
                        latency_ms=dt
                    )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return BrainResult(
                success=False,
                model=model,
                content="",
                latency_ms=dt,
                error=str(exc)
            )

        dt = (time.perf_counter() - t0) * 1000
        return BrainResult(
            success=False,
            model=model,
            content="",
            latency_ms=dt,
            error="Resposta vazia ou código HTTP diferente de 200"
        )

    # --------------------------------------------------------------------------
    # Métodos Especializados de Cada Skill
    # --------------------------------------------------------------------------

    def call_opus(self, prompt: str, system: Optional[str] = None) -> BrainResult:
        """/claude-opus: Raciocínio profundo, arquitetura formal e síntese executiva."""
        return self.call_model(BrainModels.OPUS.value, prompt, system=system)

    def call_sonnet(self, prompt: str, system: Optional[str] = None) -> BrainResult:
        """/claude-sonnet: Engenharia de software SOTA, código tipado e concorrência."""
        return self.call_model(BrainModels.SONNET.value, prompt, system=system)

    def call_haiku(self, prompt: str, system: Optional[str] = None) -> BrainResult:
        """/claude-haiku: Micro-ajustes rápidos, linter e respostas instantâneas."""
        return self.call_model(BrainModels.HAIKU.value, prompt, system=system)

    def call_gpt4o(self, prompt: str, system: Optional[str] = None) -> BrainResult:
        """/gpt-4o: Alta densidade matemática, computação pesada e conformidade."""
        return self.call_model(BrainModels.GPT_4O.value, prompt, system=system)

    def call_coder(self, prompt: str, system: Optional[str] = None) -> BrainResult:
        """/brain-coder: Staff Coder & Systems Architect."""
        return self.call_model(BrainModels.CODER.value, prompt, system=system)

    def call_sota(self, prompt: str, system: Optional[str] = None) -> BrainResult:
        """/brain-sota: Roteador universal automático inteligente."""
        return self.call_model(BrainModels.SOTA.value, prompt, system=system)

    def call_workspace(self, query: str) -> BrainResult:
        """/brain-ai: Busca semântica no workspace do ClickUp."""
        return self.call_model(BrainModels.WORKSPACE.value, query)

