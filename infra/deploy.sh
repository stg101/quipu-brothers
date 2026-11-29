#!/usr/bin/env bash
# Patrón cines/infra: base con Terraform, Docker, y apply del servicio.
# Por defecto solo planifica. --apply crea recursos y sube el corpus al bucket privado.
set -euo pipefail

INFRA_DIR=$(cd "$(dirname "$0")" && pwd)
PROJECT_ROOT=$(dirname "$INFRA_DIR")
TF=(terraform "-chdir=$INFRA_DIR/terraform/demo")
ACTION=${1:---plan}
ROTATE=${2:-}
if [[ "$ACTION" != "--plan" && "$ACTION" != "--apply" ]] || [[ -n "$ROTATE" && "$ROTATE" != "--rotate-token" ]]; then
  printf 'Uso: infra/deploy.sh [--plan | --apply [--rotate-token]]\n' >&2
  exit 2
fi
for tool in terraform gcloud docker python3; do
  command -v "$tool" >/dev/null || { printf 'Falta %s\n' "$tool" >&2; exit 1; }
done
if [[ ! -f "$INFRA_DIR/terraform/demo/terraform.tfvars" && -z "${TF_VAR_project_id:-}" ]]; then
  printf 'Configura project_id en infra/terraform/demo/terraform.tfvars o TF_VAR_project_id. Ver infra/README.md.\n' >&2
  exit 1
fi
"${TF[@]}" init -input=false
if [[ "$ACTION" == "--plan" ]]; then
  "${TF[@]}" plan -input=false
  exit
fi

# Comprobar corpus antes de crear recursos. No se descarga ni copia material nuevo.
python3 - "$PROJECT_ROOT" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1]) / 'recursos/oficiales/data'
for relative in ('medium/quipus.sqlite', 'modelo-huanuco/cords.csv'):
    if not (root / relative).is_file():
        raise SystemExit(f'Falta el corpus oficial local: {relative}')
PY

printf 'Preparando recursos base de Quipu Brothers.\n'
"${TF[@]}" apply -input=false -auto-approve \
  -target=google_artifact_registry_repository.demo \
  -target=google_storage_bucket_iam_member.reader \
  -target=google_secret_manager_secret_iam_member.reader
PROJECT_ID=$("${TF[@]}" output -raw project_id)
REGISTRY=$("${TF[@]}" output -raw registry)
BUCKET=$("${TF[@]}" output -raw bucket)
ACCESS_SECRET=$("${TF[@]}" output -raw access_secret)

SECRET_VERSION=$(gcloud secrets versions list "$ACCESS_SECRET" --project "$PROJECT_ID" \
  --filter='state=ENABLED' --sort-by='~createTime' --limit=1 --format='value(name)')
if [[ -z "$SECRET_VERSION" || "$ROTATE" == "--rotate-token" ]]; then
  # El token no pasa por argumentos, Terraform, archivos del repo ni salida del script.
  SECRET_VERSION=$(python3 -c 'import secrets; print(secrets.token_urlsafe(48), end="")' | \
    gcloud secrets versions add "$ACCESS_SECRET" --project "$PROJECT_ID" --data-file=- --format='value(name)')
fi
SECRET_VERSION=${SECRET_VERSION##*/}
if [[ ! "$SECRET_VERSION" =~ ^[0-9]+$ ]]; then
  printf 'No se pudo resolver una versión numérica del secreto.\n' >&2
  exit 1
fi

printf 'Actualizando los dos recursos del corpus en el bucket privado.\n'
gcloud storage cp "$PROJECT_ROOT/recursos/oficiales/data/medium/quipus.sqlite" "gs://$BUCKET/medium/quipus.sqlite"
gcloud storage cp "$PROJECT_ROOT/recursos/oficiales/data/modelo-huanuco/cords.csv" "gs://$BUCKET/modelo-huanuco/cords.csv"

AUTH_DIR=$(mktemp -d)
trap 'rm -rf -- "$AUTH_DIR"' EXIT
export DOCKER_CONFIG="$AUTH_DIR"
REGISTRY_HOST=${REGISTRY%%/*}
gcloud auth print-access-token --project "$PROJECT_ID" | \
  docker login -u oauth2accesstoken --password-stdin "https://$REGISTRY_HOST"
TAG=$(date -u +%Y%m%d-%H%M%S)
IMAGE="$REGISTRY/demo:$TAG"
docker build --platform linux/amd64 -f "$INFRA_DIR/Dockerfile" -t "$IMAGE" "$PROJECT_ROOT"
docker push "$IMAGE"
IMAGE_DIGEST=$(docker inspect --format '{{index .RepoDigests 0}}' "$IMAGE")
if [[ "$IMAGE_DIGEST" != "$REGISTRY/"*@sha256:* ]]; then
  printf 'No se pudo verificar el digest de la imagen subida.\n' >&2
  exit 1
fi

# Persistir referencias, NO credenciales. Evita que un plan futuro vea image="" y borre el servicio.
python3 - "$PROJECT_ROOT" "$IMAGE_DIGEST" "$SECRET_VERSION" <<'PY'
import hashlib, json, sys
from pathlib import Path
root, image, version = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
hasher = hashlib.sha256()
for relative in ('medium/quipus.sqlite', 'modelo-huanuco/cords.csv'):
    hasher.update(relative.encode())
    hasher.update((root / 'recursos/oficiales/data' / relative).read_bytes())
target = root / 'infra/terraform/demo/deployment.auto.tfvars.json'
temporary = target.with_suffix('.tmp')
temporary.write_text(json.dumps({'image': image, 'access_secret_version': version,
                                 'corpus_revision': hasher.hexdigest()}, indent=2) + '\n')
temporary.replace(target)
PY

"${TF[@]}" apply -input=false -auto-approve
printf 'Servicio desplegado: '
"${TF[@]}" output -raw service_url
printf '\nEl enlace de acceso se obtiene con infra/access-link.sh; trátalo como credencial.\n'
