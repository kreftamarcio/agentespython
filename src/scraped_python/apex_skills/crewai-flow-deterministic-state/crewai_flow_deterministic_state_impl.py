"""Finite state machine with state transition validation."""
from typing import Set, Dict, Any

class DeterministicFlowState:
    VALID_TRANSITIONS: Dict[str, Set[str]] = {
        "INIT": {"PLANNING"},
        "PLANNING": {"CODING", "BLOCKED"},
        "CODING": {"VERIFYING"},
        "VERIFYING": {"COMPLETED", "CODING"},
        "COMPLETED": set(),
        "BLOCKED": {"PLANNING"},
    }

    def __init__(self) -> None:
        self.current_state = "INIT"

    def transition_to(self, new_state: str) -> bool:
        if new_state not in self.VALID_TRANSITIONS.get(self.current_state, set()):
            return False
        self.current_state = new_state
        return True

def execute_pipeline_flow() -> Dict[str, Any]:
    flow = DeterministicFlowState()
    step1 = flow.transition_to("PLANNING")
    step2 = flow.transition_to("CODING")
    step3 = flow.transition_to("VERIFYING")
    step4 = flow.transition_to("COMPLETED")
    return {"final_state": flow.current_state, "flow_valid": all([step1, step2, step3, step4])}
