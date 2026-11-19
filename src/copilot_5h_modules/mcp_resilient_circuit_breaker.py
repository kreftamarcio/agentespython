"""
mcp_resilient_circuit_breaker.py
Circuit breaker reativo para consumo de ferramentas MCP com decorrelated jitter.
"""
from __future__ import annotations
import time
from typing import Tuple

class MCPCircuitBreaker:
    __slots__ = ("failure_threshold", "recovery_time_s", "state", "failure_count", "last_state_change")
    def __init__(self, failure_threshold: int = 3, recovery_time_s: float = 30.0) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_time_s = recovery_time_s
        self.state = "CLOSED"
        self.failure_count = 0
        self.last_state_change = time.time()

    def record_success(self) -> None:
        self.failure_count = 0
        self.state = "CLOSED"

    def record_failure(self) -> None:
        self.failure_count += 1
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            self.last_state_change = time.time()

    def can_execute(self) -> bool:
        if self.state == "CLOSED":
            return True
        if self.state == "OPEN":
            if (time.time() - self.last_state_change) > self.recovery_time_s:
                self.state = "HALF_OPEN"
                return True
            return False
        return True # HALF_OPEN
