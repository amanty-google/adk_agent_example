output "secret_id" {
  value       = google_secret_manager_secret.medium_token.secret_id
  description = "The ID of the created Secret Manager secret for Medium token"
}

output "bucket_name" {
  value       = google_storage_bucket.artifact_bucket.name
  description = "The name of the created GCS bucket for artifact storage"
}
