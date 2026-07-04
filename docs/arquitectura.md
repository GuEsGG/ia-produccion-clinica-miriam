# Documentación arquitectónica

## Arquitectura general

```text
Usuario / Paciente
   ↓
API FastAPI
   ↓
Agente cíclico estilo LangGraph
   ├── Memoria local / Redis futuro
   ├── Retrieval híbrido
   ├── Ranking / Re-ranking
   ├── Pipeline compatible con LangChain
   ├── Guardrails clínicos y seguridad
   ├── Adaptadores MCP
   └── Observabilidad local / LangSmith / Arize
```

## Componentes

### retrieval/
Integra búsqueda semántica local con TF-IDF y búsqueda keyword. En producción puede reemplazarse por pgvector, Milvus, Chroma, Pinecone o FAISS.

### ranking/
Implementa un re-ranker que combina score vectorial, score keyword, intención detectada y memoria conversacional.

### orquestacion/
Contiene memoria local y un pipeline compatible conceptualmente con LangChain. En producción se puede migrar a `Runnable`, `Chain` o herramientas LangChain.

### agente/
Modela el flujo iterativo estilo LangGraph. Controla intención, guardrails, retrieval, ranking, generación local y fallback.

### adaptadores_mcp/
Incluye un adaptador seguro de agenda. Valida `user_id`, servicio permitido y formato de fecha. En producción se agregaría autenticación por scopes, TLS, auditoría y tokens de corta duración.

### observabilidad/
Registra métricas locales: latencia, tokens aproximados, costo estimado, fallback, score de contexto y estado de trazas. Deja puntos de integración para LangSmith y Arize Phoenix.

### despliegue/
Incluye manifiestos Kubernetes y un script seguro para Cloud Run. El despliegue automático está desactivado para evitar costos accidentales.

## Métricas clave

| Métrica | Uso |
|---|---|
| Latencia | Medir experiencia del usuario |
| Context score | Validar calidad del retrieval/ranking |
| Iteraciones | Controlar razonamiento cíclico |
| Fallback | Detectar huecos de conocimiento |
| Escalamiento | Medir casos sensibles |
| Costo estimado | Mantener control financiero |
| Hallucination estimate | Evaluación inicial de respuestas sustentadas |

## Seguridad

- API key demo local.
- Sanitización básica por longitud.
- Detección de prompt injection.
- Guardrail clínico para señales de alarma.
- MCP con validación de argumentos.
- `.env` excluido de GitHub.
- Secret de Kubernetes separado.
- Modo pagado desactivado por defecto.
