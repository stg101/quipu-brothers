#!/usr/bin/env bash
# Crea/actualiza la infraestructura de GCP (Postgres privado en e2-micro).
# Prerrequisito: proyecto creado y enlazado a billing (ver infra/README.md).
set -euo pipefail
INFRA=$(cd "$(dirname "$0")" && pwd)
TF="terraform -chdir=$INFRA/terraform"

$TF init -input=false
$TF apply -input=false

echo
echo "Postgres listo (IP privada, sin exposición pública)."
echo "Siguiente:"
echo "  1) infra/tunnel.sh                       # túnel IAP -> localhost:55432"
echo "  2) cd app && npm install && npm run migrate"
echo "  3) python app/db/load.py                 # carga Medium"
