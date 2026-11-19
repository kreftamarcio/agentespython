"""Bellman Value Iteration for discrete agent MDP."""
from typing import List, Dict, Any

class BellmanMDP:
    @staticmethod
    def iterate(rewards: List[float], gamma: float = 0.9, iters: int = 15) -> List[float]:
        n = len(rewards)
        v = [0.0] * n
        for _ in range(iters):
            new_v = [0.0] * n
            for s in range(n):
                stay = rewards[s] + gamma * v[s]
                forward = rewards[s] + gamma * v[min(s + 1, n - 1)]
                new_v[s] = max(stay, forward)
            v = new_v
        return v

def test_mdp() -> Dict[str, Any]:
    r = [0.0, 1.0, 5.0]
    vals = BellmanMDP.iterate(r, 0.8, 10)
    return {"v_opt": vals, "converged": vals[2] > vals[0]}
