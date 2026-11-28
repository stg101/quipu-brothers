variable "project_id" {
  type        = string
  description = "ID del proyecto GCP (crealo a mano y enlazalo a billing; ver infra/README.md)."
}

variable "region" {
  type    = string
  default = "us-east1" # e2-micro always-free: us-east1 / us-central1 / us-west1
}

variable "zone" {
  type    = string
  default = "us-east1-b"
}
