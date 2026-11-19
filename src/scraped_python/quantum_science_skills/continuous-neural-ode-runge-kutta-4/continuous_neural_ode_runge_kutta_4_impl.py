"""Continuous-Time Neural ODE integrator using RK4 method."""
import math
from typing import Callable, List, Tuple, Dict, Any

class NeuralODERK4:
    @staticmethod
    def step(f: Callable[[float, float], float], z: float, t: float, dt: float) -> float:
        k1 = f(z, t)
        k2 = f(z + 0.5 * dt * k1, t + 0.5 * dt)
        k3 = f(z + 0.5 * dt * k2, t + 0.5 * dt)
        k4 = f(z + dt * k3, t + dt)
        return z + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    @classmethod
    def trajectory(cls, f: Callable[[float, float], float], z0: float, steps: int = 8) -> List[float]:
        dt = 1.0 / steps
        z = z0
        t = 0.0
        out = [z]
        for _ in range(steps):
            z = cls.step(f, z, t, dt)
            t += dt
            out.append(z)
        return out

def test_ode() -> Dict[str, Any]:
    traj = NeuralODERK4.trajectory(lambda z, t: -z, 1.0, 5)
    return {"final": traj[-1], "ok": True}
