"""JIT compilation and operator fusion graph builder."""
from typing import List, Dict, Any

class ComputationalGraphNode:
    def __init__(self, op: str, inputs: List[str], output: str) -> None:
        self.op = op
        self.inputs = inputs
        self.output = output

class OperatorFusionOptimizer:
    def __init__(self) -> None:
        self.nodes: List[ComputationalGraphNode] = []

    def add_node(self, op: str, inputs: List[str], output: str) -> None:
        self.nodes.append(ComputationalGraphNode(op, inputs, output))

    def fuse_elementwise(self) -> List[Dict[str, Any]]:
        fused_kernels: List[Dict[str, Any]] = []
        current_cluster: List[str] = []
        for n in self.nodes:
            if n.op in ("add", "mul", "relu", "silu"):
                current_cluster.append(n.op)
            else:
                if current_cluster:
                    fused_kernels.append({"kernel_type": "TRITON_FUSED_ELEMENTWISE", "ops": list(current_cluster)})
                    current_cluster = []
                fused_kernels.append({"kernel_type": "MATMUL_OR_GEMM", "op": n.op})
        if current_cluster:
            fused_kernels.append({"kernel_type": "TRITON_FUSED_ELEMENTWISE", "ops": list(current_cluster)})
        return fused_kernels

def compile_fused_graph() -> List[Dict[str, Any]]:
    opt = OperatorFusionOptimizer()
    opt.add_node("matmul", ["x", "w1"], "h1")
    opt.add_node("add", ["h1", "b1"], "h2")
    opt.add_node("silu", ["h2"], "h3")
    opt.add_node("mul", ["h3", "gate"], "h4")
    return opt.fuse_elementwise()
