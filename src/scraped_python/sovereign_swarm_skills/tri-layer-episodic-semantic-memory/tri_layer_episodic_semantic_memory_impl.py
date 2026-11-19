"""Tri-layer working, episodic and semantic memory system."""
from typing import List, Dict, Any

class TriMemory:
    def __init__(self, cap: int = 3) -> None:
        self.cap = cap
        self.working: List[str] = []
        self.episodic: List[str] = []
        self.semantic: Dict[str, float] = {}

    def push(self, item: str) -> None:
        if len(self.working) >= self.cap:
            self.episodic.append(self.working.pop(0))
        self.working.append(item)

    def set_concept(self, k: str, v: float) -> None:
        self.semantic[k] = v

def test_tri_mem() -> Dict[str, Any]:
    m = TriMemory(2)
    m.push("A")
    m.push("B")
    m.push("C")
    m.set_concept("token_cost", 0.0)
    return {"working": m.working, "episodic": m.episodic, "ok": len(m.episodic) == 1}
