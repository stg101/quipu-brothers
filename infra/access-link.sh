#!/usr/bin/env bash
# Ejecutar de forma explícita: imprime un enlace que contiene una credencial.
set -euo pipefail
INFRA_DIR=$(cd "$(dirname "$0")" && pwd)
python3 - "$INFRA_DIR" <<'PY'
import json, subprocess, sys
from urllib.parse import quote

def output(name):
    return subprocess.check_output(['terraform', '-chdir=' + sys.argv[1] + '/terraform/demo',
                                    'output', '-raw', name], text=True).strip()

url = output('service_url')
if not url.startswith('https://'):
    raise SystemExit('El servicio aún no tiene una URL HTTPS desplegada.')
token = subprocess.check_output(['gcloud', 'secrets', 'versions', 'access', output('access_secret_version'),
    '--secret', output('access_secret'), '--project', output('project_id')], text=True).strip()
print(url.rstrip('/') + '/#access=' + quote(token, safe=''))
PY
