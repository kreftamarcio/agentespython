"""BFT Quorum Engine."""
import hashlib
from typing import Dict, List, Set, Tuple

class BFTQuorum:
    def __init__(self, nodes: List[str]) -> None:
        self.nodes: Set[str] = set(nodes)
        self.f = (len(nodes) - 1) // 3

    def sign(self, node: str, h: str) -> str:
        return hashlib.sha256(f"{node}:{h}".encode("utf-8")).hexdigest()

    def check(self, h: str, votes: Dict[str, str]) -> Tuple[bool, int]:
        valid = 0
        for n, sig in votes.items():
            if n in self.nodes and sig == self.sign(n, h):
                valid += 1
        return valid >= (2 * self.f + 1), valid
