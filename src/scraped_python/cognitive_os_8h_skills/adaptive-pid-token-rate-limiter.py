"""Adaptive PID Token Rate Limiter."""

class PIDRateLimiter:
    def __init__(self, kp: float = 0.5, ki: float = 0.1, kd: float = 0.05, target: float = 100.0) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.acc = 0.0
        self.prev = 0.0

    def adjust(self, current: float, dt: float = 1.0) -> float:
        err = self.target - current
        self.acc += err * dt
        der = (err - self.prev) / dt if dt > 0 else 0.0
        self.prev = err
        return (self.kp * err) + (self.ki * self.acc) + (self.kd * der)
