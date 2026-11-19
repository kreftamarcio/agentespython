"""Verifiable Merkle DAG State Machine."""
import hashlib
from typing import Dict, Any, List

class MerkleStateMachine:
    def __init__(self) -> None:
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.root = self._node("GENESIS", {}, [])

    def _node(self, act: str, d: Dict[str, Any], parents: List[str]) -> str:
        s = f"{act}:{sorted(d.items())}:{sorted(parents)}".encode("utf-8")
        h = hashlib.sha256(s).hexdigest()
        self.nodes[h] = {"act": act, "data": d, "parents": parents}
        return h

    def step(self, act: str, d: Dict[str, Any]) -> str:
        self.root = self._node(act, d, [self.root])
        return self.root
