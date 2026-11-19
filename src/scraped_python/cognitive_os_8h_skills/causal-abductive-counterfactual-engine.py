"""Abductive Logic Engine."""
from typing import Dict, List, Set

class AbductiveEngine:
    def __init__(self) -> None:
        self.rules: Dict[str, List[List[str]]] = {}

    def rule(self, head: str, body: List[str]) -> None:
        self.rules.setdefault(head, []).append(body)

    def abduce(self, goal: str) -> List[Set[str]]:
        if goal not in self.rules:
            return [{goal}]
        res: List[Set[str]] = []
        for b in self.rules[goal]:
            sub: List[Set[str]] = [set()]
            for item in b:
                item_exps = self.abduce(item)
                sub = [s.union(e) for s in sub for e in item_exps]
            res.extend(sub)
        return res
