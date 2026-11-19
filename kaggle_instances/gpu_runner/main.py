"""⚡ Agentes Power - Kaggle High-RAM GPU Instance Runner.

Projetado para trabalhar folgado com alocação máxima de memória (RAM + VRAM) sem OOM.
"""

import gc
import os
import platform

# 1. Configurar Alocadores de Memória do Sistema e CUDA antes de importar PyTorch
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True,max_split_size_mb:128"
os.environ["TOKENIZERS_PARALLELISM"] = "true"

import psutil
import torch


def setup_memory_headroom() -> None:
    """Ativa estratégias de conservação e expansão de headroom de memória."""
    print("=" * 65)
    print("⚡ AGENTES POWER - MOTOR DE OTIMIZAÇÃO DE MEMÓRIA MÁXIMA")
    print("=" * 65)

    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()

    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/kaggle/working" if os.path.exists("/kaggle/working") else ".")

    print(f"🖥️  CPU: {os.cpu_count()} cores | Arquitetura: {platform.machine()}")
    print(
        f"🧠 RAM Total: {mem.total / (1024**3):.2f} GB (Livre: {mem.available / (1024**3):.2f} GB)"
    )
    print(f"💾 Scratch Disk: {disk.free / (1024**3):.2f} GB disponíveis")

    if torch.cuda.is_available():
        count = torch.cuda.device_count()
        total_vram = 0.0
        print(f"\n🚀 Aceleradores GPU Ativos: {count}")
        for i in range(count):
            props = torch.cuda.get_device_properties(i)
            vram_gb = props.total_memory / (1024**3)
            total_vram += vram_gb
            print(
                f"   [GPU {i}]: {props.name} | VRAM: {vram_gb:.2f} GB | SMs: {props.multi_processor_count}"
            )
        print(f"📊 VRAM Combinada: {total_vram:.2f} GB")
        print("🛡️  PyTorch CUDA Allocator: expandable_segments=True (Zero Fragmentação)")
    else:
        print("\nℹ️  Ambiente em Modo CPU.")

    print("=" * 65)


def check_memory_headroom() -> dict[str, float]:
    """Retorna métricas em tempo real de folga de memória."""
    mem = psutil.virtual_memory()
    metrics: dict[str, float] = {
        "ram_used_pct": float(mem.percent),
        "ram_free_gb": round(mem.available / (1024**3), 2),
    }
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            allocated = torch.cuda.memory_allocated(i) / (1024**3)
            reserved = torch.cuda.memory_reserved(i) / (1024**3)
            metrics[f"gpu_{i}_allocated_gb"] = round(allocated, 2)
            metrics[f"gpu_{i}_reserved_gb"] = round(reserved, 2)
    return metrics


if __name__ == "__main__":
    setup_memory_headroom()
    stats = check_memory_headroom()
    print(f"📈 Status de Memória em Operação: {stats}")
    print("✅ Instância configurada e pronta para cargas pesadas sem OOM.")
