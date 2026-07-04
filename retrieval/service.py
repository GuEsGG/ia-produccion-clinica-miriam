from typing import List, Dict, Any
from retrieval.vector_store import LocalVectorStore, Chunk


class RetrievalService:
    def __init__(self) -> None:
        self.store = LocalVectorStore()

    def retrieve(self, query: str, memory: Dict[str, Any], top_k: int = 6) -> List[Chunk]:
        active_service = str(memory.get("servicio_activo", ""))
        expanded_query = f"{query} {active_service}" if active_service and active_service.lower() not in query.lower() else query
        return self.store.hybrid_search(expanded_query, top_k=top_k)
