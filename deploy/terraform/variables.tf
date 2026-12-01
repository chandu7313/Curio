variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "ap-southeast-2"
}

variable "environment" {
  description = "Deployment environment name"
  type        = string
  default     = "production"
}

variable "project_name" {
  description = "Project name used for resource names and tags"
  type        = string
  default     = "curio"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.small"
}

variable "vpc_cidr" {
  description = "CIDR block for the Curio VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the public subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "ssh_public_key_path" {
  description = "Path to the SSH public key uploaded as the instance key pair"
  type        = string
  default     = "~/.ssh/curio_ec2.pub"
}

variable "ssh_allowed_cidrs" {
  description = "CIDR blocks allowed to SSH to the instance (keep this to your own IP)"
  type        = list(string)

  validation {
    condition     = !contains(var.ssh_allowed_cidrs, "0.0.0.0/0")
    error_message = "Do not open SSH to the whole internet; use your own IP (x.x.x.x/32)."
  }
}
