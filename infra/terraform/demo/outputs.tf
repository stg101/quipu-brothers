output "project_id" {
  # La preparación inicial usa -target: depender del registry incluye esta salida.
  value = google_artifact_registry_repository.demo.project
}
output "region" {
  value = var.region
}
output "registry" {
  value = local.registry
}
output "bucket" {
  value = google_storage_bucket.corpus.name
}
output "access_secret" {
  value = google_secret_manager_secret.access.secret_id
}
output "service_url" {
  value = try(google_cloud_run_v2_service.demo[0].uri, "")
}
output "image" {
  value = var.image
}
output "access_secret_version" {
  value = var.access_secret_version
}
output "access_expires_at" {
  value = var.access_expires_at
}
