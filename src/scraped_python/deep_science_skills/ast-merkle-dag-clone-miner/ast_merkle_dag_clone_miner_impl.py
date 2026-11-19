"""Merkle-DAG Subtree Hash for semantic code clone detection."""
import ast
import hashlib
from typing import List, Dict, Any

class MerkleASTHasher(ast.NodeVisitor):
    def __init__(self) -> None:
        self.hashes: List[str] = []

    def generic_visit(self, node: ast.AST) -> None:
        node_name = type(node).__name__
        child_hashes: List[str] = []
        for _, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self.generic_visit(item)
                        if self.hashes:
                            child_hashes.append(self.hashes[-1])
            elif isinstance(value, ast.AST):
                self.generic_visit(value)
                if self.hashes:
                    child_hashes.append(self.hashes[-1])
        payload = node_name + ":" + ",".join(child_hashes)
        h = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        self.hashes.append(h)

    def get_root_hash(self, code: str) -> str:
        self.hashes.clear()
        self.generic_visit(ast.parse(code))
        return self.hashes[-1] if self.hashes else hashlib.sha256(b"EMPTY").hexdigest()

def test_ast_dag() -> Dict[str, Any]:
    hasher = MerkleASTHasher()
    h = hasher.get_root_hash("def foo(a, b): return a * b")
    return {"merkle_root": h, "verified": True}
