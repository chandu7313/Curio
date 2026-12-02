terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

# ─── 1. Virtual Private Cloud (VPC) ──────────────────────────────────
resource "aws_vpc" "curio_vpc" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "${var.project_name}-vpc"
  }
}

resource "aws_internet_gateway" "curio_igw" {
  vpc_id = aws_vpc.curio_vpc.id

  tags = {
    Name = "${var.project_name}-igw"
  }
}

resource "aws_subnet" "curio_public_subnet" {
  vpc_id                  = aws_vpc.curio_vpc.id
  cidr_block              = var.public_subnet_cidr
  map_public_ip_on_launch = true
  availability_zone       = "${var.aws_region}a"

  tags = {
    Name = "${var.project_name}-public-subnet"
  }
}

resource "aws_route_table" "curio_public_rt" {
  vpc_id = aws_vpc.curio_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.curio_igw.id
  }

  tags = {
    Name = "${var.project_name}-public-rt"
  }
}

resource "aws_route_table_association" "curio_rta" {
  subnet_id      = aws_subnet.curio_public_subnet.id
  route_table_id = aws_route_table.curio_public_rt.id
}

# ─── 2. Security Group ───────────────────────────────────────────────
# Public: 80 (ACME challenge + redirect) and 443 (HTTPS API).
# SSH only from the operator's IP. Backend, DB and monitoring stay private.
resource "aws_security_group" "curio_sg" {
  name        = "${var.project_name}-sg"
  description = "Curio: public HTTPS, SSH from operator only"
  vpc_id      = aws_vpc.curio_vpc.id

  ingress {
    description = "SSH from operator"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = var.ssh_allowed_cidrs
  }

  ingress {
    description = "HTTP - ACME challenge and redirect to HTTPS"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS (Curio API)"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-sg"
  }
}

resource "aws_key_pair" "curio_key" {
  key_name   = "${var.project_name}-key"
  public_key = file(pathexpand(var.ssh_public_key_path))
}

# ─── 3. Ubuntu 24.04 LTS AMI Data Source ──────────────────────────────
data "aws_ami" "ubuntu" {
  most_recent = true

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  owners = ["099720109477"] # Canonical
}

# ─── 4. Compute Instance (EC2) ────────────────────────────────────────
resource "aws_instance" "curio_server" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.curio_public_subnet.id
  vpc_security_group_ids      = [aws_security_group.curio_sg.id]
  key_name                    = aws_key_pair.curio_key.key_name
  associate_public_ip_address = true

  metadata_options {
    http_tokens   = "required" # IMDSv2 only
    http_endpoint = "enabled"
  }

  root_block_device {
    volume_size           = 30
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  user_data = file("${path.module}/user_data.sh")

  tags = {
    Name = "${var.project_name}-server"
  }

  # Never replace the running server just because Ubuntu published a newer
  # AMI (or user_data changed): that would wipe Postgres, .env and all setup.
  # To move to a new image on purpose: terraform apply -replace=aws_instance.curio_server
  lifecycle {
    ignore_changes = [ami, user_data]
  }
}

# ─── 5. Elastic IP for Fixed Production Address ───────────────────────
resource "aws_eip" "curio_eip" {
  instance = aws_instance.curio_server.id
  domain   = "vpc"

  tags = {
    Name = "${var.project_name}-eip"
  }
}

