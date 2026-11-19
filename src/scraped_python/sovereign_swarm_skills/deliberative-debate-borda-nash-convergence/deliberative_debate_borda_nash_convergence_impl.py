"""Deliberative debate payoff solver."""
from typing import List, Tuple, Dict, Any

class DebateConsensus:
    @staticmethod
    def best_welfare_strategy(payoffs: List[List[Tuple[float, float]]]) -> Tuple[int, int]:
        best = (0, 0)
        max_w = -1e9
        for r in range(len(payoffs)):
            for c in range(len(payoffs[0])):
                w = payoffs[r][c][0] + payoffs[r][c][1]
                if w > max_w:
                    max_w = w
                    best = (r, c)
        return best

def test_debate() -> Dict[str, Any]:
    matrix = [[(2.0, 2.0), (0.0, 1.0)], [(1.0, 0.0), (3.0, 3.0)]]
    strat = DebateConsensus.best_welfare_strategy(matrix)
    return {"strategy": strat, "cooperative": strat == (1, 1)}
