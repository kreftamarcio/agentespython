"""
vector_cache_quantized_hnsw.py
Índice vetorial ultraleve em memória com quantização linear int8 para zero custo de infraestrutura.
"""
from __future__ import annotations
import math
from typing import List, Tuple

class Int8VectorQuantizer:
    @staticmethod
    def quantize(vec: list[float]) -> tuple[list[int], float, float]:
        min_v = min(vec)
        max_v = max(vec)
        scale = (max_v - min_v) / 255.0 if max_v != min_v else 1.0
        q = [int((x - min_v) / scale) - 128 for x in vec]
        return q, min_v, scale

    @staticmethod
    def cosine_similarity(q1: list[int], q2: list[int]) -> float:
        dot = sum(a * b for a, b in zip(q1, q2))
        norm1 = math.sqrt(sum(a * a for a in q1))
        norm2 = math.sqrt(sum(b * b for b in q2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
