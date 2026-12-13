variable "location" {
  type    = string
  default = "Central India"
}
variable "environment" {
  type    = string
  default = "dev"
}
variable "storage_name_suffix" {
  type        = string
  description = "Choose a globally unique lowercase alphanumeric suffix (3-8 characters)"
  default     = "lab001"
  validation {
    condition     = can(regex("^[a-z0-9]{3,8}$", var.storage_name_suffix))
    error_message = "storage_name_suffix must contain 3-8 lowercase letters or digits"
  }
}
variable "operator_object_id" {
  type        = string
  description = "Optional Entra principal object ID for a narrowly scoped data-reader role"
  default     = ""
}
variable "admin_ssh_public_key" {
  type        = string
  description = "Public SSH key only; keep its matching private key outside this repository"
  default     = ""
}
