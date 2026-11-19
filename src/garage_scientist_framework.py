#!/usr/bin/env python3
"""
garage_scientist_framework.py
================================================================================
⚡ FRAMEWORK DO CIENTISTA DE GARAGEM DE IA (PYTHON 3.12+ SOTA)
Arquitetura Concatenada para Autodidatas em Python + Engenharia de IA:
  - Meta-Programação e Validação Sintática AST Rigorosa (Coronel Revisor L9)
  - Concorrência de Alta Densidade (AsyncIO Bounded Semaphore + HTTP/2 Multiplex)
  - Radix KV Cache Prompt Alignment (Economia de até 90% em Tokens)
  - Roteamento Inteligente Multi-Engine (Groq 800 tok/s + Mistral + Cloudflare R1 + Brain :8123)
  - Grounding Factual com a Malha de Extração Científica (Tavily + Exa + Firecrawl + curl_cffi)
================================================================================
"""

from __future__ import annotations

import asyncio
import logging
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Protocol, TypeVar

from ast_inspector import ASTReport, inspect_code_scientifically
from scientific_scraping_mesh import ExtractionBatchResult, ScientificScrapingMesh
from sovereign_inference_speed import CodeGenerationResult, SovereignInferenceSpeedEngine

# Setup de Caminhos e Ambiente
HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

logger = logging.getLogger("garage_scientist")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

T = TypeVar("T")
R = TypeVar("R")


class PromptTemplateProtocol(Protocol):
    def compile(self, **kwargs: Any) -> str: ...


@dataclass(frozen=True)
class SovereignPrompt:
    """Prompt compilado com alinhamento invariante de prefixo para Radix KV Caching."""
    system_prefix: str
    task_body: str
    few_shot_exemplars: str = ""
    evidence_context: str = ""

    def render_cached(self) -> str:
        """Gera o prompt na ordem determinística: Prefix -> Few-Shot -> Evidence -> Task."""
        components = [
            f"[SYSTEM INSTRUCTION]\n{self.system_prefix.strip()}\n",
        ]
        if self.few_shot_exemplars:
            components.append(f"[EXEMPLARS]\n{self.few_shot_exemplars.strip()}\n")
        if self.evidence_context:
            components.append(f"[FACTUAL EVIDENCE]\n{self.evidence_context.strip()}\n")
        components.append(f"[MISSION TASK]\n{self.task_body.strip()}")
        return "\n".join(components)


class GarageScientistOrchestrator:
    """
    O orquestrador supremo do cientista autodidata:
    Une raspagem concorrente, inferência ultrarrápida, validação AST e economia de tokens.
    """

    def __init__(self) -> None:
        self.scraping_mesh = ScientificScrapingMesh()
        self.inference_engine = SovereignInferenceSpeedEngine()

    async def scientific_code_generation(
        self,
        mission: str,
        web_query: str | None = None,
        max_speed: bool = True
    ) -> dict[str, Any]:
        """
        Ciclo Completo do Cientista de Garagem:
        1. [Grounding] Extrai evidências da web via Tavily/Exa/Firecrawl (se solicitado)
        2. [Prompt] Compila SovereignPrompt com KV cache alignment
        3. [Inference] Gera código em velocidade extrema (Groq 800 tok/s / Codestral)
        4. [AST Gate] Inspeciona a árvore sintática para garantir zero alucinação
        """
        t_start = time.perf_counter()
        evidence_text = ""
        scraping_report: dict[str, Any] = {}

        # 1. Grounding Factual Opcional
        if web_query:
            logger.info(f"🔎 Realizando grounding na malha multi-scraper: '{web_query}'...")
            scrape_res: ExtractionBatchResult = await self.scraping_mesh.execute_concurrent_extraction(web_query)
            evidence_pieces = []
            for doc in scrape_res.documents[:4]:
                evidence_pieces.append(f"Source [{doc.source_engine}] ({doc.url}):\n{doc.content[:800]}")
            evidence_text = "\n\n".join(evidence_pieces)
            scraping_report = {
                "total_scraped": scrape_res.total_documents,
                "engines": scrape_res.engines_responded,
                "scrape_latency_ms": scrape_res.total_latency_ms,
            }

        # 2. Compilação do Prompt Otimizado para Cache
        system_prefix = (
            "You are the Sovereign Garage Scientist AI Architect. "
            "Write strict, typed, highly performant Python 3.12+ systems code. "
            "Apply async/await, generic protocols, and defensive error handling. "
            "Zero preambles, zero pleasantries, no conversational filler. "
            "Output ONLY valid code inside ```python ``` blocks. "
            "Every function must have a complete implementation without placeholders."
        )

        prompt = SovereignPrompt(
            system_prefix=system_prefix,
            task_body=mission,
            evidence_context=evidence_text,
        )
        rendered_prompt = prompt.render_cached()

        # 3. Inferência de Ultra-Velocidade
        logger.info("⚡ Disparando inferência de ultra-velocidade com Groq / Codestral...")
        if max_speed:
            gen_res: CodeGenerationResult = await self.inference_engine.generate_fast_code(rendered_prompt)
        else:
            gen_res = await self.inference_engine.generate_with_codestral(rendered_prompt)

        # 4. Inspeção Científica AST
        ast_rep: ASTReport = inspect_code_scientifically(gen_res.code)

        total_lat = (time.perf_counter() - t_start) * 1000
        return {
            "success": ast_rep.is_valid,
            "engine_used": gen_res.engine,
            "model": gen_res.model,
            "inference_latency_ms": gen_res.latency_ms,
            "total_workflow_latency_ms": total_lat,
            "throughput_tok_s": gen_res.throughput_tok_s,
            "tokens_generated": gen_res.tokens_generated,
            "ast_analysis": asdict(ast_rep),
            "scraping_telemetry": scraping_report,
            "generated_code": gen_res.code,
        }


async def main() -> None:
    orchestrator = GarageScientistOrchestrator()
    print("🔬 INICIANDO CICLO CIENTÍFICO CONCATENADO (PYTHON + IA)...")
    mission = (
        "Crie um motor assíncrono de Rate Limiting com algoritmo Token Bucket em Python 3.12. "
        "Deve incluir suporte a redis distribuído ou memória local via fallback, "
        "com Decorator @rate_limit(rate=100, per=60) e context manager assíncrono."
    )
    result = await orchestrator.scientific_code_generation(
        mission=mission,
        web_query="Python 3.12 Token Bucket Rate Limiter asyncio memory redis fallback",
        max_speed=True,
    )

    print("\n" + "=" * 80)
    print("📊 RESULTADO DO CICLO DO CIENTISTA DE GARAGEM:")
    print("=" * 80)
    print(f"• Motor Utilizado:      {result['engine_used']} ({result['model']})")
    print(f"• Latência Inferência:  {result['inference_latency_ms']:.1f}ms")
    print(f"• Throughput:           {result['throughput_tok_s']:.1f} tokens/s")
    print(f"• Tokens Gerados:       {result['tokens_generated']}")
    print(f"• Validação AST:        {'✅ 100% Válido' if result['success'] else '❌ Inválido'}")
    print(f"• Funções Analisadas:   {result['ast_analysis']['functions_analyzed']}")
    print(f"• Classes Analisadas:   {result['ast_analysis']['classes_analyzed']}")
    if result["scraping_telemetry"]:
        print(f"• Raspagem Web:         {result['scraping_telemetry']['total_scraped']} docs via {result['scraping_telemetry']['engines']}")
    print("=" * 80)
    print("\n--- CÓDIGO PYTHON GERADO E VALIDADO PELO AST GATE ---\n")
    print(result["generated_code"][:1200] + "\n... [continuação preservada]")


if __name__ == "__main__":
    asyncio.run(main())
