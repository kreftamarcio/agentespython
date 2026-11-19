"""MCTS node explorer with UCT score calculation."""
import math
from typing import Dict, Any

class MCTSReasoningNode:
    def __init__(self, state_text: str, visit_count: int = 1, total_value: float = 0.8) -> None:
        self.state = state_text
        self.n = visit_count
        self.w = total_value

    def compute_uct(self, parent_n: int, c_param: float = 1.414) -> float:
        q = self.w / float(self.n)
        u = c_param * math.sqrt(math.log(parent_n) / float(self.n))
        return round(q + u, 4)

def evaluate_mcts_step() -> Dict[str, Any]:
    node = MCTSReasoningNode("Deduce prime factorization step 1", visit_count=5, total_value=4.2)
    score = node.compute_uct(parent_n=25)
    return {"uct_score": score, "explored_ratio": node.w / node.n, "search_policy": "MCTS_UCT"}
