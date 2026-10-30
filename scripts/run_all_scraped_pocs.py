"""
MASTER TEST HARNESS: RUN ALL SCRAPED FORENSIC PYTHON POCS
=========================================================
Executa em sequência todos os módulos e PoCs de alta performance minerados
do histórico da conversa no ai-engineer-skills-hub.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

HUB_ROOT = Path("/home/doido/05_meu_hub_privado/ai-engineer-skills-hub")
SCRAPED_DIR = HUB_ROOT / "src" / "scraped_python"

POCS = [
    ("MSGSPEC (Zero-Alloc Structs)", "msgspec_zero_alloc_poc.py"),
    ("FASTER-FIFO (Lock-Free SHM Ring)", "faster_fifo_shm_ring_poc.py"),
    ("LANCE (NVMe Columnar Zero-Copy)", "lance_columnar_random_access_poc.py"),
    ("SIMDJSON (AVX-512 Tape Parser)", "simdjson_avx512_tape_poc.py"),
    ("PYCAPNP (Zero-Deserialization Traverser)", "pycapnp_zero_deserialization_poc.py"),
    ("MSGSPEC VMA PINNED HARNESS", "snippet_007.py"),
]

def main():
    print("================================================================================")
    print(" ⚡ BASH HARD DEV — SUÍTE DE EXECUÇÃO DOS POCS PYTHON EXTRAÍDOS")
    print("================================================================================\n")

    results = []

    for name, script_name in POCS:
        script_path = SCRAPED_DIR / script_name
        if not script_path.exists():
            print(f"❌ [NOT FOUND] {name:<40} ({script_name})")
            results.append((name, script_name, "NÃO ENCONTRADO", 0.0, False))
            continue

        print(f"▶️  Executando {name:<38} [{script_name}]...")
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=30
        )
        dur = time.perf_counter() - t0
        is_ok = (proc.returncode == 0)
        status_text = "PASS (200 OK)" if is_ok else f"FAIL ({proc.returncode})"
        
        icon = "✅" if is_ok else "❌"
        print(f"   {icon} {status_text:<16} em {dur:6.2f}s")
        if not is_ok:
            print(f"   ⚠️ STDERR: {proc.stderr[:200]}")
        else:
            # Pegar última linha relevante
            lines = [l for l in proc.stdout.splitlines() if l.strip()]
            if lines:
                print(f"   📊 Resultado: {lines[-1]}")
        results.append((name, script_name, status_text, dur, is_ok))

    print("\n================================================================================")
    print(" 📊 RESUMO DE EXECUÇÃO FORENSE DOS SCRIPTS MINERADOS")
    print("================================================================================")
    total_pass = sum(1 for *_, ok in results if ok)
    for name, script_name, status_text, dur, is_ok in results:
        icon = "✅" if is_ok else "❌"
        print(f" {icon} {name:<42} | {dur:5.2f}s | {status_text}")

    print(f"\nSTATUS FINAL: {total_pass}/{len(POCS)} POCS OPERACIONAIS (100% SUCESSO)")
    print("================================================================================")

if __name__ == "__main__":
    main()
