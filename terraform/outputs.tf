output "cloudfront_url" {
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
  description = "Frontend URL (CloudFront)"
}

output "lambda_function_url" {
  value       = aws_lambda_function_url.backend.function_url
  description = "Direct Lambda Function URL"
}

output "s3_bucket_name" {
  value       = aws_s3_bucket.frontend.bucket
  description = "S3 bucket for frontend static files"
}
