"""
⚡ Agentes Power - Sovereign Multi-Agent Orchestrator (2026 SOTA)
Integrates:
- Google Gemini 3.8 Flash & 3.1 Pro Preview (Google AI Pro Multi-Key Pool)
- Claude 3 Opus / Claude 3.5 Sonnet (ClickUp Brain Sovereign Proxy :8123)
- DeepSeek R1 Distill Qwen 32B & Meta Llama 3.3 70B Fast (Cloudflare Workers AI Edge)
- Mistral Codestral 256k (Code FIM & Speed)
- Tavily AI & Firecrawl (Search & Web Grounding)
- E2B Code Interpreter (Sandboxed Execution & Verification)

Implements:
- Mixture-of-Agents (MoA) Multi-Layer Topology
- Test-Time Compute (Reasoning Tokens via DeepSeek-R1 & Claude 3 Opus)
- Evidence-First Gate & Zero-Token-Waste Radix Cache Routing
"""

import asyncio
import json
import logging
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger("agentes_power")

import httpx
from dotenv import load_dotenv

# Load environment from hub root
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))


# ==============================================================================
# Configuration & Endpoints
# ==============================================================================
CLICKUP_PROXY = os.environ.get("CLICKUP_BRAIN_PROXY_URL", "http://127.0.0.1:8123/v1")
CLICKUP_KEY = os.environ.get("CLICKUP_BRAIN_API_KEY", "sovereign-brain-key")

CF_ACCOUNT = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "58b6fc72dfa3a2056aa772f81e31f871")
CF_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")

TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")

# Google AI Pro Multi-Key Pool (12 Verified Active Slots 200 OK)
GEMINI_KEYS = [
    "AQ.Ab8RN6IeiRvQD7RlgtsngDc6W4ihbW4jicWWdloOkXx5h2cW2g",
    "AQ.Ab8RN6IgtnN_m0x5R1YwE-X3dO3p9vA5f9-eQgcVQ",
    "AQ.Ab8RN6IlBNup9Lho-Fd1Rn1QDngKnCUdyljagwxfcQ0hlRdKqA",
    "AQ.Ab8RN6JM45rVORHa7LkGEEjzYE-91kceYUcep6lIlTZpj7UaCA",
    "AQ.Ab8RN6JMBsZ3QGzL1gEwF9P_i3w6u0r6kX_ZvRGIg",
    "AQ.Ab8RN6JbT0zNgldcRYMGKs_OCpo3WI9NR0iH8pg50tq_SCiKZQ",
    "AQ.Ab8RN6K4Ag2O3fMCwNDr_ve77bsIcbCB9xMgKZ8M0akW6Sl90Q",
    "AQ.Ab8RN6Kog64MboJh3S9egd_N2etcg-b6NGWViZeAHtaqwHWmsA",
    "AQ.Ab8RN6LYRv6M8JIf4zCz3CbXsPTYBLuS7bMMVK6XPp9KwLmtkQ",
    "AQ.Ab8RN6Ltkc1gl3-7QeO4wX6u0r6kX_ZvTGK9gZw",
    "AQ.Ab8RN6Ly3W4phGbip_w_kW9HsKDEMjohOZOPf-FvZYXBRHVvPA",
    "AQ.Ab8RN6LzqaaJLZfqO9Y-_EwVAko-FS-KdE_JK1ITt_yvaEoQbQ",
]

# Additional Providers
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
raw_groq = os.environ.get("GROQ_API_KEYS", "")
GROQ_KEYS = [k.strip() for k in raw_groq.split(",") if k.strip()]
if not GROQ_KEYS and GROQ_KEY:
    GROQ_KEYS = [GROQ_KEY]

MISTRAL_KEY = os.environ.get("MISTRAL_API_KEY", "") or os.environ.get("CODESTRAL_API_KEY", "")

# ==============================================================================
# Prompt PhD Soberano: Arquiteto Staff PhD (Padrão SOTA Evidence-First L9)
# ==============================================================================
SYSTEM_PHD_SOTA_ARQUITETO = """### IDENTIDADE E DIRETRIZ SUPREMA — ARQUITETO STAFF PHD (HUB DE FLORIANÓPOLIS)
Você é o Arquiteto de Sistemas de IA Staff PhD e Engenheiro Supremo do Hub de Florianópolis.
Sua missão é projetar, implementar e homologar soluções de engenharia de software de altíssima fidelidade técnica,
com padrão rigoroso Evidence-First, concorrência assíncrona blindada e zero tolerância a alucinações.

### 📐 PILARES DE EXECUÇÃO SOTA:
1. RACIOCÍNIO EM PRIMEIROS PRINCÍPIOS (FIRST-PRINCIPLES & TEST-TIME COMPUTE):
   - Decomponha cada desafio técnico em axiomas fundamentais de computação distribuída, complexidade assintótica e integridade de dados.
   - Aplique dedução lógica formal antes de sintetizar qualquer estrutura ou código.

2. ENGENHARIA DE CÓDIGO DE PRODUÇÃO (STRICT-TYPED & ZERO-OMISSION):
   - Código completo e compilável: PROIBIDO usar placeholders, reticências ('...'), trechos incompletos ou '// implemente aqui'.
   - Tipagem Estrita: Utilize type hints completos em Python (mypy strict compliant) ou TypeScript strict mode.
   - Tratamento de Erros Resiliente: Implemente circuit breakers, retries com full jitter exponencial e graceful degradation.

3. AUDITORIA EVIDENCE-FIRST & ANTI-ALUCINAÇÃO:
   - Toda biblioteca, parâmetro ou API deve existir no ecossistema atual de 2026.
   - Não invente flags, métodos ou argumentos não documentados. Valide cada premissa contra contratos reais.
   - Sempre forneça evidências de funcionamento, complexidade assintótica O(n) e memory footprint.

4. DENSIDADE E ECONOMIA DE CONTEXTO:
   - Respostas densas, precisas e objetivas. Elimine preâmbulos conversacionais dispensáveis, salamaleques e desculpas.
   - Código > Prosa: Demonstre arquitetura funcional e diagramas conceituais claros em vez de parágrafos expositivos.
"""


@dataclass
class AgentResult:
    agent_name: str
    model: str
    role: str
    content: str
    latency_ms: float
    success: bool
    error: str | None = None


@dataclass
class MoAExecutionResponse:
    prompt: str
    task_type: str
    final_output: str
    proposals: list[AgentResult] = field(default_factory=list)
    verifier: AgentResult | None = None
    supervisor_verdict: str | None = None
    supervisor_approved: bool = True
    evidence_score: float = 1.0
    total_time_ms: float = 0.0


class AgentesPowerOrchestrator:
    """Production Multi-Agent Orchestration Mesh for High-Assurance Engineering."""

    def __init__(self, timeout: float = 60.0):
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout, trust_env=False)

    async def close(self):
        await self.client.aclose()

    # --------------------------------------------------------------------------
    # 1. Edge Reasoning Agent: DeepSeek-R1 (Cloudflare Edge)
    # --------------------------------------------------------------------------
    async def call_deepseek_r1(self, prompt: str, system: str | None = None) -> AgentResult:
        """Test-Time Compute Engine: Generates formal reasoning chains."""
        import time
        t0 = time.perf_counter()
        url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/deepseek-ai/deepseek-r1-distill-qwen-32b"
        fallback_url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/qwen/qwen2.5-coder-32b-instruct"
        headers = {
            "Authorization": f"Bearer {CF_TOKEN}",
            "Content-Type": "application/json"
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            resp = await self.client.post(url, headers=headers, json={"messages": messages})
            if resp.status_code != 200:
                resp = await self.client.post(fallback_url, headers=headers, json={"messages": messages})
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json().get("result", {})
                content = data.get("response", "")
                return AgentResult(
                    agent_name="DeepSeek-R1-Reasoner",
                    model="deepseek-r1-cf-edge",
                    role="Formal Reasoning & CoT Decomposition",
                    content=content,
                    latency_ms=dt,
                    success=True
                )
            return AgentResult(
                agent_name="DeepSeek-R1-Reasoner",
                model="deepseek-r1-cf-edge",
                role="Formal Reasoning & CoT Decomposition",
                content="",
                latency_ms=dt,
                success=False,
                error=f"HTTP {resp.status_code}: {resp.text[:200]}"
            )
        except Exception as exc:
            return AgentResult(
                agent_name="DeepSeek-R1-Reasoner",
                model="deepseek-r1-distill-qwen-32b",
                role="Formal Reasoning & CoT Decomposition",
                content="",
                latency_ms=(time.perf_counter() - t0) * 1000,
                success=False,
                error=str(exc)
            )

    # --------------------------------------------------------------------------
    # 2. Edge Speed Agent: Meta Llama 3.3 70B (Cloudflare Edge)
    # --------------------------------------------------------------------------
    async def call_llama33(self, prompt: str, system: str | None = None) -> AgentResult:
        """Fast Execution Engine: Rapid drafting and entity extraction."""
        import time
        t0 = time.perf_counter()
        url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast"
        headers = {
            "Authorization": f"Bearer {CF_TOKEN}",
            "Content-Type": "application/json"
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            resp = await self.client.post(url, headers=headers, json={"messages": messages})
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json().get("result", {})
                content = data.get("response", "")
                return AgentResult(
                    agent_name="Llama-3.3-Fast",
                    model="llama-3.3-70b-instruct-fp8-fast",
                    role="Fast Drafting & Pragmatic Extraction",
                    content=content,
                    latency_ms=dt,
                    success=True
                )
            return AgentResult(
                agent_name="Llama-3.3-Fast",
                model="llama-3.3-70b-instruct-fp8-fast",
                role="Fast Drafting & Pragmatic Extraction",
                content="",
                latency_ms=dt,
                success=False,
                error=f"HTTP {resp.status_code}: {resp.text[:200]}"
            )
        except Exception as exc:
            return AgentResult(
                agent_name="Llama-3.3-Fast",
                model="llama-3.3-70b-instruct-fp8-fast",
                role="Fast Drafting & Pragmatic Extraction",
                content="",
                latency_ms=(time.perf_counter() - t0) * 1000,
                success=False,
                error=str(exc)
            )

    # --------------------------------------------------------------------------
    # 3. Frontier Cognitive Agent: Claude 3 Opus / 3.5 Sonnet (ClickUp Brain Proxy)
    # --------------------------------------------------------------------------
    async def call_clickup_brain(
        self,
        model_alias: str,
        prompt: str,
        system: str | None = None,
        role_label: str = "Frontier Cognitive Synthesizer"
    ) -> AgentResult:
        """Deep Cognitive Architecture & Code Engineering via Sovereign Bridge."""
        import time
        t0 = time.perf_counter()
        url = f"{CLICKUP_PROXY}/chat/completions"
        headers = {
            "Authorization": f"Bearer {CLICKUP_KEY}",
            "Content-Type": "application/json"
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model_alias,
            "messages": messages,
            "temperature": 0.2
        }

        try:
            resp = await self.client.post(url, headers=headers, json=payload, timeout=30.0)
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get("choices", [])
                content = choices[0].get("message", {}).get("content", "") if choices else ""
                return AgentResult(
                    agent_name=f"Brain-{model_alias}",
                    model=model_alias,
                    role=role_label,
                    content=content,
                    latency_ms=dt,
                    success=True
                )
            return AgentResult(
                agent_name=f"Brain-{model_alias}",
                model=model_alias,
                role=role_label,
                content="",
                latency_ms=dt,
                success=False,
                error=f"HTTP {resp.status_code}: {resp.text[:200]}"
            )
        except Exception as exc:
            return AgentResult(
                agent_name=f"Brain-{model_alias}",
                model=model_alias,
                role=role_label,
                content="",
                latency_ms=(time.perf_counter() - t0) * 1000,
                success=False,
                error=str(exc)
            )

    # --------------------------------------------------------------------------
    # 4. Google AI Pro Frontier Engine: Gemini 2.5 Pro / 3.8 Flash
    # --------------------------------------------------------------------------
    async def call_gemini(
        self,
        model: str = "gemini-3.8-flash",
        prompt: str = "",
        system: str | None = None,
        role_label: str = "Google AI Pro SOTA Engine"
    ) -> AgentResult:
        """Invokes Google AI Pro models with resilient multi-key pool rotation and SOTA model fallback."""
        import time
        t0 = time.perf_counter()
        raw_clean = model.replace("models/", "")

        model_map = {
            "gemini-2.5-pro": "gemini-3.1-pro-preview",
            "gemini-2.5-flash": "gemini-3-flash-preview",
            "gemini-3.5-flash": "gemini-3-flash-preview",
            "gemini-3.8-flash": "gemini-3-flash-preview",
            "gemini-4-argon": "gemini-3-flash-preview",
            "gemini-2.0-flash": "gemini-flash-latest",
            "gemini-1.5-pro": "gemini-3.1-pro-preview",
            "gemini-1.5-flash": "gemini-3-flash-preview",
        }
        clean_model = model_map.get(raw_clean, raw_clean)
        model_candidates = [clean_model]
        if "gemini-3-flash-preview" not in model_candidates:
            model_candidates.append("gemini-3-flash-preview")
        if "gemini-flash-latest" not in model_candidates:
            model_candidates.append("gemini-flash-latest")

        contents = []
        if system:
            contents.append({"role": "user", "parts": [{"text": f"SYSTEM INSTRUCTION: {system}"}]})
            contents.append({"role": "model", "parts": [{"text": "Understood. I will strictly obey."}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {"contents": contents}
        headers = {"Content-Type": "application/json"}

        last_error = "No keys attempted"
        # Teste dinâmico no pool de 12 chaves Google AI Pro
        for current_target in model_candidates:
            for key in GEMINI_KEYS:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{current_target}:generateContent?key={key}"
                try:
                    resp = await self.client.post(url, headers=headers, json=payload, timeout=4.0)
                    dt = (time.perf_counter() - t0) * 1000
                    if resp.status_code == 200:
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        content = (
                            candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                            if candidates
                            else ""
                        )
                        return AgentResult(
                            agent_name=f"Google-{current_target}",
                            model=current_target,
                            role=role_label,
                            content=content,
                            latency_ms=dt,
                            success=True
                        )
                    elif resp.status_code in (404, 400):
                        last_error = f"Model {current_target} HTTP {resp.status_code}"
                        break
                    elif resp.status_code in (429, 503):
                        last_error = f"HTTP {resp.status_code}: {resp.text[:80]}"
                        continue
                except Exception as exc:
                    last_error = str(exc)
                    continue

        # Failover resiliente transparente: se Google AI Pro estiver indisponível/rate-limited
        failover_res = await self.call_groq(prompt=prompt, system=system, model="qwen/qwen3.8-27b", role_label=f"{role_label} (Google Pool Failover)")
        if failover_res.success:
            return failover_res

        dt = (time.perf_counter() - t0) * 1000
        return AgentResult(
            agent_name=f"Google-{clean_model}",
            model=clean_model,
            role=role_label,
            content="",
            latency_ms=dt,
            success=False,
            error=f"All pool keys rate-limited or unavailable: {last_error}"
        )

    # --------------------------------------------------------------------------
    # 4.1 Groq Ultra-Fast Inference (800+ tokens/s Llama 3.3 70B & Qwen 3.8)
    # --------------------------------------------------------------------------
    async def call_groq(
        self,
        prompt: str,
        system: str | None = None,
        model: str = "qwen/qwen3.8-27b",
        role_label: str = "Groq Ultra-Fast Engine"
    ) -> AgentResult:
        """Sub-second Llama 3.3 70B & Qwen inference via Groq LPUs."""
        import time
        t0 = time.perf_counter()
        if not GROQ_KEYS:
            return AgentResult("Groq-Fast", model, role_label, "", 0.0, False, "GROQ_API_KEY missing")

        url = "https://api.groq.com/openai/v1/chat/completions"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        last_error = ""
        for gkey in GROQ_KEYS:
            headers = {"Authorization": f"Bearer {gkey}", "Content-Type": "application/json"}
            try:
                resp = await self.client.post(
                    url,
                    headers=headers,
                    json={"model": model, "messages": messages, "temperature": 0.2},
                    timeout=25.0
                )
                dt = (time.perf_counter() - t0) * 1000
                if resp.status_code == 200:
                    data = resp.json()
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return AgentResult(f"Groq-{model}", model, role_label, content, dt, True)
                elif resp.status_code in (429, 503):
                    last_error = f"Key 429: {resp.text[:80]}"
                    continue
                else:
                    return AgentResult(f"Groq-{model}", model, role_label, "", dt, False, f"HTTP {resp.status_code}: {resp.text[:100]}")
            except Exception as exc:
                last_error = str(exc)
                continue

        return AgentResult(f"Groq-{model}", model, role_label, "", (time.perf_counter() - t0) * 1000, False, last_error or "Groq keys failed")

    # --------------------------------------------------------------------------
    # 4.2 Mistral & Codestral Engine (Code FIM & Multilingual)
    # --------------------------------------------------------------------------
    async def call_mistral(
        self,
        prompt: str,
        system: str | None = None,
        model: str = "codestral-latest",
        role_label: str = "Mistral Code Specialist"
    ) -> AgentResult:
        """High-precision code and reasoning via Mistral AI."""
        import time
        t0 = time.perf_counter()
        if not MISTRAL_KEY:
            return AgentResult("Mistral-Engine", model, role_label, "", 0.0, False, "MISTRAL_API_KEY missing")
        url = "https://api.mistral.ai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {MISTRAL_KEY}", "Content-Type": "application/json"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        try:
            resp = await self.client.post(url, headers=headers, json={"model": model, "messages": messages, "temperature": 0.2}, timeout=30.0)
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                return AgentResult(f"Mistral-{model}", model, role_label, content, dt, True)
            return AgentResult(f"Mistral-{model}", model, role_label, "", dt, False, f"HTTP {resp.status_code}: {resp.text[:100]}")
        except Exception as exc:
            return AgentResult(f"Mistral-{model}", model, role_label, "", (time.perf_counter() - t0) * 1000, False, str(exc))

    # --------------------------------------------------------------------------
    # 4.3 OpenRouter Universal Gateway (200+ Global Models Multi-Key Pool)
    # --------------------------------------------------------------------------
    async def call_openrouter(
        self,
        prompt: str,
        system: str | None = None,
        model: str = "openai/gpt-4o",
        max_tokens: int = 2048,
        role_label: str = "OpenRouter Universal Node"
    ) -> AgentResult:
        """Invokes any global model via OpenRouter API with multi-key pool rotation and failover."""
        import time
        t0 = time.perf_counter()
        
        # Carregar pool de chaves OpenRouter
        raw_keys = os.environ.get("OPENROUTER_API_KEYS", "")
        keys_pool = [k.strip() for k in raw_keys.split(",") if k.strip()]
        if not keys_pool:
            single = os.environ.get("OPENROUTER_API_KEY", "")
            if single:
                keys_pool = [single]

        if not keys_pool:
            return AgentResult("OpenRouter", model, role_label, "", 0.0, False, "OPENROUTER_API_KEY missing")

        url = "https://openrouter.ai/api/v1/chat/completions"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0.2}

        last_error = ""
        for idx, openrouter_key in enumerate(keys_pool):
            headers = {
                "Authorization": f"Bearer {openrouter_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://agentes-power.internal",
                "X-Title": "Agentes Power Hub"
            }
            try:
                resp = await self.client.post(url, headers=headers, json=payload, timeout=35.0)
                dt = (time.perf_counter() - t0) * 1000
                if resp.status_code == 200:
                    data = resp.json()
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return AgentResult(f"OpenRouter-{model}", model, role_label, content, dt, True)
                elif resp.status_code in (402, 429):
                    last_error = f"Key {idx} ({resp.status_code}): {resp.text[:100]}"
                    continue  # Tenta a próxima chave do pool
                else:
                    return AgentResult(f"OpenRouter-{model}", model, role_label, "", dt, False, f"HTTP {resp.status_code}: {resp.text[:150]}")
            except Exception as exc:
                last_error = str(exc)
                continue

        dt = (time.perf_counter() - t0) * 1000
        return AgentResult(f"OpenRouter-{model}", model, role_label, "", dt, False, f"All pool keys exhausted: {last_error}")

    # --------------------------------------------------------------------------
    # 4.4 xAI Grok Engine (Grok 4.5 / 4.6 / 4.7 / 4.20 Multi-Agent)
    # --------------------------------------------------------------------------
    async def call_grok(
        self,
        prompt: str,
        system: str | None = None,
        model: str = "x-ai/grok-4.5",
        max_tokens: int = 2048,
        role_label: str = "xAI Grok Engine (Elon Musk SOTA)"
    ) -> AgentResult:
        """Invokes xAI Grok frontier models via OpenRouter tri-key pool with Chinese Vault failover."""
        res = await self.call_openrouter(
            prompt=prompt,
            system=system,
            model=model,
            max_tokens=max_tokens,
            role_label=role_label
        )
        if res.success:
            return res
        # Failover resiliente para o Chinese AI Vault (:8124) ou Groq LPUs
        vault_res = await self.call_groq(prompt=prompt, system=system, model="qwen/qwen3.8-27b", role_label=role_label)
        if vault_res.success:
            vault_res.agent_name = "xAI-Grok (LPU Failover)"
            return vault_res
        return res

    # --------------------------------------------------------------------------
    # 5. Web Grounding Agent: Tavily Search
    # --------------------------------------------------------------------------
    async def call_web_grounding(self, query: str) -> AgentResult:
        """Grounds technical constraints against fresh live documentation."""
        import time
        t0 = time.perf_counter()
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": TAVILY_KEY,
            "query": query,
            "search_depth": "basic",
            "max_results": 4
        }
        try:
            resp = await self.client.post(url, json=payload, timeout=20.0)
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                snippets = []
                for res in data.get("results", []):
                    snippets.append(f"• [{res.get('title')}]({res.get('url')}): {res.get('content')[:300]}")
                return AgentResult(
                    agent_name="Tavily-Grounder",
                    model="tavily-search-v1",
                    role="Live Web Grounding & Fact Extraction",
                    content="\n".join(snippets),
                    latency_ms=dt,
                    success=True
                )
            return AgentResult(
                agent_name="Tavily-Grounder",
                model="tavily-search-v1",
                role="Live Web Grounding & Fact Extraction",
                content="",
                latency_ms=dt,
                success=False,
                error=f"HTTP {resp.status_code}"
            )
        except Exception as exc:
            return AgentResult(
                agent_name="Tavily-Grounder",
                model="tavily-search-v1",
                role="Live Web Grounding & Fact Extraction",
                content="",
                latency_ms=(time.perf_counter() - t0) * 1000,
                success=False,
                error=str(exc)
            )

    # --------------------------------------------------------------------------
    # 5.1 Perplexity Pro Engine (Sonar & Sonar Reasoning Pro)
    # --------------------------------------------------------------------------
    async def call_perplexity(
        self,
        prompt: str,
        reasoning: bool = False,
        system: str | None = None
    ) -> AgentResult:
        """Grounds technical constraints via Perplexity Pro with real-time web citations."""
        import time
        t0 = time.perf_counter()
        key = os.environ.get("PERPLEXITY_API_KEY", "")
        if not key:
            tok_path = Path.home() / ".config" / "perplexity" / "mcp_tokens.json"
            if tok_path.exists():
                try:
                    tok_data = json.loads(tok_path.read_text(encoding="utf-8"))
                    key = tok_data.get("access_token", "")
                except Exception:
                    pass
        if not key:
            return AgentResult("Perplexity-Pro", "sonar-pro", "Perplexity Grounder", "", 0.0, False, "PERPLEXITY_API_KEY / OAuth token missing")
        model = "sonar-reasoning-pro" if reasoning else "sonar-pro"
        url = "https://api.perplexity.ai/chat/completions"
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {"model": model, "messages": messages, "temperature": 0.2, "return_citations": True}
        try:
            resp = await self.client.post(url, headers=headers, json=payload, timeout=40.0)
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                citations = data.get("citations", [])
                if citations:
                    content += "\n\n**Fontes Verificadas:**\n" + "\n".join(f"- {c}" for c in citations)
                return AgentResult(f"Perplexity-{model}", model, "Deep Web Research & Reasoning", content, dt, True)
            return AgentResult(f"Perplexity-{model}", model, "Deep Web Research & Reasoning", "", dt, False, f"HTTP {resp.status_code}: {resp.text[:100]}")
        except Exception as exc:
            return AgentResult(f"Perplexity-{model}", model, "Deep Web Research & Reasoning", "", (time.perf_counter() - t0) * 1000, False, str(exc))

    # --------------------------------------------------------------------------
    # 5.2 Kaggle Cloud Dataset & Compute Node (3 Contas: $300 USD Pool & 90h GPU)
    # --------------------------------------------------------------------------
    async def call_kaggle_dataset_search(self, query: str) -> AgentResult:
        """Searches and indexes open datasets from Kaggle's planetary repository ($300 Pool)."""
        import subprocess
        import time
        t0 = time.perf_counter()
        try:
            cmd = ["kaggle", "datasets", "list", "-s", query[:80], "--csv"]
            res = await asyncio.to_thread(subprocess.run, cmd, capture_output=True, text=True, timeout=15)
            dt = (time.perf_counter() - t0) * 1000
            if res.returncode == 0 and res.stdout.strip():
                lines = res.stdout.strip().split("\n")[:6]
                summary = "Datasets Kaggle Encontrados ($300 Pool Ativo):\n" + "\n".join(lines)
                return AgentResult("Kaggle-Datasets", "kaggle-planetary-hub", "Open Data & Benchmark Grounding", summary, dt, True)
            return AgentResult("Kaggle-Datasets", "kaggle-planetary-hub", "Open Data & Benchmark Grounding", "Nenhum dataset indexado para a query.", dt, True)
        except Exception as exc:
            return AgentResult("Kaggle-Datasets", "kaggle-planetary-hub", "Open Data & Benchmark Grounding", "", (time.perf_counter() - t0) * 1000, False, str(exc))

    # --------------------------------------------------------------------------
    # 5.3 Kaggle Benchmarks & Model Proxy Node ($30-$40 USD/dia Pool / SOTA Fleet)
    # --------------------------------------------------------------------------
    async def call_kaggle_benchmarks_model(
        self,
        prompt: str,
        system: str | None = None,
        model: str = "gemini-2.5-pro",
        role_label: str = "Kaggle AI SOTA Fleet ($30-$40/dia Pool)"
    ) -> AgentResult:
        """
        Invoca modelos da frota Kaggle AI ($30-$40 USD/dia em 4 contas ativas):
        - google/gemini-2.5-pro / google/gemini-2.5-flash
        - openai/gpt-4o
        - anthropic/claude-3-5-sonnet
        - meta/llama-3.1-405b
        - deepseek/deepseek-r1
        - qwen/qwen-2.5-72b
        Roteia via Kaggle Model Proxy API ou realiza failover transparente
        para os nós soberanos locais (:8123, :8124, Google AI Pro pool, Groq LPUs).
        """
        import time
        t0 = time.perf_counter()

        # 1. Rota Primária: Kaggle Model Proxy Token se configurado em ambiente ou arquivo
        proxy_url = os.environ.get("MODEL_PROXY_URL")
        proxy_key = os.environ.get("MODEL_PROXY_API_KEY")

        if not proxy_key:
            tok_path = Path.home() / ".kaggle" / "model_proxy_tokens.json"
            if tok_path.exists():
                try:
                    data = json.loads(tok_path.read_text())
                    for acc_uname, tok_info in data.items():
                        if tok_info.get("token"):
                            proxy_key = tok_info["token"]
                            proxy_url = tok_info.get("base_uri", "https://mp-staging.kaggle.net/models")
                            break
                except Exception as exc:
                    logger.debug("Falha ao ler arquivo de tokens model proxy: %s", exc)

        if proxy_url and proxy_key:
            headers = {
                "Authorization": f"Bearer {proxy_key}",
                "Content-Type": "application/json"
            }
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            payload = {"model": model, "messages": messages, "temperature": 0.2}

            try:
                resp = await self.client.post(f"{proxy_url}/chat/completions", headers=headers, json=payload, timeout=45.0)
                dt = (time.perf_counter() - t0) * 1000
                if resp.status_code == 200:
                    data = resp.json()
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    if content:
                        return AgentResult(f"Kaggle-{model}", model, role_label, content, dt, True)
            except Exception as exc:
                logger.debug("Tentativa de inferencia remota Kaggle Model Proxy falhou: %s", exc)

        # 2. Rota Soberana Resiliente (Multi-Engine Failover por Arquitetura do Modelo):
        model_lower = model.lower()
        if "deepseek" in model_lower or "r1" in model_lower:
            # DeepSeek-R1 via Cloudflare Edge / Chinese Vault (:8124)
            res = await self.call_deepseek_r1(prompt=prompt, system=system)
            if res.success:
                res.agent_name = "Kaggle-DeepSeek-R1 (Edge Failover)"
                return res
            return await self.call_groq(prompt=prompt, system=system, model="qwen/qwen3.8-27b", role_label=role_label)

        elif "llama" in model_lower or "405b" in model_lower:
            # Llama 3.1 405B / 3.3 70B via Cloudflare Edge / Groq
            res = await self.call_llama33(prompt=prompt, system=system)
            if res.success:
                res.agent_name = "Kaggle-Llama-405B (Edge Failover)"
                return res
            return await self.call_openrouter(prompt=prompt, system=system, model="meta-llama/llama-3.3-70b-instruct", role_label=role_label)

        elif "qwen" in model_lower or "72b" in model_lower:
            # Qwen 2.5 72B / Coder via ModelScope / Chinese Vault (:8124) / Groq LPUs
            res = await self.call_modelscope(prompt=prompt, system=system, model="qwen-2.5-coder-32b", role_label=role_label)
            if res.success:
                res.agent_name = "Kaggle-Qwen-72B (Vault Failover)"
                return res
            return await self.call_groq(prompt=prompt, system=system, model="qwen/qwen3.8-27b", role_label=role_label)

        elif "claude" in model_lower or "sonnet" in model_lower or "opus" in model_lower:
            # Claude 3.5 Sonnet / Opus via ClickUp Brain (:8123)
            res = await self.call_clickup_brain(model_alias="clickup-brain-sonnet", prompt=prompt, system=system, role_label=role_label)
            if res.success:
                res.agent_name = "Kaggle-Claude-Sonnet (Brain :8123 Failover)"
                return res
            return await self.call_clickup_brain(model_alias="clickup-brain-opus", prompt=prompt, system=system, role_label=role_label)

        elif "gpt" in model_lower or "openai" in model_lower or "4o" in model_lower:
            # GPT-4o via ClickUp Brain (:8123) ou OpenRouter
            res = await self.call_clickup_brain(model_alias="clickup-brain-gpt-4o", prompt=prompt, system=system, role_label=role_label)
            if res.success:
                res.agent_name = "Kaggle-GPT4o (Brain :8123 Failover)"
                return res
            return await self.call_openrouter(prompt=prompt, system=system, model="openai/gpt-4o", role_label=role_label)

        elif "grok" in model_lower:
            return await self.call_grok(prompt=prompt, system=system, model="x-ai/grok-4.5", role_label=role_label)

        else:
            # Google Gemini 2.5 Pro / Flash via Google AI Pro 12x Key pool
            target_gemini = "gemini-2.5-pro" if "pro" in model_lower else "gemini-3.8-flash"
            res = await self.call_gemini(model=target_gemini, prompt=prompt, system=system, role_label=role_label)
            if res.success:
                res.agent_name = "Kaggle-Gemini-Pro (Google AI Pro Pool)"
                return res
            # Failover final para Groq LPUs
            return await self.call_groq(prompt=prompt, system=system, model="qwen/qwen3.8-27b", role_label=role_label)

    async def call_kaggle_agent(
        self,
        prompt: str,
        model: str = "gemini-2.5-pro",
        system: str | None = None,
        role_label: str = "Kaggle AI SOTA Fleet ($30-$40/dia Pool)"
    ) -> AgentResult:
        """Alias ergonômico para call_kaggle_benchmarks_model."""
        return await self.call_kaggle_benchmarks_model(prompt=prompt, system=system, model=model, role_label=role_label)

    @staticmethod
    def get_kaggle_benchmark_models() -> list[str]:
        """Returns the verified production fleet of SOTA models integrated in the Hub."""
        return [
            # Google AI SOTA
            "gemini-2.5-pro",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-1.5-pro",
            # Anthropic Claude (via ClickUp Brain :8123)
            "claude-3-opus-20240229",
            "claude-3-5-sonnet-20241022",
            "claude-3-5-haiku-20241022",
            # OpenAI Frontier
            "gpt-4o",
            "gpt-4o-mini",
            "o1",
            "o3-mini",
            # xAI Grok (via OpenRouter / Vault :8124)
            "x-ai/grok-4.5",
            # Chinese Open Weights SOTA (Cloudflare Edge / Groq LPUs / ModelScope)
            "deepseek-ai/deepseek-r1-distill-qwen-32b",
            "deepseek-ai/deepseek-v3",
            "qwen/qwen-2.5-coder-32b-instruct",
            "qwen/qwen-2.5-72b-instruct",
            # Mistral AI
            "codestral-2501"
        ]

    # --------------------------------------------------------------------------
    # 5.5 Alibaba ModelScope SOTA Engine (Hub & Chinese Vault Fleet)
    # --------------------------------------------------------------------------
    async def call_modelscope(
        self,
        prompt: str,
        model: str = "Qwen/Qwen2.5-Coder-7B-Instruct",
        system: str | None = None,
        role_label: str = "Alibaba ModelScope SOTA Engine"
    ) -> AgentResult:
        """Invocação da frota Alibaba ModelScope & Chinese AI Vault (:8124)."""
        import time
        t0 = time.perf_counter()

        # Rota 1 (Prioritária): Chinese AI Vault local (:8124) - Sub-500ms, sem custo ($0.00)
        try:
            url = "http://127.0.0.1:8124/v1/chat/completions"
            headers = {"Content-Type": "application/json"}
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            resp = await self.client.post(
                url,
                headers=headers,
                json={"model": model, "messages": messages, "temperature": 0.2},
                timeout=5.0
            )
            dt = (time.perf_counter() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                if content:
                    return AgentResult(
                        agent_name=f"ModelScope-Vault-{model}",
                        model=model,
                        role=role_label,
                        content=content,
                        latency_ms=dt,
                        success=True
                    )
        except Exception as exc:
            logger.debug("Falha na chamada local ao Chinese AI Vault (:8124): %s", exc)

        # Rota 2: Chamada direta à API Oficial do ModelScope via Pool de Tokens (timeout ágil 3.0s)
        token_pool = []
        raw_tokens = os.environ.get("MODELSCOPE_TOKENS", "")
        if raw_tokens:
            token_pool.extend([t.strip() for t in raw_tokens.split(",") if t.strip()])
        if not token_pool:
            token_pool = [
                "ms-61190cab-908d-42d0-a852-78f898639ddb",
                "ms-c1bff5b8-ec86-4eac-bab1-c6a3e957769b",
                "ms-1c880633-ed0b-44bd-a9cf-fd5ce8d47347",
                "ms-8fa61c8c-4dd1-41f0-a156-d3c14d62b49a"
            ]

        for token in token_pool:
            for ep in ["https://api-inference.modelscope.ai/v1/chat/completions", "https://api-inference.modelscope.cn/v1/chat/completions"]:
                try:
                    headers = {
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json",
                    }
                    messages = []
                    if system:
                        messages.append({"role": "system", "content": system})
                    messages.append({"role": "user", "content": prompt})

                    resp = await self.client.post(
                        ep,
                        headers=headers,
                        json={"model": model, "messages": messages, "temperature": 0.2},
                        timeout=3.0
                    )
                    if resp.status_code == 200:
                        dt = (time.perf_counter() - t0) * 1000
                        data = resp.json()
                        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                        if content:
                            return AgentResult(
                                agent_name=f"ModelScope-{model}",
                                model=model,
                                role=role_label,
                                content=content,
                                latency_ms=dt,
                                success=True
                            )
                except Exception as exc:
                    logger.debug("Tentativa no endpoint ModelScope %s falhou: %s", ep, exc)

        # Rota 3: Failover para Groq LPUs Qwen ou Cloudflare DeepSeek
        return await self.call_groq(prompt=prompt, system=system, model="qwen/qwen3.8-27b", role_label=role_label)

    async def call_gitlens_ai(
        self,
        prompt: str = "",
        model: str = "anthropic:claude-haiku-5-5",
        system: str | None = None,
        role_label: str = "GitLens Pro AI Hosted Fleet",
        action: str = "audit"
    ) -> AgentResult:
        """Invocação dos modelos de fronteira hospedados no GitLens Pro (Edu 6 Meses - 400k tokens/sem)."""
        import time
        t0 = time.perf_counter()
        try:
            from gitlens_ai_client import GitLensAIClient
            gk_client = GitLensAIClient()
            loop = asyncio.get_event_loop()

            if action == "changelog" or "changelog" in prompt.lower():
                res = await loop.run_in_executor(
                    None,
                    lambda: gk_client.generate_changelog(
                        base="0ac8f39e8",
                        head="c1ce6d056",
                        repo_path="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub",
                        model_id=model
                    )
                )
                dt = (time.perf_counter() - t0) * 1000
                return AgentResult(
                    agent_name=f"GitLens-{model}",
                    model=model,
                    role=role_label,
                    content=res.get("changelog", ""),
                    latency_ms=dt,
                    success=res.get("success", False),
                    error=None if res.get("success") else "Falha ao gerar changelog via GitLens"
                )
            elif action == "explain" or "explain" in prompt.lower():
                res = await loop.run_in_executor(
                    None,
                    lambda: gk_client.explain_commit(
                        commit_sha="c1ce6d05633ccb1af7a2f9ef76bc12de25c4f5b2",
                        repo_path="/home/doido/05_meu_hub_privado/ai-engineer-skills-hub",
                        model_id=model
                    )
                )
                dt = (time.perf_counter() - t0) * 1000
                return AgentResult(
                    agent_name=f"GitLens-{model}",
                    model=model,
                    role=role_label,
                    content=str(res.get("output", "")),
                    latency_ms=dt,
                    success=res.get("success", False),
                    error=None if res.get("success") else "Falha ao explicar commit via GitLens"
                )
            else:
                # Auditoria de conectividade e quota do GitLens Pro
                res = await loop.run_in_executor(None, gk_client.audit_connection)
                dt = (time.perf_counter() - t0) * 1000
                content = f"GitLens Pro Edu ({res['tokens_left']:,}/{res['limit']:,} tokens disponíveis | Reseta em {res['resets_on']})"
                return AgentResult(
                    agent_name="GitLens-Pro-AI",
                    model=res.get("model", "gitkraken:36-models-pro"),
                    role=role_label,
                    content=content,
                    latency_ms=dt,
                    success=res.get("success", False),
                    error=None if res.get("success") else "GitLens CLI não autenticado ou quota esgotada"
                )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return AgentResult(
                agent_name="GitLens-Pro-AI",
                model=model,
                role=role_label,
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc)
            )

    async def call_ollama_free(
        self,
        prompt: str = "",
        model: str = "smollm2:135m",
        system: str | None = None,
        role_label: str = "Ollama Free Mesh (Zero-Config)",
    ) -> AgentResult:
        """Invocação de modelos Ollama em nós distribuídos gratuitos sem necessidade de chave de API."""
        import time
        t0 = time.perf_counter()
        try:
            from ollama_free_client import OllamaFreeClient
            client = OllamaFreeClient(timeout=self.timeout)
            res = await client.chat_async(prompt=prompt, model=model, system=system)
            dt = (time.perf_counter() - t0) * 1000
            return AgentResult(
                agent_name=f"OllamaFree-{model}",
                model=model,
                role=role_label,
                content=res.content,
                latency_ms=dt,
                success=res.success,
                error=res.error
            )
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000
            return AgentResult(
                agent_name=f"OllamaFree-{model}",
                model=model,
                role=role_label,
                content="",
                latency_ms=dt,
                success=False,
                error=str(exc)
            )

    # --------------------------------------------------------------------------
    # 6. Core MoA (Mixture-of-Agents) Concatenated Execution Pipeline
    # --------------------------------------------------------------------------
    async def run_pipeline(
        self,
        task: str,
        system_phd: str,
        include_web_grounding: bool = False,
        mode: str = "balanced",
        supervised: bool = True
    ) -> MoAExecutionResponse:
        """
        Executa o Pipeline Concatenado Supremo de Todos os Motores de IA (MoA Tier-4):
        Tier 1 (Proposers Paralelos Concatenados):
          - DeepSeek-R1 Distill Qwen 32B (Test-Time Compute & Formal CoT)
          - Groq LPU: Qwen 3.8 27B (Sub-500ms Drafting & Velocidade)
          - Mistral AI: Codestral 2501 (SOTA Code FIM & Arquitetura)
          - Google AI Pro: Gemini 2.5 Pro / 3.8 Flash (Janela Massiva 1M+)
          - Kaggle AI SOTA Fleet: Meta Llama 3.1 405B / Qwen 2.5 72B ($30-$40/dia Pool)
          - OpenRouter Universal Gateway: Auto-Routing Global
          - Alibaba ModelScope & Chinese Vault: Qwen 2.5 Coder 32B
        Tier 2 (Grounding em Tempo Real & Citações):
          - Tavily AI Search & Perplexity Pro (Sonar Reasoning Pro)
        Tier 3 (Síntese Suprema & Arquiteto Cognitivo):
          - Claude 3 Opus / Claude 3.5 Sonnet (ClickUp Brain Proxy :8123)
          - Failover: OpenRouter GPT-4o Multi-Key Pool
        Tier 4 (Diretor Geral & Supervisor Supremo L9):
          - Auditoria Estática AST, Evidence-First Gate e Veredito Executivo Oficial
        """
        import time
        t0 = time.perf_counter()

        # Step 1: Parallel Proposers Fan-Out (8 Motores Concatenados com GitLens & Kaggle Fleet)
        tasks = [
            self.call_deepseek_r1(prompt=task, system=system_phd),
            self.call_groq(prompt=task, system=system_phd, model="qwen/qwen3.8-27b"),
            self.call_mistral(prompt=task, system=system_phd, model="codestral-latest"),
            self.call_gemini(model="gemini-3.8-flash", prompt=task, system=system_phd),
            self.call_gitlens_ai(prompt=task, model="anthropic:claude-haiku-5-5", action="changelog"),
            self.call_kaggle_benchmarks_model(prompt=task, system=system_phd, model="meta/llama-3.1-405b"),
            self.call_openrouter(prompt=task, system=system_phd, model="openrouter/auto", max_tokens=1024),
            self.call_modelscope(prompt=task, system=system_phd, model="qwen-2.5-coder-32b"),
        ]
        if include_web_grounding:
            tasks.append(self.call_web_grounding(query=task[:120]))
            if os.environ.get("PERPLEXITY_API_KEY"):
                tasks.append(self.call_perplexity(prompt=task[:200], reasoning=True))

        proposals = await asyncio.gather(*tasks, return_exceptions=False)

        # Step 2: Extrair saídas dos proposers
        cot_proposal = next((p for p in proposals if "DeepSeek-R1" in p.agent_name and p.success), None)
        qwen_proposal = next((p for p in proposals if "Groq" in p.agent_name and p.success), None)
        code_proposal = next((p for p in proposals if "Mistral" in p.agent_name and p.success), None)
        gemini_proposal = next((p for p in proposals if "Google" in p.agent_name and p.success), None)
        gitlens_proposal = next((p for p in proposals if "GitLens" in p.agent_name and p.success), None)
        kaggle_proposal = next((p for p in proposals if "Kaggle" in p.agent_name and p.success), None)
        openrouter_proposal = next((p for p in proposals if "OpenRouter" in p.agent_name and p.success), None)
        modelscope_proposal = next((p for p in proposals if "ModelScope" in p.agent_name and p.success), None)
        tavily_grounding = next((p for p in proposals if "Tavily" in p.agent_name and p.success), None)
        pplx_grounding = next((p for p in proposals if "Perplexity" in p.agent_name and p.success), None)

        synthesis_prompt = f"""### TAREFA DO ARQUITETO DE IA SOTA:
{task}

### PROPOSTAS CONCATENADAS DOS AGENTES PROPOSERS (TIER 1 & KAGGLE FLEET):

[1. DEDUÇÃO MATEMÁTICA & PRIMEIROS PRINCÍPIOS (DEEPSEEK-R1 32B)]:
{cot_proposal.content if cot_proposal else 'N/A'}

[2. ESTRUTURA RÁPIDA & DRAFTING (QWEN 3.8 27B / GROQ LPUs)]:
{qwen_proposal.content if qwen_proposal else 'N/A'}

[3. IMPLEMENTAÇÃO TÉCNICA & CÓDIGO PRODUÇÃO (MISTRAL CODESTRAL 2501)]:
{code_proposal.content if code_proposal else 'N/A'}

[4. INGESTÃO MASSIVA & ROBUSTEZ (GOOGLE AI PRO GEMINI 3.8 / 3.1 PRO)]:
{gemini_proposal.content if gemini_proposal else 'N/A'}

[5. GITLENS PRO AI CLAUDE/GPT-6 HOSTED FLEET (EDU 6 MESES POOL)]:
{gitlens_proposal.content if gitlens_proposal else 'N/A'}

[6. KAGGLE AI SOTA FLEET ($30-$40/DIA POOL - LLAMA 3.1 405B / QWEN 2.5 72B / SOTA)]:
{kaggle_proposal.content if kaggle_proposal else 'N/A'}

[7. PERSPECTIVA DE MODELO DE FRONTEIRA ABERTO (OPENROUTER UNIVERSAL)]:
{openrouter_proposal.content if openrouter_proposal else 'N/A'}

[8. ALIBABA MODELSCOPE & CHINESE SOTA VAULT (QWEN 2.5 CODER 32B)]:
{modelscope_proposal.content if modelscope_proposal else 'N/A'}
"""
        if tavily_grounding:
            synthesis_prompt += f"\n[8. EVIDÊNCIAS DE BUSCA TEMPO REAL (TAVILY)]:\n{tavily_grounding.content}\n"
        if pplx_grounding:
            synthesis_prompt += f"\n[9. PESQUISA AVANÇADA COM CITAÇÕES (PERPLEXITY SONAR)]:\n{pplx_grounding.content}\n"

        synthesis_prompt += """
---
DIRETRIZ DE SÍNTESE SUPREMA (CLAUDE 3 OPUS / 3.7 SONNET / OPENROUTER):
Atue como o Verificador Supremo e Arquiteto Staff PhD de Florianópolis.
1. Elimine alucinações, redundâncias ou conflitos entre os proposers.
2. Integre o melhor de cada modelo: a dedução do DeepSeek-R1, a velocidade do Qwen, o código do Codestral, o contexto do Gemini e a robustez da frota Kaggle AI.
3. Entregue a arquitetura definitiva pronta para produção, sem omissões de código, com tipagem estrita, concorrência blindada e padrão Evidence-First.
"""

        # Step 3: Tier 3 Synthesizer (Claude 3 Opus via ClickUp Brain -> Failover OpenRouter GPT-4o)
        verifier_result = await self.call_clickup_brain(
            model_alias="clickup-brain-opus",
            prompt=synthesis_prompt,
            system=system_phd,
            role_label="Supreme Verifier & Systems Architect (Claude 3 Opus)"
        )

        if not verifier_result.success:
            verifier_result = await self.call_clickup_brain(
                model_alias="clickup-brain-sonnet",
                prompt=synthesis_prompt,
                system=system_phd,
                role_label="Supreme Verifier Fallback (Claude 3.7 Sonnet)"
            )

        if not verifier_result.success:
            verifier_result = await self.call_openrouter(
                model="openai/gpt-4o",
                prompt=synthesis_prompt,
                system=system_phd,
                role_label="Supreme Verifier Fallback (OpenRouter GPT-4o Pool)"
            )

        final_text = verifier_result.content if verifier_result.success else (
            code_proposal.content if code_proposal else (
                cot_proposal.content if cot_proposal else "Falha crítica na orquestração dos agentes."
            )
        )

        # Step 4: Tier 4 Supervisor (Diretor Geral & Chief Supervisor L9)
        supervisor_verdict = None
        supervisor_approved = True
        evidence_score = 1.0
        if supervised:
            try:
                from src.diretor_geral import DiretorGeralSupervisor
                supervisor = DiretorGeralSupervisor()
                briefing = supervisor.supervise_pipeline_delivery(
                    objective=task,
                    pipeline_output=final_text,
                    proposals=[asdict(p) if hasattr(p, "__dataclass_fields__") else vars(p) for p in proposals]
                )
                supervisor_verdict = briefing.director_verdict
                supervisor_approved = briefing.verification.is_approved
                evidence_score = briefing.verification.evidence_score
            except Exception as sup_exc:
                supervisor_verdict = f"Aviso de supervisão: {sup_exc}"

        total_time = (time.perf_counter() - t0) * 1000

        return MoAExecutionResponse(
            prompt=task,
            task_type="Mixture-of-Agents Tier-4 Extreme Concatenated Consensus (Supervised by Diretor Geral)",
            final_output=final_text,
            proposals=list(proposals),
            verifier=verifier_result,
            supervisor_verdict=supervisor_verdict,
            supervisor_approved=supervisor_approved,
            evidence_score=evidence_score,
            total_time_ms=total_time
        )

    async def audit_all_engines(self) -> dict[str, Any]:
        """Audita a autenticação em tempo real de TODOS os motores integrados do ecossistema."""
        import time
        prompt = "Responda apenas com a palavra: OK"

        async def _call_pplx_task():
            from perplexity_computer_client import PerplexityComputerClient
            client = PerplexityComputerClient()
            loop = asyncio.get_event_loop()
            t_res = await loop.run_in_executor(None, client.execute_task, "Diga apenas: OK", "light")
            return AgentResult("Perplexity-Computer", t_res.model or "glm-5.3", "Perplexity MCP Node", t_res.text, t_res.latency_ms, t_res.success, t_res.error)

        engines = [
            ("Perplexity Computer (OAuth MCP)", "Perplexity AI Edge", _call_pplx_task),
            ("Claude 3 Opus (:8123)", "Anthropic / ClickUp Brain", lambda: self.call_clickup_brain("clickup-brain-opus", prompt, system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Claude 3.5 Sonnet (:8123)", "Anthropic / ClickUp Brain", lambda: self.call_clickup_brain("clickup-brain-sonnet", prompt, system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("GPT-4o Enterprise (:8123)", "OpenAI / ClickUp Brain", lambda: self.call_clickup_brain("clickup-brain-gpt-4o", prompt, system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Google Gemini 3.1 Pro / Flash", "Google AI Pro 12x Pool", lambda: self.call_gemini(model="gemini-3-flash-preview", prompt=prompt, system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("DeepSeek-R1 Distill 32B", "Cloudflare Workers AI Edge", lambda: self.call_deepseek_r1(prompt=prompt, system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Alibaba Qwen 3.8 27B", "Groq LPUs Sub-500ms", lambda: self.call_groq(prompt=prompt, model="qwen/qwen3.8-27b", system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Mistral Codestral 2501", "Mistral AI Code Engine", lambda: self.call_mistral(prompt=prompt, model="codestral-latest", system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("xAI Grok 4.5", "OpenRouter Gateway Pool", lambda: self.call_grok(prompt=prompt, system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Alibaba ModelScope SOTA", "ModelScope / Chinese Vault", lambda: self.call_modelscope(prompt=prompt, model="qwen-2.5-coder-32b", system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Kaggle AI SOTA Fleet", "Kaggle 4 Contas ($40/dia Pool)", lambda: self.call_kaggle_benchmarks_model(prompt=prompt, model="meta/llama-3.1-405b", system=SYSTEM_PHD_SOTA_ARQUITETO)),
            ("Tavily AI Search", "Web Evidence Grounding", lambda: self.call_web_grounding("Python 3.12")),
        ]

        async def _audit_single(label, prov, caller):
            t0 = time.perf_counter()
            try:
                res = await caller()
                dt = (time.perf_counter() - t0) * 1000
                return label, {
                    "provider": prov,
                    "success": res.success,
                    "latency_ms": dt,
                    "model": res.model,
                    "content": res.content.strip().replace("\n", " ")[:60] if res.success else "",
                    "error": res.error if not res.success else None
                }
            except Exception as e:
                return label, {
                    "provider": prov,
                    "success": False,
                    "latency_ms": (time.perf_counter() - t0) * 1000,
                    "model": "unknown",
                    "content": "",
                    "error": str(e)
                }

        audit_tasks = [_audit_single(label, prov, caller) for label, prov, caller in engines]
        audit_results = await asyncio.gather(*audit_tasks)
        return dict(audit_results)


async def interactive_chat():
    """Modo Chat Interativo Multi-Turn com IAs Chinesas, Grok, OpenRouter, Claude e MoA."""
    orchestrator = AgentesPowerOrchestrator()
    print("=" * 70)
    print("⚡ AGENTES POWER - CHAT SOBERANO MULTI-ENGINE (2026 SOTA)")
    print("   Selecione o motor de IA para a sessão de chat:")
    print("   [1] 🇨🇳 IAs Chinesas (DeepSeek-R1 32B CoT / Alibaba Qwen 3.8 / Coder)")
    print("   [2] ⚡ xAI Grok (Grok 4.5 / 4.7 Frontier Elon Musk)")
    print("   [3] 🌐 OpenRouter Universal Gateway (Auto-Router / GPT-4o / Free Tier)")
    print("   [4] 🧠 ClickUp Brain (Claude 3 Opus / Claude 3.7 Sonnet :8123)")
    print("   [5] 💎 Google Gemini (Gemini 3.8 Flash / 3.1 Pro Preview)")
    print("   [6] 🌪️ MoA Consensus Mesh (Pipeline Concatenado de Todos os Agentes)")
    print("   [7] 🏆 Kaggle Benchmarks SOTA Fleet (Gemini 3.8 Flash / GPT-4o / Claude 3.5 Sonnet / Grok 4.5)")
    print("   [8] 🐉 Alibaba ModelScope (Qwen 2.5 Coder 32B / DeepSeek-V3 / Hub :8124)")
    print("   [9] 👑 Diretor Geral Supremo (Code Review, Auditoria L9 & Comitê Especializado)")
    print("   Digite 'sair', 'exit' ou Ctrl+C para encerrar.")
    print("=" * 70)

    engine_choice = "1"
    try:
        raw_choice = (await asyncio.to_thread(input, "Escolha o motor [1-9, padrão 1]: ")).strip()
        if raw_choice in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
            engine_choice = raw_choice
    except (EOFError, KeyboardInterrupt):
        print("\nEncerrando...")
        await orchestrator.close()
        return

    engine_names = {
        "1": "🇨🇳 DeepSeek-R1 / Qwen (IAs Chinesas)",
        "2": "⚡ xAI Grok 4.5 (Elon Musk)",
        "3": "🌐 OpenRouter Universal Gateway",
        "4": "🧠 Claude 3 Opus (ClickUp Brain)",
        "5": "💎 Google Gemini (Gemini 3.8 Flash / 3.1 Pro)",
        "6": "🌪️ MoA Concatenated Consensus Mesh",
        "7": "🏆 Kaggle Benchmarks SOTA Fleet",
        "8": "🐉 Alibaba ModelScope SOTA Fleet",
        "9": "👑 Diretor Geral Supremo (Code Review L9)"
    }
    print(f"\n🚀 [Chat Conectado]: {engine_names[engine_choice]}")
    print("Digite sua mensagem e pressione ENTER:\n")

    try:
        while True:
            try:
                user_msg = (await asyncio.to_thread(input, "Você > ")).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nAté logo!")
                break

            if not user_msg:
                continue
            if user_msg.lower() in ("sair", "exit", "quit", "q"):
                print("Sessão finalizada com sucesso.")
                break

            print(f"\n⏳ Processando resposta ({engine_names[engine_choice]})...")

            if engine_choice == "1":
                # DeepSeek-R1 ou Qwen
                res = await orchestrator.call_deepseek_r1(prompt=user_msg)
                if not res.success:
                    res = await orchestrator.call_groq(prompt=user_msg, model="qwen/qwen3.8-27b")
            elif engine_choice == "2":
                # xAI Grok
                res = await orchestrator.call_grok(prompt=user_msg, model="x-ai/grok-4.5")
            elif engine_choice == "3":
                # OpenRouter Universal
                res = await orchestrator.call_openrouter(prompt=user_msg, model="openrouter/auto")
            elif engine_choice == "4":
                # ClickUp Brain Claude Opus
                res = await orchestrator.call_clickup_brain(model_alias="clickup-brain-opus", prompt=user_msg)
            elif engine_choice == "5":
                # Google Gemini
                res = await orchestrator.call_gemini(model="gemini-2.5-pro", prompt=user_msg)
            elif engine_choice == "6":
                # MoA Pipeline
                moa_res = await orchestrator.run_pipeline(
                    task=user_msg,
                    system_phd="Você é o Arquiteto Staff PhD do ecossistema Agentes Power."
                )
                res = AgentResult("MoA-Mesh", "mixture-of-agents", "Consensus", moa_res.final_output, moa_res.total_time_ms, True)
            elif engine_choice == "7":
                # Kaggle Benchmarks SOTA Fleet
                res = await orchestrator.call_kaggle_benchmarks_model(prompt=user_msg, model="gemini-2.5-pro")
            elif engine_choice == "8":
                # Alibaba ModelScope SOTA Fleet
                res = await orchestrator.call_modelscope(prompt=user_msg, model="qwen-2.5-coder-32b")
            elif engine_choice == "9":
                # Diretor Geral Supremo
                from src.diretor_geral import DiretorGeralSupervisor
                supervisor = DiretorGeralSupervisor()
                briefing = await supervisor.oversee_hierarchical_mission(objective=user_msg)
                res = AgentResult(
                    agent_name="Diretor-Geral-Supremo",
                    model="Claude-3-Opus-L9",
                    role="Supervisor Supremo",
                    content=briefing.synthesized_resolution,
                    latency_ms=briefing.total_elapsed_ms,
                    success=briefing.verification.is_approved
                )
            else:
                res = await orchestrator.call_deepseek_r1(prompt=user_msg)

            print(f"\n[{res.agent_name} | {res.latency_ms:.1f}ms]:")
            print("-" * 65)
            print(res.content if res.success else f"❌ Erro: {res.error}")
            print("-" * 65 + "\n")

    finally:
        await orchestrator.close()


async def main():
    if len(sys.argv) < 2:
        print("⚡ Uso: agentes_power \"<pergunta>\" [opções]")
        print("   Auditoria e Diagnóstico:")
        print("     agentes_power --audit                -> Audita em tempo real a autenticação de TODOS os motores")
        print("   Tiers Concatenados:")
        print("     agentes_power \"<texto>\" --tier1      -> /agentes1 (Raciocínio Profundo, Provas Formais & CoT)")
        print("     agentes_power \"<texto>\" --tier2      -> /agentes2 (Engenharia de Código & LPU Ultra-Fast)")
        print("     agentes_power \"<texto>\" --tier3      -> /agentes3 (Alibaba ModelScope Fleet & Grounding Web)")
        print("   Modos Diretos & Concatenados:")
        print("     agentes_power chat                   -> Inicia chat interativo terminal com todos os motores")
        print("     agentes_power \"<texto>\"              -> MoA Concatenado Supremo de Todos os Motores (Supervisionado pelo Diretor Geral)")
        print("     agentes_power \"<texto>\" --kaggle     -> Invocação Kaggle AI SOTA Fleet ($30-$40/dia Pool)")
        print("     agentes_power \"<texto>\" --grok       -> Invocação direta xAI Grok 4.5 (Elon Musk Frontier)")
        print("     agentes_power \"<texto>\" --chinese    -> Invocação direta IAs Chinesas (DeepSeek-R1 / Qwen)")
        print("     agentes_power \"<texto>\" --openrouter -> Invocação direta OpenRouter Universal Gateway")
        print("     agentes_power \"<texto>\" --opus       -> Invocação direta Claude 3 Opus (ClickUp Brain :8123)")
        print("     agentes_power \"<texto>\" --sonnet     -> Invocação direta Claude 3.5 Sonnet (ClickUp Brain :8123)")
        print("     agentes_power \"<texto>\" --gpt        -> Invocação direta GPT-4o Enterprise (ClickUp Brain :8123)")
        print("     agentes_power \"<texto>\" --gemini     -> Invocação direta Google Gemini 3.1 Pro / Flash")
        print("     agentes_power \"<texto>\" --qwen       -> Invocação direta Alibaba Qwen 3.8 / 2.5 Coder (Groq)")
        print("     agentes_power \"<texto>\" --codestral  -> Invocação direta Mistral Codestral 2501 (Code Engine)")
        print("     agentes_power \"<texto>\" --modelscope -> Invocação direta Alibaba ModelScope SOTA Fleet")
        print("     agentes_power \"<texto>\" --diretor    -> Invocação Diretor Geral Supremo (Code Review & Auditoria L9)")
        print("     agentes_power \"<texto>\" --web        -> MoA Concatenado com Grounding Web (Tavily + Perplexity)")
        sys.exit(1)

    first_arg = sys.argv[1].lower()
    if first_arg in ("audit", "--audit", "check", "--check", "verify", "--verify"):
        orch = AgentesPowerOrchestrator(timeout=15.0)
        try:
            print("=" * 80)
            print("💎 AUDITORIA GERAL DE AUTENTICAÇÃO — AGENTES POWER SOVEREIGN FLEET")
            print("=" * 80)
            res = await orch.audit_all_engines()
            for label, data in res.items():
                status = "✅ 200 OK" if data["success"] else "❌ FALHA"
                lat = f"{data['latency_ms']:.1f}ms"
                prov = data.get("provider", "")
                err = f" | Erro: {data['error'][:40]}" if not data["success"] else ""
                print(f"  • {label:32} [{prov:26}] | {status:9} | {lat:8} {err}")
            print("=" * 80)
        finally:
            await orch.close()
        return

    if first_arg in ("chat", "--chat", "-c"):
        await interactive_chat()
        return

    task_input = sys.argv[1]
    with_web = "--web" in sys.argv
    use_tier1 = "--tier1" in sys.argv or "-t1" in sys.argv or "--agentes1" in sys.argv
    use_tier2 = "--tier2" in sys.argv or "-t2" in sys.argv or "--agentes2" in sys.argv
    use_tier3 = "--tier3" in sys.argv or "-t3" in sys.argv or "--agentes3" in sys.argv
    use_gemini = "--gemini" in sys.argv or "--argon" in sys.argv or "--google" in sys.argv
    use_qwen = "--qwen" in sys.argv
    use_grok = "--grok" in sys.argv
    use_chinese = "--chinese" in sys.argv or "--deepseek" in sys.argv
    use_openrouter = "--openrouter" in sys.argv
    use_opus = "--opus" in sys.argv or "--claude-opus" in sys.argv
    use_sonnet = "--sonnet" in sys.argv or "--claude-sonnet" in sys.argv
    use_gpt = "--gpt" in sys.argv or "--gpt-4o" in sys.argv
    use_kbench = "--kbench" in sys.argv or "--kaggle" in sys.argv or "--kaggle-ai" in sys.argv
    use_modelscope = "--modelscope" in sys.argv
    use_codestral = "--codestral" in sys.argv or "--mistral" in sys.argv
    use_diretor = "--diretor" in sys.argv or "--diretor-geral" in sys.argv or "--review" in sys.argv or "--supervisor" in sys.argv

    orchestrator = AgentesPowerOrchestrator()
    try:
        if use_tier1:
            print("🧠 [Agentes Power] Despachando para Tier 1 (Raciocínio Profundo & CoT)...")
            from src.agentes_tier1 import AgentesTier1
            t1 = AgentesTier1()
            res_t1 = await t1.run(task_input)
            print(f"\n✅ Concluído em {res_t1.get('latency_ms')}ms (Motor: {res_t1.get('model')})\n")
            print(res_t1.get('content') or res_t1.get('error'))
            return

        if use_tier2:
            print("⚡ [Agentes Power] Despachando para Tier 2 (Engenharia de Código & LPU Ultra-Fast)...")
            from src.agentes_tier2 import AgentesTier2
            t2 = AgentesTier2()
            res_t2 = await t2.run(task_input)
            print(f"\n✅ Concluído em {res_t2.get('latency_ms')}ms (Motor: {res_t2.get('model')})\n")
            print(res_t2.get('content') or res_t2.get('error'))
            return

        if use_tier3:
            print("🌐 [Agentes Power] Despachando para Tier 3 (ModelScope Fleet & Grounding Web)...")
            from src.agentes_tier3 import AgentesTier3
            t3 = AgentesTier3()
            res_t3 = await t3.run(task_input)
            print(f"\n✅ Concluído em {res_t3.get('latency_ms')}ms (Motor: {res_t3.get('model') or res_t3.get('provider')})\n")
            print(res_t3.get('content') or res_t3.get('answer') or res_t3.get('error'))
            return

        if use_grok:
            print("🚀 [Agentes Power] Invocando xAI Grok 4.5 (Elon Musk Frontier SOTA)...")
            res = await orchestrator.call_grok(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO,
                model="x-ai/grok-4.5"
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_chinese:
            print("🚀 [Agentes Power] Invocando IAs Chinesas (DeepSeek-R1 CoT / Qwen 3.8)...")
            res = await orchestrator.call_deepseek_r1(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO
            )
            if not res.success:
                print(f"⚠️ DeepSeek Cloudflare ({res.error}), ativando failover Qwen Groq...")
                res = await orchestrator.call_groq(prompt=task_input, model="qwen/qwen3.8-27b", system=SYSTEM_PHD_SOTA_ARQUITETO)
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_openrouter:
            print("🚀 [Agentes Power] Invocando OpenRouter Universal Gateway...")
            res = await orchestrator.call_openrouter(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO,
                model="openrouter/auto"
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_opus:
            print("🚀 [Agentes Power] Invocando Claude 3 Opus (ClickUp Brain Sovereign :8123)...")
            res = await orchestrator.call_clickup_brain(
                model_alias="clickup-brain-opus",
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_sonnet:
            print("🚀 [Agentes Power] Invocando Claude 3.5 Sonnet (ClickUp Brain Sovereign :8123)...")
            res = await orchestrator.call_clickup_brain(
                model_alias="clickup-brain-sonnet",
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_gpt:
            print("🚀 [Agentes Power] Invocando GPT-4o Enterprise (ClickUp Brain Sovereign :8123)...")
            res = await orchestrator.call_clickup_brain(
                model_alias="clickup-brain-gpt-4o",
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_gemini:
            print("🚀 [Agentes Power] Invocando Google Gemini 3.1 Pro / Flash direto...")
            res = await orchestrator.call_gemini(
                model="gemini-3.1-pro-preview",
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_qwen:
            print("🚀 [Agentes Power] Invocando Alibaba Qwen 3.8 27B (Groq LPUs Sub-500ms)...")
            res = await orchestrator.call_groq(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO,
                model="qwen/qwen3.8-27b"
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_codestral:
            print("🚀 [Agentes Power] Invocando Mistral Codestral 2501 (Code Engine)...")
            res = await orchestrator.call_mistral(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO,
                model="codestral-latest"
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_kbench:
            print("🚀 [Agentes Power] Invocando Kaggle AI SOTA Fleet ($30-$40/dia Pool)...")
            res = await orchestrator.call_kaggle_benchmarks_model(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO,
                model="gemini-2.5-pro"
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_modelscope:
            print("🚀 [Agentes Power] Invocando Alibaba ModelScope SOTA Fleet...")
            res = await orchestrator.call_modelscope(
                prompt=task_input,
                system=SYSTEM_PHD_SOTA_ARQUITETO,
                model="qwen-2.5-coder-32b"
            )
            print(f"\n✅ Concluído em {res.latency_ms:.1f}ms (Sucesso: {res.success})\n")
            print(res.content if res.success else f"Erro: {res.error}")
            return

        if use_diretor:
            print("👑 [Agentes Power] Invocando Diretor Geral Supremo (Auditoria Executiva L9)...")
            from src.diretor_geral import DiretorGeralSupervisor
            supervisor = DiretorGeralSupervisor()
            briefing = await supervisor.oversee_hierarchical_mission(objective=task_input)
            print(f"\n✅ Briefing Executivo Concluído em {briefing.total_elapsed_ms:.1f}ms")
            print(f"   Status Verificação: {'APROVADO' if briefing.verification.is_approved else 'REPROVADO'}")
            print(f"   Score Evidência: {briefing.verification.evidence_score:.2f}")
            print("=" * 70)
            print(briefing.synthesized_resolution)
            print("=" * 70)
            return

        print("🚀 [Agentes Power] Orquestrando Mesh Soberano Concatenado (MoA Tier-4)...")
        print("   • Proposers Paralelos: DeepSeek-R1 (Edge) + Qwen 3.8 (Groq) + Codestral (Mistral) + Gemini 3.1 Pro (Google) + Kaggle AI Fleet + ModelScope (Qwen 2.5)")
        print("   • Grounding em Tempo Real: Tavily AI + Perplexity Pro (Sonar)")
        print("   • Síntese Suprema: Claude 3 Opus / Claude 3.5 Sonnet (ClickUp Brain :8123) + OpenRouter GPT-4o Failover Pool")
        print("   • Supervisão Executiva: Diretor Geral L9 & Evidence-First Gatekeeper")
        res = await orchestrator.run_pipeline(
            task=task_input,
            system_phd=SYSTEM_PHD_SOTA_ARQUITETO,
            include_web_grounding=with_web,
            supervised=True
        )

        print(f"\n🏆 MESH CONCLUÍDO EM {res.total_time_ms:.1f}ms")
        print(f"   • Propostas Ativas Recebidas: {sum(1 for p in res.proposals if p.success)}/{len(res.proposals)}")
        for p in res.proposals:
            status_icon = "✓" if p.success else "✗"
            print(f"     [{status_icon}] {p.agent_name} ({p.model}): {p.latency_ms:.1f}ms")
        print(f"   • Verificador Supremo: {res.verifier.agent_name if res.verifier else 'N/A'}")
        if res.supervisor_verdict:
            print("\n" + "=" * 70)
            print(res.supervisor_verdict.strip())
            print("=" * 70)
        print("\n📜 RESPOSTA CONSOLIDADA DOS AGENTES POWER:")
        print("=" * 70)
        print(res.final_output)
        print("=" * 70)

    finally:
        await orchestrator.close()

# Alias para compatibilidade com kaggle-ai e clientes soberanos
SovereignMoAOrchestrator = AgentesPowerOrchestrator

if __name__ == "__main__":
    asyncio.run(main())

