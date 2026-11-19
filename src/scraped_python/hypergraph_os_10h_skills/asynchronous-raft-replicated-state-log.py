"""Asynchronous Raft State Log."""
from typing import List, Tuple

class RaftLog:
    def __init__(self) -> None:
        self.term = 0
        self.entries: List[Tuple[int, str]] = []

    def append(self, t: int, cmd: str) -> bool:
        if t < self.term: return False
        self.term = t
        self.entries.append((t, cmd))
        return True
