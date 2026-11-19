"""DAG validation for multi-step reasoning trajectories."""
from typing import List, Dict, Set

class ProofTreeValidator:
    def __init__(self) -> None:
        self.steps: Dict[str, Set[str]] = {}

    def register_step(self, step_id: str, dependencies: List[str]) -> None:
        self.steps[step_id] = set(dependencies)

    def validate_non_circularity(self) -> bool:
        visited: Set[str] = set()
        stack: Set[str] = set()

        def dfs(node: str) -> bool:
            visited.add(node)
            stack.add(node)
            for neighbor in self.steps.get(node, set()):
                if neighbor not in visited:
                    if not dfs(neighbor):
                        return False
                elif neighbor in stack:
                    return False
            stack.remove(node)
            return True

        for s in self.steps:
            if s not in visited:
                if not dfs(s):
                    return False
        return True

def audit_reasoning_trace(steps_graph: Dict[str, List[str]]) -> bool:
    validator = ProofTreeValidator()
    for s_id, deps in steps_graph.items():
        validator.register_step(s_id, deps)
    return validator.validate_non_circularity()
