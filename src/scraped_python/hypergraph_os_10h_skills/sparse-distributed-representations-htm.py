"""Sparse Distributed Representations."""
import random
from typing import Set

class SDR:
    def __init__(self, size: int = 100, k: int = 5) -> None:
        self.size = size
        self.k = k

    def sample(self, seed: int) -> Set[int]:
        rng = random.Random(seed)
        return set(rng.sample(range(self.size), self.k))

    @staticmethod
    def overlap(s1: Set[int], s2: Set[int]) -> int:
        return len(s1.intersection(s2))
