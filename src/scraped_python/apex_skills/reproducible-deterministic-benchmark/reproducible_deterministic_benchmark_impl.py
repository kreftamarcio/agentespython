"""Deterministic benchmarking harness calculating p50/p99 metrics."""
import time
from typing import Callable, List, Dict, Any

class DeterministicBenchmark:
    @staticmethod
    def run_benchmark(fn: Callable[[], Any], iterations: int = 100) -> Dict[str, float]:
        timings: List[float] = []
        for _ in range(5):
            fn()
        for _ in range(iterations):
            t0 = time.perf_counter()
            fn()
            t1 = time.perf_counter()
            timings.append((t1 - t0) * 1000.0)
        timings.sort()
        p50 = timings[len(timings) // 2]
        p99 = timings[int(len(timings) * 0.99)]
        return {"p50_latency_ms": round(p50, 4), "p99_latency_ms": round(p99, 4), "samples": len(timings)}

def benchmark_sample_routine() -> Dict[str, float]:
    return DeterministicBenchmark.run_benchmark(lambda: sum(range(1000)), iterations=50)
