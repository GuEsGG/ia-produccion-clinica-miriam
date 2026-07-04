#!/usr/bin/env bash
set -euo pipefail

echo "Este script está en modo seguro. No despliega automáticamente para evitar cargos accidentales."
echo "Cuando quieras desplegar, revisa costos, crea presupuesto y ejecuta manualmente:"
cat <<'CMD'
gcloud run deploy ia-produccion-clinica-miriam \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ENABLE_PAID_LLM=false,ENVIRONMENT=production,API_KEY_DEMO=cambia_esta_clave \
  --memory 1Gi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 1 \
  --concurrency 1
CMD
