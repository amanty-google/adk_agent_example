# Terraform Configuration for Automated Blog Writer Agent Resources

terraform {
  required_version = ">= 1.0.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

variable "project_id" {
  type        = string
  description = "The GCP Project ID where resources will be created"
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "The region to provision resources in"
}

# Secure secret storage for Medium API integration token
resource "google_secret_manager_secret" "medium_token" {
  secret_id = "medium-integration-token"

  replication {
    auto {}
  }
}

# Cloud Storage bucket for storing agent run artifacts and documents
resource "google_storage_bucket" "artifact_bucket" {
  name                        = "${var.project_id}-blog-writer-artifacts"
  location                    = var.region
  force_destroy               = true
  uniform_bucket_level_access = true

  lifecycle_rules = [
    {
      action = {
        type = "Delete"
      }
      condition = {
        age = 30 # Auto-delete artifacts after 30 days
      }
    }
  ]
}
