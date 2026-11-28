provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  project = var.project_id
}

resource "google_project_service" "apis" {
  for_each = toset([
    "compute.googleapis.com",
    "secretmanager.googleapis.com",
    "iap.googleapis.com",
  ])
  project            = local.project
  service            = each.value
  disable_on_destroy = false
}

# ---- Contraseña de Postgres: generada y guardada en Secret Manager ----
resource "random_password" "db" {
  length  = 24
  special = false # alfanumérica: evita problemas al usarla en el startup SQL
}

resource "google_secret_manager_secret" "db_password" {
  project   = local.project
  secret_id = "db-password"
  replication {
    auto {}
  }
  depends_on = [google_project_service.apis]
}

resource "google_secret_manager_secret_version" "db_password" {
  secret      = google_secret_manager_secret.db_password.id
  secret_data = random_password.db.result
}

# ---- Service account del VM Postgres (solo para leer el secreto) ----
resource "google_service_account" "db" {
  project      = local.project
  account_id   = "quipu-db"
  display_name = "Quipu Postgres VM"
  depends_on   = [google_project_service.apis]
}

resource "google_secret_manager_secret_iam_member" "db_reads_password" {
  project   = local.project
  secret_id = google_secret_manager_secret.db_password.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.db.email}"
}
