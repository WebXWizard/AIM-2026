# ==============================================================================
# EC2 VIRTUAL MACHINE PROVISIONING
# Automatically discovers latest Ubuntu AMI and boots a configured Web Server
# ==============================================================================

# Data Source: Automatically find the latest official Ubuntu 22.04 LTS AMI ID
data "aws_ami" "ubuntu" {
  most_recent = true

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  owners = ["099720109477"] # Canonical ID
}

# Provision EC2 Virtual Machine
resource "aws_instance" "web_server" {
  ami                  = data.aws_ami.ubuntu.id
  instance_type        = var.instance_type
  subnet_id            = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.web_sg.id]
  iam_instance_profile = aws_iam_instance_profile.ec2_profile.name

  # User Data Script: Automates installation of Nginx Web Server on boot
  user_data = <<-EOF
              #!/bin/bash
              apt-get update -y
              apt-get install -y nginx
              systemctl start nginx
              systemctl enable nginx
              
              cat <<HTML > /var/www/html/index.html
              <!DOCTYPE html>
              <html>
              <head>
                  <title>DevOps Project 02 - Success!</title>
                  <style>
                      body { font-family: sans-serif; background-color: #0f172a; color: #f8fafc; text-align: center; padding-top: 50px; }
                      .card { background: #1e293b; display: inline-block; padding: 40px; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }
                      h1 { color: #38bdf8; }
                      p { font-size: 1.2rem; }
                      .badge { background: #22c55e; color: white; padding: 6px 12px; border-radius: 20px; font-weight: bold; }
                  </style>
              </head>
              <body>
                  <div class="card">
                      <h1>🚀 Infrastructure Automation Successful!</h1>
                      <p>Deployed seamlessly via <strong>Terraform (IaC)</strong> on AWS EC2.</p>
                      <p><span class="badge">Status: LIVE</span></p>
                  </div>
              </body>
              </html>
              HTML
              EOF

  tags = {
    Name      = "${var.project_name}-Web-Server"
    ManagedBy = "Terraform"
  }
}
