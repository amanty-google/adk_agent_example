variable "project_id" {
  type        = string
  description = "The GCP Project ID where resources will be created"
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "The region to provision resources in"
}
