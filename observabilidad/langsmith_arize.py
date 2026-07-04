from typing import Dict, Any
import os


def observability_status() -> Dict[str, Any]:
    return {
        "langsmith_enabled": os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true",
        "langsmith_project": os.getenv("LANGCHAIN_PROJECT", "ia-produccion-clinica-miriam"),
        "phoenix_endpoint_configured": bool(os.getenv("PHOENIX_COLLECTOR_ENDPOINT", "")),
        "mode": "local_metrics_by_default",
        "note": "En producción se enviarían trazas a LangSmith y Arize Phoenix/OpenTelemetry.",
    }
