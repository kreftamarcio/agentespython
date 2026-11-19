"""Category Theory Monadic Pipeline."""
from typing import Any, Callable

class Either:
    def __init__(self, val: Any, ok: bool = True, err: str = "") -> None:
        self.val = val
        self.ok = ok
        self.err = err

    @classmethod
    def right(cls, v: Any) -> "Either":
        return cls(v, True)

    @classmethod
    def left(cls, e: str) -> "Either":
        return cls(None, False, e)

    def bind(self, fn: Callable[[Any], "Either"]) -> "Either":
        return fn(self.val) if self.ok else self
