# ==============================================================================
# FIREWALL / SECURITY GROUPS
# Defines inbound (ingress) and outbound (egress) network traffic permissions
# ==============================================================================

resource "aws_security_group" "web_sg" {
  name        = "${var.project_name}-Web-SG"
  description = "Security Group for Web Server allowing HTTP, HTTPS, and SSH"
  vpc_id      = aws_vpc.main.id

  # Inbound Rule: HTTP (Port 80)
  ingress {
    description = "Allow incoming Web HTTP traffic"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Inbound Rule: HTTPS (Port 443)
  ingress {
    description = "Allow incoming Web HTTPS traffic"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Inbound Rule: SSH (Port 22)
  ingress {
    description = "Allow SSH management connection"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Outbound Rule: Allow all internet outbound traffic from instance
  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name      = "${var.project_name}-Web-SG"
    ManagedBy = "Terraform"
  }
}
