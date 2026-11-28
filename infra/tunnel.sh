#!/usr/bin/env bash
# Abre un túnel IAP a Postgres: localhost:55432 -> VM postgres:5432.
# Dejalo corriendo en una terminal mientras migrás / cargás / consultás.
set -euo pipefail
INFRA=$(cd "$(dirname "$0")" && pwd)
TF="terraform -chdir=$INFRA/terraform"

PROJECT=$($TF output -raw project_id)
ZONE="${ZONE:-$($TF output -raw postgres_zone)}"
LPORT="${LPORT:-55432}"

echo "Túnel IAP: localhost:$LPORT -> postgres:5432  (Ctrl-C para cerrar)"
exec gcloud compute ssh postgres \
  --project "$PROJECT" --zone "$ZONE" --tunnel-through-iap \
  -- -L "$LPORT:localhost:5432" -N
