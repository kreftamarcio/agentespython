"""CPython Free-Threaded memory manager simulating biased reference counting."""
from typing import Dict, Any, List

class BiasedReferenceObject:
    def __init__(self, owner_thread_id: int) -> None:
        self.owner_thread = owner_thread_id
        self.ref_local = 1
        self.ref_shared = 0

    def incref(self, current_thread_id: int) -> None:
        if current_thread_id == self.owner_thread:
            self.ref_local += 1
        else:
            self.ref_shared += 1

    def decref(self, current_thread_id: int) -> int:
        if current_thread_id == self.owner_thread:
            self.ref_local -= 1
        else:
            self.ref_shared -= 1
        return self.ref_local + self.ref_shared

class ThreadLocalMimallocPool:
    def __init__(self, thread_id: int) -> None:
        self.thread_id = thread_id
        self.allocated_blocks: List[BiasedReferenceObject] = []

    def allocate(self) -> BiasedReferenceObject:
        obj = BiasedReferenceObject(self.thread_id)
        self.allocated_blocks.append(obj)
        return obj

def test_freethreaded_allocation() -> Dict[str, Any]:
    pool = ThreadLocalMimallocPool(thread_id=101)
    obj = pool.allocate()
    obj.incref(101)
    obj.incref(102)
    total_refs = obj.decref(101)
    return {"owner": obj.owner_thread, "active_refs": total_refs, "no_gil_ready": True}
