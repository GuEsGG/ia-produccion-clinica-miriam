from typing import Dict, Any
import time


class LocalMemoryStore:
    """Memoria en proceso para demo sin costo. En producción: Redis/Postgres."""

    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, Any]] = {}

    def get(self, session_id: str) -> Dict[str, Any]:
        return self._store.get(session_id, {}).copy()

    def update_from_message(self, session_id: str, message: str) -> Dict[str, Any]:
        state = self._store.get(session_id, {})
        msg = message.lower()
        if "hifu" in msg:
            state["servicio_activo"] = "HIFU"
        elif "botox" in msg or "toxina" in msg:
            state["servicio_activo"] = "Botox"
        elif "consulta" in msg:
            state["servicio_activo"] = "Consulta"
        state["updated_at"] = time.time()
        self._store[session_id] = state
        return state.copy()
