"""Multi-Agent directed graph loop consensus and deadlock detector."""
from typing import List, Dict, Set, Any

class DirectedAgentGraph:
    def __init__(self, agents: List[str]) -> None:
        self.agents = agents
        self.edges: Dict[str, List[str]] = {a: [] for a in agents}

    def link(self, src: str, dst: str) -> None:
        self.edges[src].append(dst)

    def has_cycle(self) -> bool:
        visited: Set[str] = set()
        stack: Set[str] = set()
        for a in self.agents:
            if a not in visited and self._dfs(a, visited, stack):
                return True
        return False

    def _dfs(self, u: str, visited: Set[str], stack: Set[str]) -> bool:
        visited.add(u)
        stack.add(u)
        for v in self.edges.get(u, []):
            if v not in visited and self._dfs(v, visited, stack):
                return True
            if v in stack:
                return True
        stack.remove(u)
        return False

    @staticmethod
    def borda_poll(rankings: List[List[str]]) -> str:
        scores: Dict[str, int] = {}
        for r in rankings:
            for i, cand in enumerate(r):
                scores[cand] = scores.get(cand, 0) + (len(r) - 1 - i)
        return max(scores, key=scores.get)

def test_agent_graph() -> Dict[str, Any]:
    dag = DirectedAgentGraph(["A1", "A2", "A3"])
    dag.link("A1", "A2")
    dag.link("A2", "A3")
    no_cycle = not dag.has_cycle()
    dag.link("A3", "A1")
    has_cycle = dag.has_cycle()
    poll = dag.borda_poll([["X", "Y"], ["X", "Y"]])
    return {"acyclic_then_cyclic": no_cycle and has_cycle, "winner": poll, "ok": True}
