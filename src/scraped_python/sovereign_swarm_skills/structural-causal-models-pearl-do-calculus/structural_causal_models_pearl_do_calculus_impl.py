"""Structural Causal Model DAG with do-calculus interventions."""
from typing import Dict, Callable, List, Any

class CausalDAG:
    def __init__(self) -> None:
        self.eqs: Dict[str, Callable[[Dict[str, float]], float]] = {}
        self.order: List[str] = []

    def add(self, name: str, eq: Callable[[Dict[str, float]], float]) -> None:
        self.eqs[name] = eq
        self.order.append(name)

    def evaluate(self, do_var: str, do_val: float, noise: Dict[str, float]) -> Dict[str, float]:
        st = dict(noise)
        for var in self.order:
            st[var] = do_val if var == do_var else self.eqs[var](st)
        return st

def test_causal() -> Dict[str, Any]:
    dag = CausalDAG()
    dag.add("Z", lambda s: s.get("u_z", 1.0))
    dag.add("X", lambda s: s["Z"] * 2.0)
    res = dag.evaluate("X", 5.0, {"u_z": 1.0})
    return {"x_val": res["X"], "intervened": res["X"] == 5.0}
