"""1F1B pipeline schedule planner computing bubble fraction."""
from typing import Dict, Any

class Pipeline1F1BScheduler:
    def calculate_bubble_fraction(self, num_stages: int, num_microbatches: int) -> float:
        # Bolha teórica 1F1B = (num_stages - 1) / num_microbatches
        fraction = (num_stages - 1) / float(num_microbatches)
        return round(fraction, 4)

def inspect_pipeline_efficiency() -> Dict[str, Any]:
    sched = Pipeline1F1BScheduler()
    bubble = sched.calculate_bubble_fraction(num_stages=8, num_microbatches=64)
    efficiency = round((1.0 - bubble) * 100, 2)
    return {"bubble_fraction": bubble, "hardware_efficiency_pct": efficiency, "schedule": "1F1B_STAGGERED"}
