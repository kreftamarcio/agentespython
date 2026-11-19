#!/usr/bin/env python3
"""
⚡ Treinamento & Execução Integral do Diretor Geral Supremo (SOTA 2026)
=============================================================================
Executa todos os prompts desenvolvidos para calibrar e treinar o Diretor Geral:
1. prompts/diretor_geral/diretor_geral.md (Base Supervisor)
2. prompts/diretor_geral/PROMPT_PHD_DIRETOR_GERAL_SOTA.md (PhD v1)
3. prompts/diretor_geral/PROMPT_PHD_DIRETOR_GERAL_V2_PLUS8_SOTA.md (PhD v2 +8%)

Mapeia, coleta e audita todo e qualquer erro técnico (HTTP status, timeout,
AST syntax failures, falhas de fallback e anomalias de latência) para
gerar o relatório final detalhado.
=============================================================================
"""

import asyncio
import json
import sys
import time
from pathlib import Path

HUB_DIR = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_DIR))

from src.diretor_geral import DiretorGeralSupervisor

PROMPTS_TO_TRAIN = [
    {
        "id": "PROMPT_1_BASE",
        "file": HUB_DIR / "prompts" / "diretor_geral" / "diretor_geral.md",
        "mission": "Auditar integridade dos 300+ módulos de skills e sanitização de processos do hub"
    },
    {
        "id": "PROMPT_2_PHD_V1",
        "file": HUB_DIR / "prompts" / "diretor_geral" / "PROMPT_PHD_DIRETOR_GERAL_SOTA.md",
        "mission": "Decomposição formal em primeiros princípios da tolerância a falhas e arquitetura de governança do hub"
    },
    {
        "id": "PROMPT_3_PHD_V2_PLUS8",
        "file": HUB_DIR / "prompts" / "diretor_geral" / "PROMPT_PHD_DIRETOR_GERAL_V2_PLUS8_SOTA.md",
        "mission": "Síntese executiva sob Two-Phase Commit DAG e especificação Typestate para monitoramento analítico em tempo real"
    }
]

async def run_full_training():
    print("=" * 80)
    print("⚡ [INÍCIO DO TREINAMENTO INTEGRAL DO DIRETOR GERAL SUPREMO]")
    print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    supervisor = DiretorGeralSupervisor(max_consecutive_loops=3, timeout_seconds=150.0)
    results = []
    technical_errors_log = []
    
    for idx, item in enumerate(PROMPTS_TO_TRAIN, 1):
        prompt_id = item["id"]
        prompt_path = item["file"]
        mission = item["mission"]
        
        print(f"\n[{idx}/3] 🚀 EXECUTANDO TREINAMENTO: {prompt_id}")
        print(f"       Arquivo : {prompt_path.name}")
        print(f"       Missão  : {mission}")
        
        if not prompt_path.exists():
            err_record = {
                "step": prompt_id,
                "type": "FILE_NOT_FOUND",
                "component": "FileSystem",
                "details": f"Arquivo não encontrado: {prompt_path}"
            }
            technical_errors_log.append(err_record)
            print(f"       [❌ ERRO] {err_record['details']}")
            continue
            
        with open(prompt_path, encoding="utf-8") as fp:
            prompt_content = fp.read()
            
        t0 = time.perf_counter()
        try:
            briefing = await supervisor.oversee_hierarchical_mission(
                objective=f"[{prompt_id}] {mission}\n\n[DIRETRIZES DO PROMPT:\n{prompt_content[:500]}...]"
            )
            dt = (time.perf_counter() - t0) * 1000
            
            # Análise minuciosa de cada sub-entrega para auditoria de erros
            step_errors = []
            for delivery in briefing.agent_deliveries:
                if not delivery.get("success", False):
                    err_detail = {
                        "step": prompt_id,
                        "type": "MODEL_EXECUTION_FAILURE",
                        "component": delivery.get("agent_name"),
                        "model": delivery.get("model"),
                        "error_message": delivery.get("error"),
                        "latency_ms": delivery.get("latency_ms")
                    }
                    technical_errors_log.append(err_detail)
                    step_errors.append(err_detail)
                    
            if step_errors:
                print(f"       [⚠️ INCIDENTES TÉCNICOS DETECTADOS]: {len(step_errors)} erro(s)")
                for err in step_errors:
                    print(f"          • {err['component']} ({err['model']}): {err['error_message']} ({err['latency_ms']:.1f}ms)")
                    
            print(f"       [✓] STATUS FINAL: {briefing.status} | Latência Total: {dt:.1f}ms")
            if briefing.remediations_taken:
                print(f"       [🛡️ REMEDIAÇÕES]: {briefing.remediations_taken}")
            print(f"       [📜 VEREDITO PARCIAL]: {briefing.director_verdict[:120]}...")
            
            results.append({
                "prompt_id": prompt_id,
                "file": str(prompt_path),
                "status": briefing.status,
                "latency_ms": dt,
                "deliveries": briefing.agent_deliveries,
                "remediations": briefing.remediations_taken,
                "verdict_snippet": briefing.director_verdict[:300]
            })
            
        except Exception as exc:
            err_record = {
                "step": prompt_id,
                "type": "UNHANDLED_EXCEPTION",
                "component": "SupervisorPipeline",
                "details": str(exc)
            }
            technical_errors_log.append(err_record)
            print(f"       [❌ EXCEÇÃO]: {err_record['details']}")

    # Resumo Geral
    print("\n" + "=" * 80)
    print("🏆 [TREINAMENTO INTEGRAL FINALIZADO]")
    print(f"Total de Prompts Avaliados: {len(PROMPTS_TO_TRAIN)}")
    print(f"Total de Erros/Incidentes Mapeados: {len(technical_errors_log)}")
    print("=" * 80)
    
    final_report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_prompts": len(PROMPTS_TO_TRAIN),
        "prompts_completed": len(results),
        "total_technical_errors": len(technical_errors_log),
        "technical_errors_list": technical_errors_log,
        "results": results
    }
    
    out_file = HUB_DIR / "data" / "relatorio_treinamento_prompts_diretor_geral.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(final_report, f, indent=2, ensure_ascii=False)
        
    print(f"[💾] Relatório final completo persistido em: {out_file}")
    return final_report

if __name__ == "__main__":
    asyncio.run(run_full_training())
