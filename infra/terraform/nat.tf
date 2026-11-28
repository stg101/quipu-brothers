# Cloud NAT: salida a internet para el VM sin IP externa (apt-get en el startup).
resource "google_compute_router" "router" {
  project = local.project
  name    = "quipu-router"
  region  = var.region
  network = google_compute_network.vpc.id
}

resource "google_compute_router_nat" "nat" {
  project                             = local.project
  name                                = "quipu-nat"
  router                              = google_compute_router.router.name
  region                              = var.region
  nat_ip_allocate_option              = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat  = "ALL_SUBNETWORKS_ALL_IP_RANGES"
}
