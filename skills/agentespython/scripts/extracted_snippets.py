#!/usr/bin/env python3
"""Snippets Python extraídos da skill agentespython"""

# --- Snippet #1 ---
import asyncio
import agentespython as ap

async def main() -> None:
    # 1. Consulta ao Registro Unificado
    registry = ap.get_skill_registry()
    print("Total de skills afuniladas:", len(registry.skills))

    # 2. Execução com Invocação da Super-Skill
    mesh = ap.SovereignGarageMesh()
    resultado = await mesh.execute_with_skill(
        skill_name="anti-hallucination-evidence-gate",
        task="Desenvolver microserviço FastAPI com circuit breaker e testes determinísticos"
    )
    print("Veredito L9:", resultado["director_status"])
    print(resultado["final_solution"])

if __name__ == "__main__":
    asyncio.run(main())

