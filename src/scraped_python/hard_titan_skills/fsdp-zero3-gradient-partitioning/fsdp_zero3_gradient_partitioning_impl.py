"""ZeRO-3 memory footprint calculator and forward all-gather simulator."""
from typing import Dict, Any

class ZeRO3MemoryCalculator:
    def compute_savings(self, model_params_billion: float, gpus_count: int) -> Dict[str, Any]:
        # 16 bytes por parâmetro (pesos fp16 + gradientes fp16 + estados adam fp32)
        total_memory_gb = model_params_billion * 16.0
        sharded_per_gpu = total_memory_gb / max(1, gpus_count)
        return {
            "model_size_params_b": model_params_billion,
            "total_state_memory_gb": round(total_memory_gb, 2),
            "sharded_memory_per_gpu_gb": round(sharded_per_gpu, 2),
            "savings_factor": round(gpus_count * 1.0, 1),
        }

def evaluate_zero3_plan() -> Dict[str, Any]:
    calc = ZeRO3MemoryCalculator()
    return calc.compute_savings(70.0, 8)
