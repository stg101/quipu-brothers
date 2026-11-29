# Patrón de organización de cines/infra: recursos base, imagen y servicio.
# Implementación propia para la demo; no importa estado, credenciales ni datos de cines.
data "google_project" "current" {
  project_id = var.project_id
}

locals {
  registry = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.demo.repository_id}"
}

resource "google_project_service" "apis" {
  for_each = toset([
    "run.googleapis.com",
    "artifactregistry.googleapis.com",
    "secretmanager.googleapis.com",
    "storage.googleapis.com",
    "iam.googleapis.com",
  ])
  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}

resource "google_artifact_registry_repository" "demo" {
  project       = var.project_id
  location      = var.region
  repository_id = var.service_name
  format        = "DOCKER"
  depends_on    = [google_project_service.apis]
}

resource "google_service_account" "demo" {
  project      = var.project_id
  account_id   = var.service_name
  display_name = "Quipu Brothers: lectura de corpus y secreto de acceso"
  depends_on   = [google_project_service.apis]
}

resource "google_storage_bucket" "corpus" {
  project                     = var.project_id
  name                        = "${var.project_id}-${var.service_name}-corpus"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false
  depends_on                  = [google_project_service.apis]
}

resource "google_storage_bucket_iam_member" "reader" {
  bucket = google_storage_bucket.corpus.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.demo.email}"
}

resource "google_secret_manager_secret" "access" {
  project   = var.project_id
  secret_id = "${var.service_name}-access-token"
  replication {
    auto {}
  }
  depends_on = [google_project_service.apis]
}

# El valor se genera fuera de Terraform y entra por stdin a Secret Manager.
# No hay google_secret_manager_secret_version con secret_data en el estado.
resource "google_secret_manager_secret_iam_member" "reader" {
  project   = var.project_id
  secret_id = google_secret_manager_secret.access.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.demo.email}"
}

resource "google_cloud_run_v2_service" "demo" {
  count               = var.image == "" ? 0 : 1
  project             = var.project_id
  name                = var.service_name
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  # Cloud Run materializa estos ceros por defecto; declararlos evita drift.
  scaling {
    min_instance_count    = 0
    manual_instance_count = 0
  }

  template {
    service_account                  = google_service_account.demo.email
    execution_environment            = "EXECUTION_ENVIRONMENT_GEN2"
    max_instance_request_concurrency = 8
    timeout                          = "60s"
    scaling {
      min_instance_count = 0
      max_instance_count = 2
    }
    dynamic "volumes" {
      for_each = var.public_presentation ? [] : [1]
      content {
        name = "private-corpus"
        gcs {
          bucket    = google_storage_bucket.corpus.name
          read_only = true
        }
      }
    }
    containers {
      image = var.image
      ports {
        container_port = 8080
      }
      resources {
        limits = { cpu = "1", memory = "512Mi" }
      }
      dynamic "volume_mounts" {
        for_each = var.public_presentation ? [] : [1]
        content {
          name       = "private-corpus"
          mount_path = "/mnt/corpus"
        }
      }
      env {
        name  = "QUIPU_PUBLIC_PRESENTATION"
        value = var.public_presentation ? "1" : "0"
      }
      env {
        name  = "QUIPU_CORPUS_SOURCE"
        value = "/mnt/corpus"
      }
      env {
        name  = "QUIPU_CORPUS_REVISION"
        value = var.corpus_revision
      }
      env {
        name  = "QUIPU_ACCESS_EXPIRES_AT"
        value = var.access_expires_at
      }
      dynamic "env" {
        for_each = var.public_presentation ? [] : [1]
        content {
          name = "QUIPU_ACCESS_TOKEN"
          value_source {
            secret_key_ref {
              secret  = google_secret_manager_secret.access.secret_id
              version = var.access_secret_version
            }
          }
        }
      }
      startup_probe {
        initial_delay_seconds = 1
        period_seconds        = 2
        timeout_seconds       = 1
        failure_threshold     = 30
        http_get {
          path = "/healthz"
          port = 8080
        }
      }
    }
  }
  depends_on = [google_storage_bucket_iam_member.reader, google_secret_manager_secret_iam_member.reader]
}

# Presentación pública con resultados derivados; sesión opcional en modo privado.
# /healthz y el bootstrap de acceso no contienen datos del corpus ni la demo.
resource "google_cloud_run_v2_service_iam_member" "web" {
  count    = var.image == "" ? 0 : 1
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.demo[0].name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
