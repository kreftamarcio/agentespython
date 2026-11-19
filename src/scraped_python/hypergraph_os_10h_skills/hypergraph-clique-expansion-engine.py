"""Hypergraph Clique Expansion Engine."""
from typing import Dict, Set

class HypergraphEngine:
    def __init__(self) -> None:
        self.edges: Dict[str, Set[str]] = {}

    def add_edge(self, eid: str, nodes: Set[str]) -> None:
        self.edges[eid] = set(nodes)

    def to_clique(self) -> Dict[str, Set[str]]:
        adj: Dict[str, Set[str]] = {}
        for edge_nodes in self.edges.values():
            nl = list(edge_nodes)
            for i, u in enumerate(nl):
                adj.setdefault(u, set())
                for j, v in enumerate(nl):
                    if i != j:
                        adj[u].add(v)
        return adj
