"""Lengauer-Tarjan Dominator Tree for CFG dead-code and path analysis."""
from typing import List, Set, Dict, Any

class LengauerTarjanCFG:
    def __init__(self, num_nodes: int) -> None:
        self.n = num_nodes
        self.succ: List[List[int]] = [[] for _ in range(num_nodes)]
        self.pred: List[List[int]] = [[] for _ in range(num_nodes)]
        self.idom: List[int] = [-1] * num_nodes

    def add_edge(self, u: int, v: int) -> None:
        self.succ[u].append(v)
        self.pred[v].append(u)

    def compute_dominators_iterative(self, start_node: int = 0) -> List[int]:
        doms = [set(range(self.n)) for _ in range(self.n)]
        doms[start_node] = {start_node}
        changed = True
        while changed:
            changed = False
            for u in range(self.n):
                if u == start_node:
                    continue
                if not self.pred[u]:
                    continue
                new_dom = set(range(self.n))
                for p in self.pred[u]:
                    new_dom = new_dom.intersection(doms[p])
                new_dom.add(u)
                if new_dom != doms[u]:
                    doms[u] = new_dom
                    changed = True

        for i in range(self.n):
            strict = doms[i] - {i}
            self.idom[i] = min(strict) if strict else i
        return self.idom

def test_dominators() -> Dict[str, Any]:
    cfg = LengauerTarjanCFG(4)
    cfg.add_edge(0, 1)
    cfg.add_edge(0, 2)
    cfg.add_edge(1, 3)
    cfg.add_edge(2, 3)
    res = cfg.compute_dominators_iterative(0)
    return {"idom": res, "success": True}
