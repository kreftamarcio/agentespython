"""Actor Mailbox Dispatcher implementation."""
import heapq
from typing import List, Tuple, Any, Optional

class ActorDispatcher:
    def __init__(self, cap: int = 50) -> None:
        self.box: List[Tuple[int, int, str, Any]] = []
        self.seq = 0
        self.cap = cap

    def send(self, to: str, msg: Any, prio: int = 10) -> bool:
        if len(self.box) >= self.cap:
            return False
        self.seq += 1
        heapq.heappush(self.box, (prio, self.seq, to, msg))
        return True

    def pop(self) -> Optional[Tuple[str, Any]]:
        if not self.box:
            return None
        _, _, to, msg = heapq.heappop(self.box)
        return to, msg
