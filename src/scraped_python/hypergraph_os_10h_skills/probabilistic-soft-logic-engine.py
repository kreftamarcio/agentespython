"""Probabilistic Soft Logic Engine."""

class PSL:
    @staticmethod
    def l_and(a: float, b: float) -> float:
        return max(0.0, a + b - 1.0)

    @staticmethod
    def l_or(a: float, b: float) -> float:
        return min(1.0, a + b)

    @staticmethod
    def satisfaction(head: float, body: float) -> float:
        return min(1.0, 1.0 - body + head)
