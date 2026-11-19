"""
pyarrow_high_density_ipc_router.py
Roteamento inter-processos com PyArrow Tables e zero cópia em memória compartilhada.
"""
from __future__ import annotations
import pyarrow as pa
from typing import List, Dict, Any

class PyArrowIPCRouter:
    __slots__ = ("schema", "batches")
    def __init__(self) -> None:
        self.schema = pa.schema([
            ("seq_id", pa.int64()),
            ("agent_name", pa.string()),
            ("cost_brl", pa.float64()),
            ("latency_ms", pa.float64())
        ])
        self.batches: list[pa.RecordBatch] = []

    def append_batch(self, seq_ids: list[int], agents: list[str], costs: list[float], latencies: list[float]) -> int:
        batch = pa.RecordBatch.from_arrays(
            [pa.array(seq_ids), pa.array(agents), pa.array(costs), pa.array(latencies)],
            schema=self.schema
        )
        self.batches.append(batch)
        return batch.num_rows

    def serialize_to_table(self) -> pa.Table:
        return pa.Table.from_batches(self.batches, schema=self.schema)
