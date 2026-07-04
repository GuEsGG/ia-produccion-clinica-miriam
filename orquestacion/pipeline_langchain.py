from typing import Dict, Any, List
from retrieval.vector_store import Chunk


class LangChainCompatiblePipeline:
    """Pipeline compatible conceptualmente con LangChain.

    Para mantener la PoC sin costo y ligera no se fuerza una dependencia externa.
    En producción, cada método puede mapearse a Runnable, Tool o Chain.
    """

    def build_prompt(self, question: str, chunks: List[Chunk]) -> str:
        context = "\n".join([f"[{c.chunk_id}] {c.title}: {c.text}" for c in chunks])
        return (
            "Eres un asistente de la Clínica Miriam. Responde solo con el contexto aprobado. "
            "No diagnostiques ni prometas resultados.\n\n"
            f"Contexto:\n{context}\n\nPregunta: {question}\nRespuesta:"
        )

    def generate_local_answer(self, question: str, chunks: List[Chunk]) -> str:
        if not chunks:
            return "No cuento con información suficiente en la base aprobada para responder con precisión."
        best = chunks[0]
        return f"Con base en la información aprobada: {best.text}"
