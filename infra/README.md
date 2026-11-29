# Presentación pública sin token

El despliegue usa `public_presentation = true` por defecto. Abre con la URL normal, sin sesión ni token. No monta el bucket del corpus ni carga su SQLite: las API antiguas sirven resúmenes derivados en `recursos/equipo/notas/datos/presentacion-publica/`. Se conservan los totales y conteos; se omiten los inventarios individuales. Para regenerarlos con acceso autorizado: `python3 app/demo/build_public_summaries.py`.

El bucket existente permanece privado. Las instrucciones de token, montaje y vencimiento que siguen corresponden exclusivamente al modo privado opcional (`public_presentation = false`).

# infra — demo completa de Quipu Brothers en GCP

Sigue la organización de `/home/santiago/experiments/cines/infra`: Terraform para los recursos, Docker para la aplicación y un script de despliegue. La implementación se escribió para esta demo; no importa estado, secretos ni recursos de `cines`. El código de investigación y la interfaz se conservan.

```text
Enlace con fragmento secreto
          │
          ▼
Cloud Run: sesión → React compilado + API Python
          │                    │
          ▼                    ▼
Secret Manager           Bucket privado, solo lectura
                         medium/quipus.sqlite
                         modelo-huanuco/cords.csv
```

La aplicación completa se sirve desde una sola URL. Conserva el explorador de 52 coincidencias y los gráficos auditados. No necesita Postgres, una VM ni Netlify. El corpus se copia desde el volumen privado a almacenamiento efímero de la instancia para que SQLite funcione con archivos locales; no se modifica la fuente.

## Recursos y aislamiento

- Un servicio Cloud Run: 1 CPU, 512 MiB, concurrencia8, mínimo0 y máximo2 instancias. Escala a cero; no se promete costo cero: hay posibles cargos de ejecución, almacenamiento y transferencia.
- Un repositorio privado de Artifact Registry, un bucket con acceso público prohibido, una cuenta de servicio y un secreto de acceso.
- La cuenta del servicio solo recibe lectura de objetos de ese bucket y lectura de ese secreto. La imagen no contiene el corpus.
- El proyecto GCP debe existir y tener billing habilitado. Los scripts no crean proyectos, no cambian billing y no modifican `cines`.
- El módulo vive en `terraform/demo/` para evitar cargar el `terraform.tfvars` antiguo de `terraform/`. Su estado local y variables de despliegue no se versionan. Guardar una copia privada del estado si se cambia de equipo de despliegue.

## Acceso por enlace

El enlace tiene esta forma:

```text
https://SERVICIO.run.app/#access=TOKEN
```

El fragmento `#access=...` no se envía al servidor en la petición de la página. Un pequeño script lo retira de la barra y lo intercambia por una sesión mediante `POST /auth/session`. El servidor comprueba una cookie firmada, `HttpOnly`, `Secure` y `SameSite=Lax`, antes de entregar el frontend o cualquier `/api/*`. El secreto no se incluye en JavaScript compilado ni en Terraform; los logs de la aplicación omiten URLs, cookies y cuerpos.

La sesión dura como máximo6horas y nunca sobrepasa el vencimiento global. Cambiar el token invalida las sesiones anteriores en la nueva revisión. Cualquier persona con el enlace puede compartirlo: se trata de una credencial de acceso, no de una identidad personal.

Cloud Run permite invocaciones HTTP públicas para que el jurado no necesite una cuenta Google; **la autenticación la aplica el servidor**. Solo `/healthz` y el script de acceso son públicos y no entregan datos. El bucket permanece privado. No hay ruta para descargar SQLite, el directorio del corpus ni el repositorio.

## Uso autorizado del corpus

El bucket y el enlace se destinan al equipo y jurado durante el evento, conforme a `BASES.md` §8. No convierten el dataset en público ni autorizan compartirlo fuera del evento. El vencimiento por defecto es **2026-11-30T23:59:59Z**. Extender el acceso requiere revisar la autorización de la organización; al terminar el uso permitido se deben retirar las copias alojadas. El token limita el acceso, pero no impide que un visitante autorizado copie respuestas que puede leer.

## Preparación

Requisitos: Terraform1.5+, Docker, gcloud, Python3.11+ y las credenciales GCP necesarias para el proyecto elegido. Terraform usa Application Default Credentials; gcloud usa la cuenta activa. Configurar ambos con una cuenta autorizada para ese proyecto.

```sh
gcloud auth login
gcloud auth application-default login
cp infra/terraform/demo/terraform.tfvars.example infra/terraform/demo/terraform.tfvars
# Editar project_id y comprobar región y vencimiento.
```

El operador necesita permisos para habilitar APIs y administrar los recursos declarados (Cloud Run, bucket/IAM, Artifact Registry, cuenta de servicio y Secret Manager). No se crean llaves de cuenta de servicio.

## Revisar y desplegar

```sh
# No crea recursos: inicializa Terraform y muestra el plan.
infra/deploy.sh --plan

# Crea la base, prepara un secreto si no existe, sube SOLO los dos archivos
# requeridos al bucket privado, construye/sube la imagen y despliega Cloud Run.
infra/deploy.sh --apply

# Imprime el enlace con su credencial. Compartirlo solo con visitantes autorizados.
infra/access-link.sh
```

El script conserva la imagen por digest, la versión numérica del secreto y un hash del corpus en `terraform/demo/deployment.auto.tfvars.json`, ignorado por Git. Así un plan posterior no interpreta la imagen como vacía y no intenta retirar el servicio. Si cambia el corpus, su hash provoca una nueva revisión que vuelve a cargarlo. Los contenidos del corpus y el valor del token nunca entran en Terraform.

```sh
# Renovar el enlace e invalidar las sesiones previas en la nueva revisión.
infra/deploy.sh --apply --rotate-token

# Consultar URL y vencimiento sin revelar el token.
terraform -chdir=infra/terraform/demo output -raw service_url
terraform -chdir=infra/terraform/demo output -raw access_expires_at
```

## Verificación antes de publicar

```sh
terraform -chdir=infra/terraform/demo init -backend=false
terraform -chdir=infra/terraform/demo validate
bash -n infra/deploy.sh infra/access-link.sh
python3 -m unittest discover -s infra -p 'test_*.py'
cd app && npm ci && npm run build && npm run test:demo
```

Las pruebas del servidor cubren acceso anónimo, sesión válida, token incorrecto o rotado, vencimiento, origen ajeno, copia sin modificar el corpus y rechazo de rutas arbitrarias/enlaces simbólicos. El test HTTP necesita poder abrir un puerto local.

`.dockerignore` es una lista de archivos permitidos: solo fuentes de la demo, informes del equipo y la referencia textual usada por el lector. Excluye `recursos/oficiales/data/`, estados de Terraform, variables privadas, credenciales y Git. Comprobar el resultado de la imagen:

```sh
docker build --platform linux/amd64 -f infra/Dockerfile -t quipu-demo:check .
docker run --rm --entrypoint sh quipu-demo:check -c \
  'test ! -e /app/recursos/oficiales/data && test -f /app/app/dist/index.html'
```

Para probar el contenedor con datos locales, montar el directorio oficial en `/mnt/corpus:ro` y proporcionar el token y el vencimiento por variables de entorno. Las cookies de producción requieren HTTPS; el modo `QUIPU_SECURE_COOKIES=0` solo sirve para pruebas HTTP locales y se rechaza dentro de Cloud Run.

## Límites operativos

Es un servidor ligero para una demo temporal, con el mismo cálculo Python existente y caché por instancia. La cuenta administradora puede revocar el servicio, cambiar el token o reducir su vencimiento. El bucket usa `force_destroy=false`: Terraform no lo elimina silenciosamente si aún contiene objetos. La retirada del corpus y los recursos al terminar el evento debe ser deliberada.

Referencias de plataforma: [contrato de contenedores de Cloud Run](https://docs.cloud.google.com/run/docs/container-contract), [volúmenes privados de Cloud Storage](https://docs.cloud.google.com/run/docs/configuring/services/cloud-storage-volume-mounts) y [recurso Terraform Cloud Run v2](https://registry.terraform.io/providers/hashicorp/google/latest/docs/resources/cloud_run_v2_service).
