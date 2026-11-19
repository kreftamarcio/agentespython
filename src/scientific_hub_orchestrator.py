#!/usr/bin/env python3
"""
scientific_hub_orchestrator.py
================================================================================
🪐 ORQUESTRADOR CENTRAL DO HUB CIENTÍFICO DE PYTHON COM IA — SOBERANO
Ponto Único de Convergência de Todas as Capacidades Científicas:
  1. Suíte NASA Open Science (APOD, NeoWs, Exoplanetas, Astropy)
  2. Cofre Global de Masterclasses (Karpathy, Harvard CS50, Stanford, MIT, Hackathons)
  3. Motor de Engenharia de Loop & Grafos Cíclicos (StateGraph + LoopBreaker)
  4. Masterclass de Engenharia de Prompt Spec-Driven (Radix KV-Cache)
  5. Malha de Extração Concorrente Multi-API (Firecrawl, Exa, Tavily)
  6. Governança Determinística L9 do Coronel Revisor (AST 100% Válido)
================================================================================
"""

from __future__ import annotations

import argparse
import ast
import asyncio
import json
import logging
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

load_dotenv(HUB_ROOT / ".env", override=True)
load_dotenv(Path("/home/doido/.env"), override=False)

from global_masterclasses_vault import (
    GLOBAL_HACKATHONS_REGISTRY,
    MASTERCLASSES_REGISTRY,
    GlobalMasterclassesVault,
    TrackCategory,
)
from nasa_open_science_suite import (
    ApodRecord,
    AstropyComputationalCore,
    ExoplanetRecord,
    NasaOpenScienceClient,
    NearEarthObjectRecord,
)
from prompt_engineering_masterclass_engine import (
    ChainOfThoughtPruner,
    PromptExemplar,
    SpecPromptCompiler,
)
from scientific_graph_loop_engine import (
    CyclicStateGraph,
    GraphNode,
    GraphState,
    create_scientific_refinement_graph,
)

logger = logging.getLogger("scientific_hub")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


class ScientificHubOrchestrator:
    """Orquestrador Científico de Alto Desempenho para Cientistas Neurodivergentes e Autodidatas."""

    def __init__(self) -> None:
        self.nasa_client = NasaOpenScienceClient()
        self.vault = GlobalMasterclassesVault()
        self.astropy_core = AstropyComputationalCore()

    async def run_nasa_mission(self, query_type: str = "all") -> dict[str, Any]:
        """Executa sondagem científica completa nos dados abertos da NASA."""
        results: dict[str, Any] = {}

        if query_type in ("apod", "all"):
            apod = await self.nasa_client.fetch_apod()
            results["apod"] = apod.model_dump()

        if query_type in ("neos", "all"):
            neos = await self.nasa_client.fetch_near_earth_objects()
            results["neos_count"] = len(neos)
            results["hazardous_count"] = sum(1 for n in neos if n.is_potentially_hazardous)
            results["neos_sample"] = [n.model_dump() for n in neos[:3]]

        if query_type in ("exoplanets", "all"):
            exos = await self.nasa_client.query_exoplanets(limit=5)
            results["exoplanets_count"] = len(exos)
            results["exoplanets_sample"] = [e.model_dump() for e in exos[:3]]

        return results

    def get_masterclasses_overview(self, category: str | None = None) -> dict[str, Any]:
        """Retorna sumário e estatísticas dos cursos e hackathons globais."""
        cat_enum = None
        if category:
            for c in TrackCategory:
                if category.lower() in c.value.lower():
                    cat_enum = c
                    break

        courses = self.vault.list_all_masterclasses(category=cat_enum)
        hacks = self.vault.list_all_hackathons()

        total_hours = sum(c.duration_hours for c in MASTERCLASSES_REGISTRY)

        return {
            "total_courses": len(courses),
            "total_hours_cataloged": round(total_hours, 1),
            "total_hackathons": len(hacks),
            "courses": [c.model_dump() for c in courses],
            "hackathons": [h.model_dump() for h in hacks],
        }

    async def execute_scientific_graph(self, mission: str) -> GraphState:
        """Executa um fluxo agêntico cíclico com validação AST para a missão científica."""
        graph = create_scientific_refinement_graph()
        initial_state = GraphState(mission=mission)
        return await graph.execute(initial_state)

    def compile_spec_prompt(self, task: str, evidence: list[str]) -> str:
        """Gera um prompt de alta afinidade com KV-Cache para o desafio científico."""
        compiler = SpecPromptCompiler()
        compiled = compiler.compile(
            task_objective=task,
            factual_evidence=evidence,
            constraints=[
                "Código Python 3.12+ tipado estritamente",
                "Sem dependências proprietárias ou fechadas",
                "Validável via ast.parse",
            ],
        )
        return compiled.full_prompt


async def main() -> None:
    parser = argparse.ArgumentParser(description="🪐 Orquestrador Central do Hub Científico de Python com IA")
    parser.add_argument("--nasa", choices=["all", "apod", "neos", "exoplanets"], default=None, help="Executa telemetria e extração NASA")
    parser.add_argument("--masterclasses", action="store_true", help="Lista o cofre global de masterclasses e maratonas")
    parser.add_argument("--graph-loop", action="store_true", help="Executa motor de grafos cíclicos com validação AST")
    parser.add_argument("--roadmap", action="store_true", help="Exibe o diagrama Mermaid do roadmap cognitivo neurodivergente")
    parser.add_argument("--prompt", default=None, help="Compila um prompt spec-driven otimizado para a query informada")
    parser.add_argument("--all", action="store_true", help="Executa a auditoria completa de todos os subsistemas científicos")

    args = parser.parse_args()
    orch = ScientificHubOrchestrator()

    if args.roadmap:
        print("=" * 82)
        print("🗺️ [ROADMAP COGNITIVO NEURODIVERGENTE - MERMAID]")
        print("=" * 82)
        print(orch.vault.generate_neurodivergent_roadmap_mermaid())
        print("=" * 82)
        return

    if args.masterclasses or args.all:
        overview = orch.get_masterclasses_overview()
        print("=" * 82)
        print(f"🎓 [COFRE DE MASTERCLASSES GLOBAIS] {overview['total_courses']} Cursos (~{overview['total_hours_cataloged']}h) | {overview['total_hackathons']} Hackathons")
        print("=" * 82)
        for c in overview["courses"]:
            print(f"• [{c['category']}] {c['title']} ({c['duration_hours']}h)")
            print(f"  Instrutor: {c['instructor']} ({c['institution']}) | {c['youtube_url']}")
            print(f"  Padrão: {c['code_pattern_summary'][:90]}...")
        print("\n🏆 [HACKATHONS GLOBAIS]:")
        for h in overview["hackathons"]:
            print(f"• {h['name']} | {h['dates']} | Prêmio: {h['prize_pool_usd']}")
            print(f"  URL: {h['official_url']}")
        print("=" * 82)

    if args.nasa or args.all:
        q = args.nasa or "all"
        print(f"\n🚀 [SUÍTE NASA OPEN SCIENCE] Consultando dados abertos (modo: {q})...")
        res = await orch.run_nasa_mission(query_type=q)
        if "apod" in res:
            print(f"🌌 APOD ({res['apod']['date']}): {res['apod']['title']}")
            print(f"   URL: {res['apod']['url']}")
        if "neos_count" in res:
            print(f"☄️ Asteroides Rastreados: {res['neos_count']} (Perigosos: {res['hazardous_count']})")
        if "exoplanets_count" in res:
            print(f"🪐 Exoplanetas Catalogados: {res['exoplanets_count']}")
        print("=" * 82)

    if args.graph_loop or args.all:
        print("\n🕸️ [MOTOR DE GRAFOS & LOOPS] Disparando fluxo com validação AST...")
        final_state = await orch.execute_scientific_graph("Algoritmo de Curva de Luz de Trânsito Exoplanetário")
        print(f"✅ Concluído em {final_state.current_iteration} iterações | AST Válido: {final_state.ast_valid}")
        print(f"📜 Código Final Homologado:\n{final_state.draft_code}")
        print("=" * 82)

    if args.prompt:
        print("\n🧠 [COMPILADOR SPEC-DRIVEN DE PROMPTS] Alinhamento Radix KV-Cache:")
        compiled = orch.compile_spec_prompt(args.prompt, evidence=["Dados abertos extraídos da malha multi-API"])
        print(compiled)
        print("=" * 82)


if __name__ == "__main__":
    asyncio.run(main())

