# infra — Postgres privado en GCP

Terraform que levanta un **Postgres en un VM e2-micro always-free**, con **IP privada** (nunca expuesto a internet) y acceso por **túnel IAP**. Patrón reusado del proyecto `cines`. Costo ≈ **$0/mes**.

```
VPC privada ─ e2-micro (Postgres, disco persistente 20 GB)
             ├─ firewall: 5432 solo interno + SSH solo por IAP
             └─ Cloud NAT (salida para apt)
```

> **Seguridad / bases:** el Postgres **nunca** tiene IP pública ni 5432 abierto al mundo → no hay filtración del corpus (sección 15). El acceso es por IAP (requiere IAM) o, a futuro, Cloud Run por Direct VPC egress.

## Prerrequisito (una vez, a mano)

Terraform no crea el proyecto ni lo enlaza a billing. Como owner:

```sh
gcloud projects create quipu-xxxxxx --name=quipu
gcloud billing projects link quipu-xxxxxx --billing-account=<MISMA_BILLING_DE_CINES>
```

Luego copiá `terraform/terraform.tfvars.example` a `terraform/terraform.tfvars` y poné tu `project_id`.

## Uso

```sh
infra/deploy.sh      # init + apply (crea VPC, Postgres, NAT, secreto)
infra/tunnel.sh      # túnel IAP -> localhost:55432 (dejar corriendo)
```

Con el túnel abierto, desde `app/`:

```sh
cd app && npm install
cp db/.env.example db/.env
terraform -chdir=infra/terraform output -raw db_password   # -> pegar en db/.env (DB_PASSWORD)
npm run migrate                                            # crea las tablas
python db/load.py                                          # carga Medium
```

## Acceso para el equipo (IAM)

Cada integrante necesita, en el proyecto:
- `roles/iap.tunnelResourceAccessor` (usar el túnel IAP)
- `roles/compute.instanceAdmin.v1` (o al menos osLogin) para `gcloud compute ssh`

```sh
gcloud projects add-iam-policy-binding quipu-xxxxxx \
  --member=user:correo@gmail.com --role=roles/iap.tunnelResourceAccessor
```

## Útil

```sh
P=$(terraform -chdir=infra/terraform output -raw project_id)
terraform -chdir=infra/terraform output -raw db_password
gcloud compute ssh postgres --project $P --zone us-east1-b --tunnel-through-iap   # entrar al VM
terraform -chdir=infra/terraform destroy                                         # borrar infra
```

`terraform.tfvars`, `*.tfstate*` y `.terraform/` están git-ignored. El disco de datos tiene `prevent_destroy`.
