resource "aws_lambda_function" "backend" {
  function_name = "${local.prefix}-backend"
  role          = aws_iam_role.lambda_exec.arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.backend.repository_url}:latest"
  memory_size   = var.lambda_memory
  timeout       = var.lambda_timeout

  environment {
    variables = {
      AI_PROVIDER            = var.ai_provider
      AI_MODEL               = var.ai_model
      ANTHROPIC_API_KEY      = var.anthropic_api_key
      OPENAI_API_KEY         = var.openai_api_key
      CHROMA_API_KEY         = var.chroma_api_key
      CHROMA_TENANT          = var.chroma_tenant
      CHROMA_DATABASE        = var.chroma_database
      CHROMA_COLLECTION_NAME = var.chroma_collection_name
      LANGFUSE_SECRET_KEY    = var.langfuse_secret_key
      LANGFUSE_PUBLIC_KEY    = var.langfuse_public_key
      LANGFUSE_BASE_URL      = var.langfuse_base_url
      APP_ENV                = var.environment
      ALLOWED_ORIGINS        = "https://${aws_cloudfront_distribution.frontend.domain_name}"
    }
  }

  tags = local.tags

  depends_on = [aws_ecr_repository.backend]

  lifecycle {
    ignore_changes = [image_uri]
  }
}

resource "aws_lambda_function_url" "backend" {
  function_name      = aws_lambda_function.backend.function_name
  authorization_type = "NONE"

  cors {
    allow_credentials = false
    allow_origins     = ["https://${aws_cloudfront_distribution.frontend.domain_name}"]
    allow_methods     = ["GET", "POST", "OPTIONS"]
    allow_headers     = ["content-type", "x-user-role"]
    max_age           = 300
  }
}
