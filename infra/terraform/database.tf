# ---- Red privada + Postgres en un e2-micro always-free ----
# Cloud Run / los devs llegan a Postgres por IP privada o túnel IAP. El VM NO expone
# 5432 a internet (solo la subred interna), y el SSH entra por IAP. Nunca queda público.

resource "google_compute_network" "vpc" {
  project                 = local.project
  name                    = "quipu"
  auto_create_subnetworks = false
  depends_on              = [google_project_service.apis]
}

resource "google_compute_subnetwork" "private" {
  project                  = local.project
  name                     = "private"
  region                   = var.region
  network                  = google_compute_network.vpc.id
  ip_cidr_range            = "10.20.0.0/24"
  private_ip_google_access = true
}

resource "google_compute_firewall" "internal_postgres" {
  project     = local.project
  name        = "allow-internal-postgres"
  network     = google_compute_network.vpc.id
  description = "La subred interna (y Cloud Run por Direct VPC egress) habla con Postgres."
  direction   = "INGRESS"
  source_ranges = [
    google_compute_subnetwork.private.ip_cidr_range,
    "107.178.230.64/26", # rango de Direct VPC egress (serverless) — para el demo futuro
  ]
  target_tags = ["postgres"]
  allow {
    protocol = "tcp"
    ports    = ["5432"]
  }
}

resource "google_compute_firewall" "iap_ssh" {
  project       = local.project
  name          = "allow-iap-ssh"
  network       = google_compute_network.vpc.id
  description   = "SSH solo a través de IAP."
  direction     = "INGRESS"
  source_ranges = ["35.235.240.0/20"] # IAP
  target_tags   = ["postgres"]
  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}

# IP interna estática: una recreación del VM no cambia la IP (DB_HOST estable).
resource "google_compute_address" "postgres_internal" {
  project      = local.project
  name         = "postgres-internal"
  subnetwork   = google_compute_subnetwork.private.id
  address_type = "INTERNAL"
  address      = "10.20.0.10"
  region       = var.region
}

# Disco de datos persistente: sobrevive a que el VM se borre/recree.
resource "google_compute_disk" "postgres_data" {
  project = local.project
  name    = "postgres-data"
  type    = "pd-standard"
  size    = 20
  zone    = var.zone
  lifecycle {
    prevent_destroy = true
  }
}

resource "google_compute_instance" "postgres" {
  project      = local.project
  name         = "postgres"
  machine_type = "e2-micro" # always-free en us-east1/us-central1/us-west1
  zone         = var.zone
  tags         = ["postgres"]

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
      size  = 30
      type  = "pd-standard"
    }
  }

  attached_disk {
    source      = google_compute_disk.postgres_data.id
    device_name = "postgres-data"
  }

  network_interface {
    subnetwork = google_compute_subnetwork.private.id
    network_ip = google_compute_address.postgres_internal.address
    # Sin IP externa: SSH por IAP, salida a internet por Cloud NAT (nat.tf).
  }

  service_account {
    email  = google_service_account.db.email
    scopes = ["cloud-platform"]
  }

  # Instala Postgres, mueve los datos al disco persistente, crea rol+DB (idempotente).
  # El esquema (tablas) lo crean las migraciones Kysely (app/db).
  metadata_startup_script = <<-EOT
    #!/usr/bin/env bash
    set -euo pipefail
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -y && apt-get install -y postgresql rsync

    DEV=/dev/disk/by-id/google-postgres-data
    MNT=/srv/data
    PGDATA="$MNT/pgdata"
    mkdir -p "$MNT"
    blkid "$DEV" >/dev/null 2>&1 || mkfs.ext4 -F "$DEV"
    grep -q " $MNT " /etc/fstab || echo "$DEV $MNT ext4 defaults,nofail 0 2" >> /etc/fstab
    mount -a
    mkdir -p "$MNT/ssh" "$PGDATA"

    # Host keys SSH estables entre recreaciones.
    if ls "$MNT/ssh/"ssh_host_*_key >/dev/null 2>&1; then
      cp -a "$MNT/ssh/"ssh_host_* /etc/ssh/
      chmod 600 /etc/ssh/ssh_host_*_key; chmod 644 /etc/ssh/ssh_host_*_key.pub
      systemctl restart ssh 2>/dev/null || systemctl restart sshd 2>/dev/null || true
    else
      cp -a /etc/ssh/ssh_host_* "$MNT/ssh/"
    fi

    VER=$(ls /etc/postgresql)
    systemctl stop postgresql
    if [ ! -s "$PGDATA/PG_VERSION" ]; then
      rsync -a "/var/lib/postgresql/$VER/main/" "$PGDATA/"
    fi
    chown -R postgres:postgres "$PGDATA"
    chmod 700 "$PGDATA"
    CONF="/etc/postgresql/$VER/main"
    if grep -q "^data_directory" "$CONF/postgresql.conf"; then
      sed -i "s|^data_directory.*|data_directory = '$PGDATA'|" "$CONF/postgresql.conf"
    else
      echo "data_directory = '$PGDATA'" >> "$CONF/postgresql.conf"
    fi
    grep -q "listen_addresses = '\*'" "$CONF/postgresql.conf" || echo "listen_addresses = '*'" >> "$CONF/postgresql.conf"
    grep -q "10.20.0.0/24" "$CONF/pg_hba.conf" || echo "host all all 10.20.0.0/24 md5" >> "$CONF/pg_hba.conf"
    systemctl start postgresql

    PW=$(gcloud secrets versions access latest --secret=db-password)
    sudo -u postgres psql -tc "SELECT 1 FROM pg_roles WHERE rolname='quipu'" | grep -q 1 || \
      sudo -u postgres psql -c "CREATE ROLE quipu LOGIN PASSWORD '$PW';"
    sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname='quipu'" | grep -q 1 || \
      sudo -u postgres psql -c "CREATE DATABASE quipu OWNER quipu;"
  EOT

  depends_on = [
    google_project_service.apis,
    google_secret_manager_secret_version.db_password,
  ]
}
