"""Stigmergic Pheromone Field."""
from typing import Dict, Optional

class PheromoneField:
    def __init__(self, decay: float = 0.1) -> None:
        self.field: Dict[str, float] = {}
        self.decay = decay

    def deposit(self, path: str, val: float = 1.0) -> None:
        self.field[path] = self.field.get(path, 0.0) + val

    def decay_step(self) -> None:
        for k in list(self.field.keys()):
            v = self.field[k] * (1.0 - self.decay)
            if v < 1e-4:
                del self.field[k]
            else:
                self.field[k] = v

    def optimal(self) -> Optional[str]:
        return max(self.field.items(), key=lambda x: x[1])[0] if self.field else None
