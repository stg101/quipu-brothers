variable "project_id" {
  description = "Proyecto GCP existente con billing habilitado. No se crea ni se cambia billing desde estos scripts."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "Indicar un project ID de GCP válido."
  }
}

variable "region" {
  description = "Región del servicio, bucket privado y Artifact Registry."
  type        = string
  default     = "us-east1"
}

variable "service_name" {
  description = "Nombre de recursos de la demo; no reutilizar los recursos de cines."
  type        = string
  default     = "quipu-demo"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,18}[a-z0-9]$", var.service_name))
    error_message = "Usar de 2 a 20 caracteres minúsculos, números o guiones."
  }
}

variable "image" {
  description = "Imagen Docker ya subida. Vacío permite preparar primero los recursos base."
  type        = string
  default     = ""
}

variable "access_secret_version" {
  description = "Versión numérica del secreto; deploy.sh la fija sin guardar el token en Terraform."
  type        = string
  default     = "latest"
}

variable "corpus_revision" {
  description = "Hash del corpus privado: cambia la revisión del servicio si se actualizan sus objetos."
  type        = string
  default     = ""
}

variable "access_expires_at" {
  description = "Vencimiento UTC del enlace y todas las sesiones. Uso limitado al evento y licencia."
  type        = string
  default     = "2026-11-30T23:59:59Z"
  validation {
    condition     = can(formatdate("YYYY-MM-DD", var.access_expires_at))
    error_message = "Usar una fecha RFC3339 con zona horaria, por ejemplo 2026-11-30T23:59:59Z."
  }
}

variable "public_presentation" {
  description = "Presentación pública sin token ni montaje del corpus; solo resultados derivados."
  type        = bool
  default     = true
}
