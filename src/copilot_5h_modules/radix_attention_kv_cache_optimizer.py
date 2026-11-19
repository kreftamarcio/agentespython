"""
radix_attention_kv_cache_optimizer.py
Otimizador de prefixos de KV-Cache com Radix Tree para modelos de fronteira.
"""
from __future__ import annotations
import math
from typing import Dict, List, Optional

class RadixKVCacheNode:
    __slots__ = ("prefix_tokens", "children", "tensor_ref", "hit_count")
    def __init__(self, prefix_tokens: list[int], tensor_ref: Optional[str] = None) -> None:
        self.prefix_tokens = prefix_tokens
        self.children: dict[int, RadixKVCacheNode] = {}
        self.tensor_ref = tensor_ref
        self.hit_count = 0

class RadixAttentionCache:
    def __init__(self, max_nodes: int = 10000) -> None:
        self.root = RadixKVCacheNode([])
        self.max_nodes = max_nodes
        self.total_queries = 0
        self.total_hits = 0

    def query_or_insert(self, token_seq: list[int]) -> tuple[int, float]:
        self.total_queries += 1
        curr = self.root
        matched_tokens = 0
        for tok in token_seq:
            if tok in curr.children:
                curr = curr.children[tok]
                matched_tokens += 1
                curr.hit_count += 1
            else:
                curr.children[tok] = RadixKVCacheNode([tok], tensor_ref=f"tensor_ptr_{tok}")
                curr = curr.children[tok]
        if matched_tokens > 0:
            self.total_hits += 1
        hit_ratio = (matched_tokens / max(1, len(token_seq))) * 100.0
        return matched_tokens, round(hit_ratio, 2)
