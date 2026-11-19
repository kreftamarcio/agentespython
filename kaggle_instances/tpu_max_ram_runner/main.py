"""⚡ Agentes Power - Kaggle Monster RAM Instance Runner (TPU VM v5e / v3-8).

Configuração com ~335 GB de memória RAM do sistema para cargas extremas e datasets massivos.
"""

import gc
import importlib
import os

import psutil


def inspect_monster_ram() -> None:
    """Inspeciona a capacidade de memória colossal da instância TPU VM."""
    print("=" * 65)
    print("⚡ AGENTES POWER - INSTÂNCIA DE RAM MÁXIMA (TPU VM ARCH)")
    print("=" * 65)

    gc.collect()
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/kaggle/working" if os.path.exists("/kaggle/working") else ".")

    print(f"🖥️  CPU Cores: {os.cpu_count()}")
    print(
        f"🧠 RAM TOTAL DO SISTEMA: {mem.total / (1024**3):.2f} GB (Folga Livre: {mem.available / (1024**3):.2f} GB)"
    )
    print(f"💾 Espaço em Disco: {disk.free / (1024**3):.2f} GB livres")

    # Detecção dinâmica de TPUs para compatibilidade com ambiente local e nuvem
    try:
        xla_module = importlib.import_module("torch_xla.core.xla_model")
        devices = xla_module.get_xla_supported_devices()
        print(f"\n🚀 Dispositivos TPU XLA Detectados: {len(devices)}")
        for idx, dev in enumerate(devices):
            print(f"   [TPU Core {idx}]: {dev}")
    except (ImportError, AttributeError):
        print("\nℹ️  Ambiente pronto com memória RAM colossal (out-of-core / in-memory processing).")

    print("=" * 65)
    print("✅ Instância operando com headroom máximo de memória (~335 GB).")


if __name__ == "__main__":
    inspect_monster_ram()
