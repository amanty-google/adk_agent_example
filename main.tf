# Terraform Configuration for Automated Blog Writer Agent Resources

provider "google" {
  project = var.project_id
  region  = var.region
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
