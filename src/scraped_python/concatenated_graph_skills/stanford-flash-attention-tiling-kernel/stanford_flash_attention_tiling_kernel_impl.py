"""FlashAttention block SRAM memory planner."""
from typing import Tuple, Dict, Any

class FlashAttentionMemoryPlanner:
    def __init__(self, sram_bytes: int = 65536, head_dim: int = 64) -> None:
        self.sram = sram_bytes
        self.d = head_dim

    def plan_blocks(self) -> Tuple[int, int]:
        row_bytes = self.d * 2
        block_c = min(128, self.sram // (4 * row_bytes))
        block_r = min(64, self.sram // (4 * row_bytes))
        return max(16, block_r), max(16, block_c)

def test_flash_planner() -> Dict[str, Any]:
    planner = FlashAttentionMemoryPlanner(32768, 64)
    br, bc = planner.plan_blocks()
    return {"br": br, "bc": bc, "sound": br >= 16 and bc >= 16}
