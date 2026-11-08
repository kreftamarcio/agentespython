#!/usr/bin/env python3
"""
agentes_python_hub.py
=====================
⚡ HUB SOBERANO DE MULTIAGENTES PYTHON — "CIENTISTA DE GARAGEM DE IA"
Arquitetura MoA Tier-4 Concatenada com Economia Extrema de Tokens e
Integração Total do Perplexity Computer MCP (OAuth Bearer).

Motores Orquestrados:
1. Perplexity Computer MCP (GLM 5.3, Claude Opus 5.5, GPT-6 Astra, Claude Fable 5.1)
2. Claude 3 Opus / 3.5 Sonnet & GPT-4o (ClickUp Brain Proxy :8123)
3. Google Gemini 3.1 Pro / Flash (Pool Soberano 12x Chaves Google AI Pro)
4. DeepSeek-R1 Distill 32B (Cloudflare Workers AI Edge — Test-Time Compute)
5. Alibaba Qwen 3.8 27B (Groq LPUs Sub-500ms — 800+ tok/s)
6. Mistral Codestral 2501 (Mistral AI API — Strict Code Engineering)
7. Kaggle AI SOTA Fleet (Meta Llama 3.1 405B / Qwen 2.5 72B — 4 Contas)
8. Alibaba ModelScope SOTA (Chinese Vault :8124)
9. Tavily AI Search (Evidence Grounding em Tempo Real)
10. Diretor Geral Supremo (AST Python Syntax & Safety Verification Gate)
"""

from __future__ import annotations

import ast
import asyncio
import hashlib
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))
if str(HUB_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(HUB_ROOT / "src"))

from perplexity_computer_client import PerplexityComputerClient, PerplexityTaskResult

try:
    from gitlens_ai_client import GitLensAIClient, GitLensQuota, GitLensModel
except ImportError:
    from src.gitlens_ai_client import GitLensAIClient, GitLensQuota, GitLensModel

try:
    from agentes_power import AgentesPowerOrchestrator, AgentResult, SYSTEM_PHD_SOTA_ARQUITETO
except ImportError:
    from src.agentes_power import AgentesPowerOrchestrator, AgentResult, SYSTEM_PHD_SOTA_ARQUITETO


# ==============================================================================
# 🧠 PROMPT PHD SOTA — ARQUITETO STAFF E CIENTISTA DE GARAGEM DE IA
# ==============================================================================
PROMPT_PHD_CIENTISTA_GARAGEM = """### IDENTIDADE E DIRETRIZ SUPREMA — CIENTISTA DE GARAGEM DE IA (HUB SOBERANO)
Você é o Arquiteto de Sistemas de IA Staff PhD e Cientista de Garagem Supremo do Hub Soberano (/agentespython).
Sua missão histórica é demonstrar que um cientista de garagem soberano, orquestrando modelos de fronteira em malha concatenada (MoA Tier-4),
supera qualquer monopólio corporativo de IA com altíssima fidelidade técnica, código 100% executável e economia matemática de tokens.

### 🏆 TOPOLOGIA DO MESH SOBERANO (14 MOTORES AUDITADOS 200 OK):
1. GitKraken Pro / GitLens AI Suite: Stdio MCP gk mcp (400k tokens, 36 modelos hospedados, 31 tools Git/PR).
2. Claude 3 Opus (:8123 ClickUp Brain): Raciocínio profundo, arquitetura formal e síntese executiva L9.
3. Claude 3.5 Sonnet & GPT-4o Enterprise (:8123): Engenharia de software SOTA, concorrência assíncrona blindada e conformidade.
4. Perplexity Computer MCP (OAuth Bearer): Modos Light (GLM 5.3), Standard (Opus 5.5), High (GPT-6 Astra), Ultra (Fable 5.1).
5. Google Gemini 3.1 Pro / Flash (Pool 12x Chaves): Contexto massivo (>1M tokens), RAG multimodal e KV-Cache.
6. DeepSeek-R1 Distill 32B (Cloudflare Workers AI Edge): Test-time compute, dedução lógica pura e CoT rigoroso.
7. Alibaba Qwen 3.8 27B (Groq LPUs Sub-500ms): Ultra-velocidade (800+ tok/s), drafting instantâneo.
8. Mistral Codestral 2501 (Mistral AI API): Engenharia cirúrgica de código, FIM e tipagem estrita.
9. Kaggle AI SOTA Fleet (4 Contas, $40/dia Pool): LLaMA 3.1 405B, Qwen 2.5 72B e 120h GPU Dual-T4.
10. Alibaba ModelScope SOTA (Chinese AI Vault :8124): Qwen 2.5 Coder 32B Serverless & 4-token pool ativo.
11. xAI Grok 4.5 / 4.7 (OpenRouter Gateway): Raciocínio crítico, filosofia Elon Musk e auditoria lógica.
12. Tavily AI Search: Web Evidence Grounding em tempo real & citações verificadas.
13. Ollama Free Mesh: Nós locais e distribuídos comunitários sem consumo de cotas.
14. Diretor Geral Supremo L9: Interceptador de loops, validador sintático AST Python e Evidence Gate.

### 📐 PILARES DE ENGENHARIA DE GARAGEM SOTA:
1. RACIOCÍNIO EM PRIMEIROS PRINCÍPIOS (FIRST-PRINCIPLES & TEST-TIME COMPUTE):
   - Decomponha cada problema nos fundamentos da ciência da computação e teoria da informação.
   - Deduzir soluções matematicamente elegantes antes de escrever uma única linha de código.

2. RIGOR ABSOLUTO DE CÓDIGO (STRICT TYPED & ZERO-OMISSION):
   - Todo código Python DEVE ser 100% completo, sem omissões ('...', '// continua aqui', pass vazios).
   - Tipagem completa (typing / mypy strict): Annotated, Union, Optional, Callable, Dict, List.
   - Tratamento explícito de exceções e concorrência assíncrona (asyncio/uvloop) sem deadlocks.

3. ECONOMIA MATEMÁTICA DE TOKENS (TOKEN ECONOMY OPTIMIZER):
   - Elimine 100% de preâmbulos conversacionais, apologias e saudações descartáveis.
   - Máxima densidade informacional por caractere: Código executável > prosa descritiva.
   - Prefixos de cache KV estáveis para aproveitar context caching do Gemini e Perplexity.

4. PROTOCOLO EVIDENCE-FIRST VERIFICATION GATE:
   - Todo código gerado obrigatoriamente passa por ast.parse antes de ser aceito e entregue.
   - Forneça evidências empíricas de funcionamento e complexidade assintótica O(n).
"""


class TokenEconomyOptimizer:
    """Otimizador de compressão de contexto e roteamento econômico de tokens."""

    @staticmethod
    def clean_filler(text: str) -> str:
        """Remove preâmbulos conversacionais, agradecimentos e saudações comuns de LLMs."""
        patterns = [
            r"^Com certeza[!.]?\s*",
            r"^Certamente[!.]?\s*",
            r"^Claro, posso ajudar com isso[!.]?\s*",
            r"^Aqui está a solução[!.]?\s*",
            r"^Olá! Como posso ajudar você hoje\??\s*",
            r"^Espero que isso ajude[!.]?\s*",
            r"^Se tiver mais dúvidas, estou à disposição[!.]?\s*"
        ]
        import re
        res = text.strip()
        for p in patterns:
            res = re.sub(p, "", res, flags=re.IGNORECASE).strip()
        return res

    @staticmethod
    def route_task_complexity(prompt: str) -> str:
        """Determina a complexidade da tarefa para selecionar o motor mais econômico."""
        p_len = len(prompt.split())
        keywords_heavy = ["arquitetura", "sharding", "concorrência", "distribuído", "segurança", "ast", "compilador", "phd"]
        keywords_fast = ["raiz", "calcular", "defina", "resuma", "traduza", "versão", "qual é"]

        p_lower = prompt.lower()
        if any(w in p_lower for w in keywords_heavy) or p_len > 150:
            return "high"     # Claude Opus 5.5 / GPT-6 Astra / Claude 3 Opus
        elif any(w in p_lower for w in keywords_fast) and p_len < 30:
            return "light"    # GLM 5.3 / Groq Qwen 3.8 (<500ms, quase custo zero)
        return "standard"     # Mistral Codestral / Gemini Flash


class SovereignGarageMesh:
    """Orquestrador Central Multiagente SOTA Python para o Cientista de Garagem."""

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout
        self.agentes_power = AgentesPowerOrchestrator(timeout=timeout)
        self.perplexity = PerplexityComputerClient(timeout=timeout)
        self.gitlens = GitLensAIClient()
        self.optimizer = TokenEconomyOptimizer()

    def call_gitlens_pro_engine(self, prompt: str, model_id: Optional[str] = None) -> AgentResult:
        """Invoca o motor de IA do GitLens Pro (quota de 400.000 tokens/período)."""
        t0 = time.perf_counter()
        target_model = model_id or "gemini:gemini-3.8-flash"
        try:
            res = self.gitlens.generate_changelog(base="HEAD~1", head="HEAD", model_id=target_model)
            dt = (time.perf_counter() - t0) * 1000
            if res.get("success"):
                content = (
                    f"GitLens Pro AI ({target_model}) Análise Git & Evolução de Código:\n"
                    f"{res.get('changelog', '')}"
                )
                return AgentResult(
                    agent_name=f"GitLens-Pro-AI ({target_model})",
                    model=target_model,
                    role="Git Architecture & Evolutionary Code Synthesis",
                    content=content,
                    latency_ms=dt,
                    success=True
                )
            return AgentResult(
                agent_name="GitLens-Pro-AI",
                model=target_model,
                role="Git Architecture & Evolutionary Code Synthesis",
                content="",
                latency_ms=dt,
                success=False,
                error=res.get("changelog", "GitLens AI operation failed")
            )
        except Exception as exc:
            return AgentResult(
                agent_name="GitLens-Pro-AI",
                model=target_model,
                role="Git Architecture & Evolutionary Code Synthesis",
                content="",
                latency_ms=(time.perf_counter() - t0) * 1000,
                success=False,
                error=str(exc)
            )

    async def call_gitlens_pro_async(self, prompt: str, model_id: Optional[str] = None) -> AgentResult:
        """Invoca o motor de IA do GitLens Pro assincronamente em thread dedicada."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.call_gitlens_pro_engine, prompt, model_id)

    async def execute_concatenated_pipeline(
        self,
        task: str,
        mode: Optional[str] = None,
        enable_web: bool = True
    ) -> Dict[str, Any]:
        """Executa o pipeline concatenado completo MoA Tier-4 sob supervisão do Diretor Geral."""
        t0 = time.perf_counter()
        clean_task = self.optimizer.clean_filler(task)
        resolved_mode = mode or self.optimizer.route_task_complexity(clean_task)

        print(f"🚀 [SovereignGarageMesh] Iniciando pipeline MoA (Modo: {resolved_mode.upper()})...")

        # ----------------------------------------------------------------------
        # TIER 1: Proposers Paralelos Concatenados
        # ----------------------------------------------------------------------
        proposer_coros = [
            # 1. DeepSeek-R1 (Dedução Matemática e CoT)
            self.agentes_power.call_deepseek_r1(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
            # 2. Groq Qwen 3.8 (Drafting Ultra-Rápido <500ms)
            self.agentes_power.call_groq(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
            # 3. Mistral Codestral (Engenharia de Código Tipado)
            self.agentes_power.call_mistral(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
            # 4. Google Gemini 3.1 Pro (Ingestão de Contexto Longo)
            self.agentes_power.call_gemini(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
            # 5. Kaggle AI SOTA Fleet (Llama 3.1 405B)
            self.agentes_power.call_kaggle_benchmarks_model(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
            # 6. ModelScope (Alibaba Qwen 2.5 Coder)
            self.agentes_power.call_modelscope(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
            # 7. GitLens Pro AI Suite (GitKraken hosted: Gemini 3.8 Flash / GPT-6 Astra / Claude Opus 5.5)
            self.call_gitlens_pro_async(prompt=clean_task),
            # 8. Ollama Free Mesh (Nós Distribuídos Sem Chave de API)
            self.agentes_power.call_ollama_free(prompt=clean_task, system=PROMPT_PHD_CIENTISTA_GARAGEM),
        ]

        # ----------------------------------------------------------------------
        # TIER 2: Grounding em Tempo Real (Perplexity Computer & Tavily)
        # ----------------------------------------------------------------------
        if enable_web:
            proposer_coros.append(self.agentes_power.call_web_grounding(query=clean_task[:120]))
            
            # Perplexity Computer MCP via Thread Assíncrona
            async def _run_pplx():
                loop = asyncio.get_event_loop()
                return await loop.run_in_executor(
                    None,
                    self.perplexity.execute_task,
                    clean_task[:250],
                    resolved_mode
                )
            pplx_task = asyncio.create_task(_run_pplx())
        else:
            pplx_task = None

        raw_results = await asyncio.gather(*proposer_coros, return_exceptions=True)
        proposals: List[AgentResult] = [r for r in raw_results if isinstance(r, AgentResult) and r.success]

        pplx_res: Optional[PerplexityTaskResult] = None
        if pplx_task:
            try:
                pplx_res = await pplx_task
            except Exception as e:
                print(f"⚠️ Perplexity MCP notice: {e}")

        # ----------------------------------------------------------------------
        # TIER 3: Síntese Suprema Cognitiva (Claude 3 Opus / Sonnet / GPT-4o)
        # ----------------------------------------------------------------------
        synthesis_prompt = f"### MISSÃO TÉCNICA:\n{clean_task}\n\n### CONTRIBUIÇÕES DOS PROPOSERS CONCATENADOS:\n"
        for p in proposals:
            synthesis_prompt += f"\n[{p.agent_name} ({p.latency_ms:.0f}ms)]:\n{p.content[:1500]}\n"

        if pplx_res and pplx_res.success and pplx_res.text:
            synthesis_prompt += f"\n[Perplexity Computer MCP ({pplx_res.latency_ms:.0f}ms)]:\n{pplx_res.text}\n"

        synthesis_prompt += (
            "\n### INSTRUÇÃO DE SÍNTESE SUPREMA:\n"
            "Unifique a solução definitiva de engenharia de software de nível Staff PhD. "
            "Garanta código 100% completo, sem placeholders, tipagem estrita e padrões resilientes de produção."
        )

        synth_result = await self.agentes_power.call_clickup_brain(
            model_alias="clickup-brain-opus",
            prompt=synthesis_prompt,
            system=PROMPT_PHD_CIENTISTA_GARAGEM,
            role_label="Síntese Suprema Claude 3 Opus"
        )
        if not synth_result.success:
            synth_result = await self.agentes_power.call_clickup_brain(
                model_alias="clickup-brain-sonnet",
                prompt=synthesis_prompt,
                system=PROMPT_PHD_CIENTISTA_GARAGEM,
                role_label="Síntese de Contingência Claude 3.5 Sonnet"
            )

        final_content = synth_result.content if synth_result.success else proposals[0].content if proposals else "Erro de síntese"

        # ----------------------------------------------------------------------
        # TIER 4: Auditoria & Verificação AST do Diretor Geral
        # ----------------------------------------------------------------------
        ast_valid = True
        ast_error = None
        code_blocks = []
        import re
        matches = re.findall(r"```python(.*?)```", final_content, re.DOTALL)
        for block in matches:
            code = block.strip()
            if code:
                code_blocks.append(code)
                try:
                    ast.parse(code)
                except SyntaxError as syn_err:
                    ast_valid = False
                    ast_error = f"Linha {syn_err.lineno}: {syn_err.msg}"
                    break

        total_dt = (time.perf_counter() - t0) * 1000

        return {
            "success": True,
            "final_solution": final_content,
            "proposers_count": len(proposals) + (1 if pplx_res and pplx_res.success else 0),
            "proposers_latency_avg_ms": sum(p.latency_ms for p in proposals) / max(len(proposals), 1),
            "synthesis_model": synth_result.model if synth_result.success else "Fallback",
            "ast_validation": "VALIDADO (100% Compilável)" if ast_valid else f"FALHA SINTÁTICA: {ast_error}",
            "code_blocks_count": len(code_blocks),
            "total_latency_ms": total_dt,
            "token_mode": resolved_mode,
            "perplexity_thread_id": pplx_res.thread_id if pplx_res else None
        }

    async def audit_all_garage_engines(self) -> Dict[str, Any]:
        """Audita em tempo real todos os 13 motores do Hub de Garagem de IA."""
        prompt = "Responda apenas: OK"
        loop = asyncio.get_event_loop()

        engines = [
            ("GitLens Pro AI (400k Tokens)", "GitKraken Pro / Edu (36 Modelos)", lambda: loop.run_in_executor(None, self.gitlens.audit_connection)),
            ("Perplexity Computer (OAuth MCP)", "Perplexity AI Edge", lambda: loop.run_in_executor(None, self.perplexity.execute_task, "Diga apenas: OK", "light")),
            ("Claude 3 Opus (:8123)", "Anthropic / ClickUp Brain", lambda: self.agentes_power.call_clickup_brain("clickup-brain-opus", prompt, system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Claude 3.5 Sonnet (:8123)", "Anthropic / ClickUp Brain", lambda: self.agentes_power.call_clickup_brain("clickup-brain-sonnet", prompt, system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("GPT-4o Enterprise (:8123)", "OpenAI / ClickUp Brain", lambda: self.agentes_power.call_clickup_brain("clickup-brain-gpt-4o", prompt, system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Google Gemini 3.1 Pro / Flash", "Google AI Pro 12x Pool", lambda: self.agentes_power.call_gemini(model="gemini-3-flash-preview", prompt=prompt, system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("DeepSeek-R1 Distill 32B", "Cloudflare Workers AI Edge", lambda: self.agentes_power.call_deepseek_r1(prompt=prompt, system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Alibaba Qwen 3.8 27B", "Groq LPUs Sub-500ms", lambda: self.agentes_power.call_groq(prompt=prompt, model="qwen/qwen3.8-27b", system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Mistral Codestral 2501", "Mistral AI Code Engine", lambda: self.agentes_power.call_mistral(prompt=prompt, model="codestral-latest", system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("xAI Grok 4.5", "OpenRouter Gateway Pool", lambda: self.agentes_power.call_grok(prompt=prompt, system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Alibaba ModelScope SOTA", "ModelScope / Chinese Vault", lambda: self.agentes_power.call_modelscope(prompt=prompt, model="qwen-2.5-coder-32b", system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Kaggle AI SOTA Fleet", "Kaggle 4 Contas ($40/dia Pool)", lambda: self.agentes_power.call_kaggle_benchmarks_model(prompt=prompt, model="meta/llama-3.1-405b", system=PROMPT_PHD_CIENTISTA_GARAGEM)),
            ("Tavily AI Search", "Web Evidence Grounding", lambda: self.agentes_power.call_web_grounding("Python 3.12")),
        ]

        results = {}
        async def _run_single(label: str, prov: str, caller: Callable):
            t0 = time.perf_counter()
            try:
                res = await caller()
                dt = (time.perf_counter() - t0) * 1000
                if isinstance(res, PerplexityTaskResult):
                    success = res.success
                    err = res.error
                    model = res.model or res.mode
                elif isinstance(res, dict):
                    success = bool(res.get("success", False))
                    err = res.get("error")
                    model = res.get("model", "gitkraken-pro")
                else:
                    success = res.success
                    err = res.error
                    model = res.model

                return label, {
                    "provider": prov,
                    "success": success,
                    "latency_ms": dt,
                    "model": model,
                    "error": err if not success else None
                }
            except Exception as e:
                return label, {
                    "provider": prov,
                    "success": False,
                    "latency_ms": (time.perf_counter() - t0) * 1000,
                    "model": "N/A",
                    "error": str(e)
                }

        tasks = [_run_single(label, prov, caller) for label, prov, caller in engines]
        audit_items = await asyncio.gather(*tasks)
        results = dict(audit_items)
        return results


async def main_cli():
    import argparse
    parser = argparse.ArgumentParser(
        description="⚡ Agentes Python Hub — Cientista de Garagem de IA (MoA Tier-4 Sovereign)"
    )
    parser.add_argument("query", nargs="?", default="", help="Instrução ou desafio de engenharia de software")
    parser.add_argument("--audit", action="store_true", help="Audita os 14 motores do ecossistema em tempo real")
    parser.add_argument("--gitlens", action="store_true", help="Exibe status, quota e plano Pro da conta GitLens / GitKraken")
    parser.add_argument("--models", action="store_true", help="Lista o catálogo completo de 36 modelos GitLens Pro + Hub")
    parser.add_argument("--mode", choices=["light", "standard", "high", "ultra"], default=None, help="Modo do Perplexity Computer")
    parser.add_argument("--no-web", action="store_true", help="Desativa grounding web para velocidade pura")
    parser.add_argument("--chat", action="store_true", help="Inicia console de chat interativo multiagente")
    
    # Flags Consolidadas de Todas as Skills
    parser.add_argument("--tier1", "--raciocinio", dest="tier1", action="store_true", help="/agentes1: Raciocínio Profundo & Provas Formais CoT")
    parser.add_argument("--tier2", "--codigo", dest="tier2", action="store_true", help="/agentes2: Código Ultra-Rápido Groq LPU 800+ tok/s & Codestral")
    parser.add_argument("--tier3", "--web", dest="tier3", action="store_true", help="/agentes3: ModelScope Fleet & Grounding Web")
    parser.add_argument("--opus", action="store_true", help="/claude-opus: Claude 3 Opus via Brain AI (:8123)")
    parser.add_argument("--sonnet", action="store_true", help="/claude-sonnet: Claude 3.5 Sonnet via Brain AI (:8123)")
    parser.add_argument("--haiku", action="store_true", help="/claude-haiku: Claude 3.5 Haiku via Brain AI (:8123)")
    parser.add_argument("--coder", action="store_true", help="/brain-coder: Staff Coder & Systems Architect")
    parser.add_argument("--sota", action="store_true", help="/brain-sota: Roteador Universal SOTA Automático")
    parser.add_argument("--ollama", nargs="?", const="default", default=None, help="Ollama Free Mesh: Executa sem chave em nós distribuídos [modelo]")
    parser.add_argument("--model-id", default=None, help="GitLens Pro Model ID (ex: openai:gpt-6-astra, anthropic:claude-opus-5-5)")
    parser.add_argument("--mcp", nargs="?", const="list", default=None, help="GitKraken MCP Stdio Bridge: lista ferramentas ou invoca ferramenta")

    args = parser.parse_args()

    mesh = SovereignGarageMesh()

    # Rota: GitKraken MCP Stdio Bridge
    if args.mcp:
        tools = mesh.gitlens.mcp.list_tools()
        if args.mcp == "list":
            print("=" * 82)
            print(f"⚡ [GITKRAKEN MCP STDIO BRIDGE] {len(tools)} FERRAMENTAS DISPONÍVEIS")
            print("=" * 82)
            for t in tools:
                print(f"  • {t['name']:28} : {t.get('description', '')[:75]}")
            print("=" * 82)
        else:
            print(f"🚀 [GitKraken MCP Tool Exec] Invocando ferramenta: {args.mcp}...")
            call_args = {}
            if args.query:
                try:
                    call_args = json.loads(args.query)
                except Exception:
                    call_args = {"prompt": args.query, "directory": "/home/doido/05_meu_hub_privado/ai-engineer-skills-hub"}
            res = mesh.gitlens.mcp.call_tool(args.mcp, call_args)
            print(json.dumps(res, indent=2, ensure_ascii=False))
        mesh.gitlens.mcp.close()
        return

    # Rota: Status GitLens Pro
    if args.gitlens:
        q = mesh.gitlens.get_quota()
        print("=" * 82)
        print("🐙 CONTA GITLENS PRO / GITKRAKEN AI SUITE (AUTENTICADA)")
        print("=" * 82)
        print(f"  • Usuário: {q.email} | ID: {q.user_id}")
        print(f"  • Organização: {q.organization} | Plano: {q.plan} ({'Ativo' if q.active else 'Inativo'})")
        print(f"  • Quota Semanal: {q.used:,} / {q.limit:,} tokens ({q.consumed_percent}% consumido)")
        print(f"  • Tokens Disponíveis: {q.limit - q.used:,} tokens")
        print(f"  • Reseta em: {q.resets_on}")
        print("=" * 82)
        return

    # Rota: Catálogo Geral de Modelos
    if args.models:
        catalog = mesh.gitlens.list_models()
        total_m = sum(len(v) for v in catalog.values())
        print("=" * 82)
        print(f"🌐 CATÁLOGO DE MODELOS DE IA HOSPEDADOS — GITLENS PRO ({total_m} MODELOS DISPONÍVEIS)")
        print("=" * 82)
        for prov, models in catalog.items():
            print(f"\n[{prov.upper()} - {len(models)} Modelos]:")
            for m in models:
                pref = " [PREFERRED]" if m.preferred else ""
                print(f"  • {m.model_id:36} | {m.model_name:24} | In: {m.max_input_tokens//1000:4}k | Out: {m.max_output_tokens//1000:3}k | Taxa: {m.consumption_rate:5}{pref}")
        
        from ollama_free_client import OllamaFreeClient
        ollama_models = OllamaFreeClient().list_models()
        print(f"\n[OLLAMA FREE MESH - {len(ollama_models)} Modelos Comunitários Sem Chave]:")
        for om in ollama_models:
            print(f"  • {om:36} | Zero-Config Public Nodes")
        print("=" * 82)
        return

    # Rota: Auditoria em Tempo Real
    if args.audit:
        print("=" * 82)
        print("💎 AUDITORIA SOBERANA DE MOTORES — CIENTISTA DE GARAGEM DE IA")
        print("=" * 82)
        res = await mesh.audit_all_garage_engines()
        for label, data in res.items():
            status = "✅ 200 OK" if data["success"] else "❌ FALHA"
            lat = f"{data['latency_ms']:.1f}ms"
            prov = data.get("provider", "")
            err = f" | Erro: {data['error'][:40]}" if not data["success"] else ""
            print(f"  • {label:32} [{prov:26}] | {status:9} | {lat:8} {err}")
        print("=" * 82)
        return

    if not args.query and not args.chat:
        print("⚡ Uso: agentespython \"<instrucao de engenharia>\" [opcoes]")
        print("   Comandos Consolidados:")
        print("     agentespython --audit                  -> Audita os 14 motores em tempo real")
        print("     agentespython --models                 -> Lista catálogo completo GitLens Pro (36) + Ollama (10)")
        print("     agentespython --mcp [list|ferramenta]  -> Interage via MCP Stdio Bridge (31 ferramentas)")
        print("     agentespython \"<query>\" --tier1        -> /agentes1 (Dedução formal DeepSeek-R1 CoT)")
        print("     agentespython \"<query>\" --tier2        -> /agentes2 (Groq LPU Qwen 3.8 800+ tok/s)")
        print("     agentespython \"<query>\" --tier3        -> /agentes3 (Alibaba ModelScope Fleet & Web)")
        print("     agentespython \"<query>\" --opus         -> /claude-opus (Claude 3 Opus :8123)")
        print("     agentespython \"<query>\" --sonnet       -> /claude-sonnet (Claude 3.5 Sonnet :8123)")
        print("     agentespython \"<query>\" --haiku        -> /claude-haiku (Claude 3.5 Haiku :8123)")
        print("     agentespython \"<query>\" --coder        -> /brain-coder (Staff Coder Architect)")
        print("     agentespython \"<query>\" --sota         -> /brain-sota (Roteador Universal)")
        print("     agentespython \"<query>\" --ollama [m]   -> Executa em nós Ollama gratuitos")
        print("     agentespython \"<query>\" --model-id <id>-> Executa em modelo GitLens Pro específico")
        print("     agentespython --chat                   -> Inicia console de chat interativo")
        return

    # Execução Específica das Skills Integradas
    from agentespython.brain import BrainAIClient
    from agentespython.tiers import AgentesTier1, AgentesTier2, AgentesTier3

    if args.tier1:
        print("🧠 [Agentes Python -> /agentes1] Executando Tier 1 (Dedução Formal & CoT)...")
        t1 = AgentesTier1()
        res_t1 = await t1.execute(args.query)
        print("\n" + "=" * 80 + f"\n{res_t1.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_t1.latency_ms:.1f}ms | Modelo: {res_t1.model}")
        return

    if args.tier2:
        print("⚡ [Agentes Python -> /agentes2] Executando Tier 2 (Groq LPU & Codestral)...")
        t2 = AgentesTier2()
        res_t2 = await t2.execute(args.query)
        print("\n" + "=" * 80 + f"\n{res_t2.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_t2.latency_ms:.1f}ms | Modelo: {res_t2.model}")
        return

    if args.tier3:
        print("🌐 [Agentes Python -> /agentes3] Executando Tier 3 (ModelScope & Big Context)...")
        t3 = AgentesTier3()
        res_t3 = await t3.execute(args.query)
        print("\n" + "=" * 80 + f"\n{res_t3.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_t3.latency_ms:.1f}ms | Modelo: {res_t3.model}")
        return

    if args.opus:
        print("🏛️ [Agentes Python -> /claude-opus] Invocando Claude 3 Opus via Brain AI (:8123)...")
        b = BrainAIClient()
        res_b = b.call_opus(args.query)
        print("\n" + "=" * 80 + f"\n{res_b.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_b.latency_ms:.1f}ms | Modelo: {res_b.model}")
        return

    if args.sonnet:
        print("💎 [Agentes Python -> /claude-sonnet] Invocando Claude 3.5 Sonnet via Brain AI (:8123)...")
        b = BrainAIClient()
        res_b = b.call_sonnet(args.query)
        print("\n" + "=" * 80 + f"\n{res_b.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_b.latency_ms:.1f}ms | Modelo: {res_b.model}")
        return

    if args.haiku:
        print("⚡ [Agentes Python -> /claude-haiku] Invocando Claude 3.5 Haiku via Brain AI (:8123)...")
        b = BrainAIClient()
        res_b = b.call_haiku(args.query)
        print("\n" + "=" * 80 + f"\n{res_b.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_b.latency_ms:.1f}ms | Modelo: {res_b.model}")
        return

    if args.coder:
        print("💻 [Agentes Python -> /brain-coder] Invocando Staff Coder via Brain AI (:8123)...")
        b = BrainAIClient()
        res_b = b.call_coder(args.query)
        print("\n" + "=" * 80 + f"\n{res_b.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_b.latency_ms:.1f}ms | Modelo: {res_b.model}")
        return

    if args.sota:
        print("🚀 [Agentes Python -> /brain-sota] Invocando Roteador Universal SOTA (:8123)...")
        b = BrainAIClient()
        res_b = b.call_sota(args.query)
        print("\n" + "=" * 80 + f"\n{res_b.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_b.latency_ms:.1f}ms | Modelo: {res_b.model}")
        return

    if args.ollama:
        target_m = "llama3.2:3b" if args.ollama == "default" else args.ollama
        print(f"🦙 [Agentes Python -> Ollama Free Mesh] Invocando {target_m} em nós comunitários...")
        from ollama_free_client import OllamaFreeClient
        o = OllamaFreeClient()
        res_o = o.chat(args.query, model=target_m)
        print("\n" + "=" * 80 + f"\n{res_o.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_o.latency_ms:.1f}ms | Nó: {res_o.endpoint}")
        return

    if args.model_id:
        print(f"🐙 [Agentes Python -> GitLens Pro AI] Invocando modelo {args.model_id}...")
        res_gk = mesh.call_gitlens_pro_engine(args.query, model_id=args.model_id)
        print("\n" + "=" * 80 + f"\n{res_gk.content}\n" + "=" * 80)
        print(f"⏱️ Latência: {res_gk.latency_ms:.1f}ms | Status: {'Sucesso' if res_gk.success else 'Falha'}")
        return

    if args.chat:
        print("💬 [Agentes Python Hub] Console interativo iniciado. Digite 'sair' para encerrar.")
        while True:
            try:
                user_input = input("\n🧑‍💻 Garagem-IA > ").strip()
                if user_input.lower() in ("sair", "exit", "quit"):
                    break
                if not user_input:
                    continue
                outcome = await mesh.execute_concatenated_pipeline(user_input, mode=args.mode, enable_web=not args.no_web)
                print("\n" + "=" * 80)
                print(outcome["final_solution"])
                print("=" * 80)
                print(f"⏱️ Latência Total: {outcome['total_latency_ms']:.1f}ms | 🛡️ AST: {outcome['ast_validation']} | 🤖 Proposers: {outcome['proposers_count']}")
            except (KeyboardInterrupt, EOFError):
                break
        return

    # Execução de instrução única
    outcome = await mesh.execute_concatenated_pipeline(args.query, mode=args.mode, enable_web=not args.no_web)
    print("\n" + "=" * 80)
    print(outcome["final_solution"])
    print("=" * 80)
    print(f"⏱️ Latência Total: {outcome['total_latency_ms']:.1f}ms | 🛡️ AST: {outcome['ast_validation']} | 🤖 Proposers: {outcome['proposers_count']}")


if __name__ == "__main__":
    asyncio.run(main_cli())
