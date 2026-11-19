"""Static Single Assignment (SSA) form with phi-node placement."""
from typing import Dict, List, Tuple, Any

class SSAPhiNodeSynthesizer:
    def __init__(self) -> None:
        self.var_versions: Dict[str, int] = {}
        self.phi_nodes: Dict[str, List[Tuple[str, int]]] = {}

    def assign_variable(self, var_name: str) -> str:
        current = self.var_versions.get(var_name, 0) + 1
        self.var_versions[var_name] = current
        return f"{var_name}_{current}"

    def place_phi_node(self, block_id: str, var_name: str, incoming_versions: List[int]) -> str:
        phi_id = f"phi_{block_id}_{var_name}"
        self.phi_nodes[phi_id] = [(var_name, v) for v in incoming_versions]
        target = self.assign_variable(var_name)
        return f"{target} = PHI({', '.join([f'{var_name}_{v}' for v in incoming_versions])})"

def test_ssa() -> Dict[str, Any]:
    ssa = SSAPhiNodeSynthesizer()
    v1 = ssa.assign_variable("tensor_state")
    v2 = ssa.assign_variable("tensor_state")
    phi = ssa.place_phi_node("B1", "tensor_state", [1, 2])
    return {"v1": v1, "v2": v2, "phi": phi, "ssa_ready": True}
