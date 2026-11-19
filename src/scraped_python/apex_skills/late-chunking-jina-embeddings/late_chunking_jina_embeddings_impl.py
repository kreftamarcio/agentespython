"""Late chunking token-level pooling over global contextual spans."""
from typing import List, Dict, Any

class LateChunkingProcessor:
    def pool_span(self, token_embeddings: List[List[float]], start_idx: int, end_idx: int) -> List[float]:
        span = token_embeddings[start_idx:end_idx]
        if not span:
            return []
        dim = len(span[0])
        pooled = [sum(vec[d] for vec in span) / len(span) for d in range(dim)]
        return [round(v, 4) for v in pooled]

def extract_contextual_chunks() -> Dict[str, Any]:
    processor = LateChunkingProcessor()
    doc_vectors = [[0.1 * i, 0.2 * i] for i in range(10)]
    chunk_1 = processor.pool_span(doc_vectors, 0, 5)
    chunk_2 = processor.pool_span(doc_vectors, 5, 10)
    return {"chunk_1": chunk_1, "chunk_2": chunk_2, "strategy": "LATE_CHUNKING_GLOBAL_AWARE"}
