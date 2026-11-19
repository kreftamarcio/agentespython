"""Step-level verifier scoring each reasoning step individually."""
from typing import List, Dict, Any

class ProcessRewardModel:
    def score_steps(self, steps: List[str]) -> List[Dict[str, Any]]:
        results = []
        for idx, s in enumerate(steps, 1):
            is_valid = ("assert" in s or "=>" in s or "=" in s)
            score = 0.95 if is_valid else 0.40
            results.append({"step_idx": idx, "step_text": s, "score": score, "valid": is_valid})
        return results

def audit_reasoning_steps() -> Dict[str, Any]:
    prm = ProcessRewardModel()
    trace = ["Let x = 10", "Then 2*x = 20", "Conclude result is correct"]
    scored = prm.score_steps(trace)
    return {"total_steps": len(scored), "pass_all": all(x["valid"] for x in scored), "steps": scored}
