"""Neural ODE RK4 Integrator."""
from typing import Callable

class NeuralODEIntegrator:
    @staticmethod
    def rk4(x: float, t: float, dt: float, f: Callable[[float, float], float]) -> float:
        k1 = f(x, t)
        k2 = f(x + 0.5 * dt * k1, t + 0.5 * dt)
        k3 = f(x + 0.5 * dt * k2, t + 0.5 * dt)
        k4 = f(x + dt * k3, t + dt)
        return x + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
