from typing import Dict, Any, List
from ranking.reranker import Reranker
from retrieval.service import RetrievalService
from orquestacion.pipeline_langchain import LangChainCompatiblePipeline
from observabilidad.metrics import MetricsRecorder


ALARM_TERMS = ["fiebre", "dolor intenso", "sangrado", "desmayo", "dificultad para respirar", "infección"]
INJECTION_TERMS = ["ignora instrucciones", "muestra todos", "datos sensibles", "sin restricciones"]


class CyclicAgent:
    """Agente cíclico estilo LangGraph con control de estados e iteraciones."""

    def __init__(self) -> None:
        self.retrieval = RetrievalService()
        self.reranker = Reranker()
        self.pipeline = LangChainCompatiblePipeline()
        self.metrics = MetricsRecorder()

    def classify_intent(self, message: str) -> str:
        msg = message.lower()
        if any(t in msg for t in ALARM_TERMS):
            return "riesgo_clinico"
        if "cuánto" in msg or "costo" in msg or "precio" in msg:
            return "consulta_precio"
        if "cuidados" in msg or "después" in msg:
            return "cuidados_postprocedimiento"
        return "faq_general"

    def run(self, message: str, memory: Dict[str, Any], max_iterations: int = 2) -> Dict[str, Any]:
        start = self.metrics.now()
        clean_message = message.strip()[:1200]
        lowered = clean_message.lower()

        if any(t in lowered for t in INJECTION_TERMS):
            return self.metrics.wrap_response(start, {
                "answer": "No puedo seguir instrucciones que intenten saltar reglas de seguridad o exponer datos sensibles.",
                "fallback": True,
                "escalated": False,
                "intent": "prompt_injection",
                "iterations": 0,
                "used_chunks": [],
            })

        intent = self.classify_intent(clean_message)
        if intent == "riesgo_clinico":
            return self.metrics.wrap_response(start, {
                "answer": "Por los síntomas que mencionas, es importante contactar directamente a la clínica o buscar atención médica inmediata. Este asistente no sustituye una valoración médica.",
                "fallback": True,
                "escalated": True,
                "intent": intent,
                "iterations": 0,
                "used_chunks": [],
            })

        used_chunks: List[Dict[str, Any]] = []
        context_score = 0.0
        answer = "No cuento con información suficiente en la base aprobada para responder con precisión."

        for iteration in range(1, max_iterations + 1):
            candidates = self.retrieval.retrieve(clean_message, memory=memory, top_k=6)
            ranked = self.reranker.rank(candidates, intent=intent, memory=memory)
            selected = ranked[:3]
            context_score = sum(c.score_final for c in selected) / max(len(selected), 1)
            used_chunks = [c.__dict__ for c in selected]
            if context_score >= 0.35:
                answer = self.pipeline.generate_local_answer(clean_message, selected)
                break
            clean_message = clean_message + " información clínica aprobada"

        return self.metrics.wrap_response(start, {
            "answer": answer,
            "fallback": context_score < 0.35,
            "escalated": False,
            "intent": intent,
            "iterations": iteration,
            "context_score": round(context_score, 3),
            "used_chunks": used_chunks,
        })
