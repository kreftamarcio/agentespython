#!/usr/bin/env python3
"""
science_antigravity_pipeline.py
================================================================================
👑 PIPELINE CIENTÍFICO INTEGRADO: SCIENCE PLUGIN + ANTIGRAVITY CLI + MOTOROLA
Módulo de Doutorado de 20 Horas em Python com IA & Descoberta Científica
Hub de IA Florianópolis - Vale do Silício Brasileiro
================================================================================
"""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional


@dataclass
class MolecularData:
    cid: int
    name: str
    formula: str
    weight: float
    smiles: str


@dataclass
class ProteinStructureMetadata:
    pdb_id: str
    title: str
    resolution_angstroms: Optional[float]
    total_residues: int
    cif_local_path: str


class AntigravityScienceEngine:
    """Motor Científico Unificado conectando Antigravity CLI, Science Plugin e Mobile."""

    USER_AGENT = "AntigravityScienceSovereign/2.0 (Florianopolis-ValeDoSilicio; L9-Evidence)"

    @classmethod
    def fetch_pubchem_compound(cls, compound_name: str) -> Optional[MolecularData]:
        """Consulta o PubChem REST API para extrair propriedades moleculares exatas."""
        encoded_name = urllib.parse.quote(compound_name)
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{encoded_name}/property/MolecularFormula,MolecularWeight,ConnectivitySMILES/JSON"
        req = urllib.request.Request(url, headers={"User-Agent": cls.USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                props = data["PropertyTable"]["Properties"][0]
                return MolecularData(
                    cid=props["CID"],
                    name=compound_name,
                    formula=props["MolecularFormula"],
                    weight=float(props["MolecularWeight"]),
                    smiles=props.get("ConnectivitySMILES") or props.get("CanonicalSMILES", ""),
                )
        except Exception as e:
            print(f"[!] Erro ao consultar PubChem para '{compound_name}': {e}", file=sys.stderr)
            return None

    @classmethod
    def search_europe_pmc(cls, query: str, page_size: int = 3) -> List[Dict[str, str]]:
        """Pesquisa literatura biomédica no Europe PMC."""
        encoded_q = urllib.parse.quote(query)
        url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={encoded_q}&format=json&pageSize={page_size}"
        req = urllib.request.Request(url, headers={"User-Agent": cls.USER_AGENT})
        results: List[Dict[str, str]] = []
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                items = data.get("resultList", {}).get("result", [])
                for it in items:
                    results.append({
                        "id": it.get("id", ""),
                        "title": it.get("title", ""),
                        "authorString": it.get("authorString", ""),
                        "journalTitle": it.get("journalTitle", ""),
                        "pubYear": it.get("pubYear", ""),
                        "pmid": it.get("pmid", "N/A"),
                    })
        except Exception as e:
            print(f"[!] Erro ao consultar Europe PMC: {e}", file=sys.stderr)
        return results

    @classmethod
    def sync_to_motorola(cls, local_path: str, remote_dest: str = "/sdcard/hub_python_florianopolis/data/") -> bool:
        """Sincroniza artefatos científicos do host para o Motorola Edge 60 Neo via ADB."""
        try:
            res = subprocess.run(
                ["adb", "devices"], capture_output=True, text=True, timeout=5
            )
            devices = [line.split()[0] for line in res.stdout.strip().splitlines()[1:] if "device" in line]
            if not devices:
                print("[!] Nenhum dispositivo Android conectado via ADB.", file=sys.stderr)
                return False
            
            target_device = devices[0]
            push_res = subprocess.run(
                ["adb", "-s", target_device, "push", local_path, remote_dest],
                capture_output=True,
                text=True,
                timeout=15,
            )
            return push_res.returncode == 0
        except Exception as e:
            print(f"[!] Erro ao sincronizar com Motorola: {e}", file=sys.stderr)
            return False


def run_pipeline() -> None:
    """Executa o pipeline de demonstração científica integrada."""
    print("================================================================================")
    print("🧬 EXECUTANDO PIPELINE CIENTÍFICO SOTA — SCIENCE PLUGIN & ANTIGRAVITY CLI")
    print("================================================================================")
    
    # 1. Consulta Química PubChem
    mol = AntigravityScienceEngine.fetch_pubchem_compound("caffeine")
    if mol:
        print(f"[*] Molécula Identificada: {mol.name.upper()}")
        print(f"    • Fórmula: {mol.formula} | Peso Molecular: {mol.weight} g/mol")
        print(f"    • SMILES:  {mol.smiles}")

    # 2. Pesquisa de Literatura Europe PMC
    papers = AntigravityScienceEngine.search_europe_pmc("crambin crystal structure", page_size=2)
    print(f"\n[*] Artigos Científicos Recuperados via Europe PMC ({len(papers)} hits):")
    for p in papers:
        print(f"    • [{p['pubYear']}] {p['title']} (PMID: {p['pmid']})")

    # 3. Exportação de Laudo Científico Local
    report_data = {
        "timestamp": time.time(),
        "pipeline": "Antigravity Science & Mobile Hub",
        "compound": asdict(mol) if mol else None,
        "literature": papers,
        "origin": "Florianópolis, SC, Brasil - Vale do Silício Brasileiro",
    }
    
    report_file = "/tmp/antigravity_science_report.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)
    print(f"\n[+] Laudo científico gerado em {report_file}")

    # 4. Sincronização Mobile
    synced = AntigravityScienceEngine.sync_to_motorola(report_file)
    print(f"[*] Sincronização com Motorola Edge 60 Neo via ADB: {'SUCESSO [200 OK]' if synced else 'OFFLINE/PULADO'}")
    print("================================================================================")


if __name__ == "__main__":
    run_pipeline()
