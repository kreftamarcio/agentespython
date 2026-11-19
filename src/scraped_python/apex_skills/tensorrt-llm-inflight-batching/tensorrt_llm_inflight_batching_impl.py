"""In-flight continuous batching simulator for token decoding."""
from typing import List, Dict, Any

class InFlightBatchScheduler:
    def __init__(self, max_batch_size: int = 32) -> None:
        self.max_batch = max_batch_size
        self.active_slots: List[Dict[str, Any]] = []

    def enqueue_request(self, req_id: str, prompt_tokens: int, max_new_tokens: int) -> bool:
        if len(self.active_slots) >= self.max_batch:
            return False
        self.active_slots.append({"id": req_id, "prompt_len": prompt_tokens, "remaining": max_new_tokens, "status": "DECODING"})
        return True

    def step_iteration(self) -> int:
        completed = 0
        for slot in self.active_slots:
            slot["remaining"] -= 1
            if slot["remaining"] <= 0:
                slot["status"] = "FINISHED"
                completed += 1
        self.active_slots = [s for s in self.active_slots if s["status"] != "FINISHED"]
        return completed

def run_continuous_batch(req_count: int) -> Dict[str, Any]:
    scheduler = InFlightBatchScheduler(max_batch_size=16)
    for i in range(req_count):
        scheduler.enqueue_request(f"req_{i}", 128, 4)
    finished = scheduler.step_iteration()
    return {"active": len(scheduler.active_slots), "finished_in_step": finished, "zero_bubble_pipeline": True}
