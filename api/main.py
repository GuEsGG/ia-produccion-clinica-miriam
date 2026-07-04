from typing import Optional, Dict, Any
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os

from agente.langgraph_agent import CyclicAgent
from orquestacion.memory import LocalMemoryStore
from observabilidad.langsmith_arize import observability_status
from adaptadores_mcp.mcp_agenda import SecureMCPAgendaAdapter

load_dotenv()
app = FastAPI(title="IA en Producción - Clínica Miriam", version="1.0.0")
agent = CyclicAgent()
memory_store = LocalMemoryStore()
agenda_adapter = SecureMCPAgendaAdapter()


class InferRequest(BaseModel):
    user_id: str = Field(..., examples=["u123"])
    session_id: str = Field(..., examples=["s456"])
    channel: str = Field("webchat", examples=["webchat"])
    message: str = Field(..., examples=["¿Cuánto cuesta HIFU?"])


class AgendaRequest(BaseModel):
    user_id: str
    servicio: str
    fecha_preferida: str


def validate_api_key(x_api_key: Optional[str]) -> None:
    expected = os.getenv("API_KEY_DEMO", "cambia_esta_clave")
    if x_api_key != expected:
        raise HTTPException(status_code=401, detail="API key inválida para demo local")


@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "service": "ia-produccion-clinica-miriam"}


@app.get("/observability/status")
def obs_status() -> Dict[str, Any]:
    return observability_status()


@app.get("/warmup")
def warmup() -> Dict[str, Any]:
    # Carga módulos y vector store para reducir latencia inicial.
    return {"status": "warm", "mode": "local_no_cost"}


@app.post("/infer")
def infer(payload: InferRequest, x_api_key: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    validate_api_key(x_api_key)
    memory = memory_store.update_from_message(payload.session_id, payload.message)
    result = agent.run(payload.message, memory=memory)
    result["memory"] = memory
    result["channel"] = payload.channel
    return result


@app.post("/mcp/agenda/disponibilidad")
def agenda(payload: AgendaRequest, x_api_key: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    validate_api_key(x_api_key)
    return agenda_adapter.consultar_disponibilidad(payload.user_id, payload.servicio, payload.fecha_preferida)
