terraform {
  required_version = ">= 1.2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.16"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# AWS Security Group (Stateful Firewall)
resource "aws_security_group" "web_sg" {
  name        = "devops-intern-web-sg"
  description = "Allow inbound SSH and HTTP traffic"

  # SSH access (restricted via variable)
  ingress {
    description = "SSH from allowed IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
  }

  # HTTP Web traffic (open to public)
  ingress {
    description = "HTTP access globally"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Outbound rules (allow all)
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "devops-intern-sg"
  }
}

# EC2 Web Server Instance
resource "aws_instance" "web_server" {
  ami           = var.ami_id
  instance_type = var.instance_type
  key_name      = var.key_pair_name

  vpc_security_group_ids = [aws_security_group.web_sg.id]

  # Bootstrapping script (User Data)
  user_data = <<-EOF
              #!/bin/bash
              apt-get update -y
              apt-get install -y nginx
              systemctl start nginx
              systemctl enable nginx
              echo "<h1>Deployed via Terraform!</h1>" > /var/www/html/index.html
              EOF

  tags = {
    Name = "devops-intern-web-server"
    Environment = "DevOps-Intern-Lab"
  }
}
