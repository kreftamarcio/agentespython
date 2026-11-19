"""Tensor parallelism shard allocator for ColumnParallel and RowParallel layers."""
from typing import Tuple, Dict, Any

class TensorParallelPartition:
    def __init__(self, world_size: int = 4) -> None:
        self.world_size = world_size

    def partition_column_parallel(self, in_features: int, out_features: int) -> Tuple[int, int]:
        return in_features, out_features // self.world_size

    def partition_row_parallel(self, in_features: int, out_features: int) -> Tuple[int, int]:
        return in_features // self.world_size, out_features

def calculate_tp_dimensions() -> Dict[str, Any]:
    tp = TensorParallelPartition(world_size=8)
    col_shape = tp.partition_column_parallel(4096, 11008)
    row_shape = tp.partition_row_parallel(11008, 4096)
    return {"col_shard": col_shape, "row_shard": row_shape, "collective_op": "NCCL_ALLREDUCE"}
