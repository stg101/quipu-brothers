output "project_id" {
  value = local.project
}

output "db_password" {
  value     = random_password.db.result
  sensitive = true
}

output "postgres_internal_ip" {
  value = google_compute_address.postgres_internal.address
}

output "postgres_zone" {
  value = var.zone
}
