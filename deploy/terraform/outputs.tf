output "server_public_ip" {
  description = "Elastic public IP of the Curio server"
  value       = aws_eip.curio_eip.public_ip
}

output "curio_domain" {
  description = "Free HTTPS hostname (sslip.io resolves it to the Elastic IP)"
  value       = "${replace(aws_eip.curio_eip.public_ip, ".", "-")}.sslip.io"
}

output "api_endpoint" {
  description = "Base URL to put in Curio Settings -> Backend Server URL"
  value       = "https://${replace(aws_eip.curio_eip.public_ip, ".", "-")}.sslip.io"
}

output "health_check_url" {
  description = "Health check URL"
  value       = "https://${replace(aws_eip.curio_eip.public_ip, ".", "-")}.sslip.io/api/v1/health"
}

output "ssh_command" {
  description = "SSH into the server"
  value       = "ssh -i ~/.ssh/curio_ec2 ubuntu@${aws_eip.curio_eip.public_ip}"
}

# ─── Values for the GitHub CD workflow (repo Settings → Secrets and variables → Actions → Variables)
output "github_actions_variables" {
  description = "Repository variables the CD workflow reads"
  value = {
    AWS_REGION              = var.aws_region
    AWS_DEPLOY_ROLE_ARN     = aws_iam_role.github_deploy.arn
    CURIO_SECURITY_GROUP_ID = aws_security_group.curio_sg.id
    CURIO_HOST              = aws_eip.curio_eip.public_ip
    CURIO_DOMAIN            = "${replace(aws_eip.curio_eip.public_ip, ".", "-")}.sslip.io"
  }
}
