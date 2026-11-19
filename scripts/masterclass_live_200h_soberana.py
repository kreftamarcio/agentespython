#!/usr/bin/env python3
"""
🛰️ CLI SOBERANO: MASTER CLASS LIVE DE 200 HORAS (PYTHON + IA DE FRONTEIRA)
==========================================================================
Ponto de entrada no terminal para orquestração da Live de 200 Horas.
Compatível nativamente com o orquestrador global `/agentespython`.
"""

import argparse
import sys
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
sys.path.insert(0, str(HUB_ROOT / "src"))

from masterclass_live_200h_engine import (
    MasterclassLive200hEngine,
    DB_PATH,
    CERTIFICATE_PATH,
    DOSSIER_PATH
)

def main() -> None:
    parser = argparse.ArgumentParser(description="CLI Soberano da Master Class Live 200 Horas")
    parser.add_argument("--execute", action="store_true", help="Executa todos os 20 módulos com verificação L9")
    parser.add_argument("--stats", action="store_true", help="Exibe métricas consolidadas da telemetria DuckDB")
    parser.add_argument("--dossier", action="store_true", help="Exibe o caminho do dossiê pericial gerado")
    args = parser.parse_args()

    engine = MasterclassLive200hEngine()
    schedule = engine.execute_all_modules()

    if args.dossier:
        print(f"📑 Dossiê Pericial disponível em: {DOSSIER_PATH}")
    elif args.stats:
        print(f"📊 Banco de Telemetria: {DB_PATH}")
        print(f"📜 Certificado: {CERTIFICATE_PATH}")
        print(f"🔒 Merkle Root: {schedule.merkle_root_hash}")
    else:
        print(f"\n✅ 200 Horas de Master Class Homologadas com Sucesso sob Portão L9!")
        print(f"📁 Dossiê: {DOSSIER_PATH}")
        print(f"💾 Telemetria: {DB_PATH}")

if __name__ == "__main__":
    main()
