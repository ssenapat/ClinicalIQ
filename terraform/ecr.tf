resource "aws_ecr_repository" "backend" {
  name                 = "${local.prefix}-backend"
  image_tag_mutability = "MUTABLE"
  force_delete         = true

  image_scanning_configuration { scan_on_push = true }
  tags = local.tags
}

output "ecr_repository_url" {
  value = aws_ecr_repository.backend.repository_url
}
