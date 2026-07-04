from typing import Dict, Any
import re
import uuid


class SecureMCPAgendaAdapter:
    """Adaptador MCP demo para herramienta de agenda.

    En producción este módulo validaría tokens, scopes, TLS y llamaría a una API real.
    """

    allowed_services = {"HIFU", "Botox", "Consulta", "Valoración bariátrica"}

    def validate_user_id(self, user_id: str) -> bool:
        if user_id.startswith("u"):
            return True
        try:
            uuid.UUID(user_id)
            return True
        except ValueError:
            return False

    def consultar_disponibilidad(self, user_id: str, servicio: str, fecha_preferida: str) -> Dict[str, Any]:
        if not self.validate_user_id(user_id):
            return {"ok": False, "error": "usuario_id inválido"}
        if servicio not in self.allowed_services:
            return {"ok": False, "error": "servicio no permitido"}
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", fecha_preferida):
            return {"ok": False, "error": "fecha inválida"}
        return {
            "ok": True,
            "tool": "agenda",
            "servicio": servicio,
            "opciones": [
                {"fecha": fecha_preferida, "hora": "12:00"},
                {"fecha": fecha_preferida, "hora": "17:00"},
            ],
        }
