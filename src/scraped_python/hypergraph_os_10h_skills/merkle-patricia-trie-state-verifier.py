"""Merkle Patricia Trie Verifier."""
import hashlib
from typing import Dict

class MPTVerifier:
    def __init__(self) -> None:
        self.store: Dict[str, str] = {}

    def put(self, path: str, val: str) -> str:
        h = hashlib.sha256(f"LEAF:{path}:{val}".encode("utf-8")).hexdigest()
        self.store[h] = val
        return h

    def verify(self, h: str, expected: str) -> bool:
        return self.store.get(h) == expected
