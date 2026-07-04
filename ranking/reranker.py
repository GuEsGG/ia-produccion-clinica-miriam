from typing import List, Dict, Any
from retrieval.vector_store import Chunk


class Reranker:
    def rank(self, chunks: List[Chunk], intent: str, memory: Dict[str, Any]) -> List[Chunk]:
        service = str(memory.get("servicio_activo", "")).lower()
        for c in chunks:
            title = c.title.lower()
            text = c.text.lower()
            intent_bonus = 0.0
            if intent == "consulta_precio" and "precio" in title:
                intent_bonus = 0.25
            elif intent == "cuidados_postprocedimiento" and "cuidados" in title:
                intent_bonus = 0.25
            elif intent == "riesgo_clinico" and "señales de alarma" in title:
                intent_bonus = 0.35

            memory_bonus = 0.35 if service and (service in title or service in text) else 0.0
            c.score_final = min(1.0, 0.40 * c.score_vector + 0.35 * c.score_keyword + intent_bonus + memory_bonus)
        return sorted(chunks, key=lambda x: x.score_final, reverse=True)
