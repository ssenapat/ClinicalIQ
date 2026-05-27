variable "aws_region" {
  default = "us-east-1"
}

variable "project_name" {
  default = "clinicaliq"
}

variable "environment" {
  default = "prod"
}

# AI Model
variable "ai_provider" {
  default = "anthropic"
}

variable "ai_model" {
  default = "claude-haiku-4-5-20251001"
}

variable "anthropic_api_key" {
  sensitive = true
}

variable "openai_api_key" {
  sensitive = true
  default   = ""
}

# ChromaDB
variable "chroma_api_key" {
  sensitive = true
}

variable "chroma_tenant" {}
variable "chroma_database" { default = "health-care-clinical-data" }
variable "chroma_collection_name" { default = "clinical_documents" }

# Langfuse
variable "langfuse_secret_key" { sensitive = true }
variable "langfuse_public_key" {}
variable "langfuse_base_url" { default = "https://us.cloud.langfuse.com" }

variable "lambda_memory" { default = 1024 }
variable "lambda_timeout" { default = 120 }
