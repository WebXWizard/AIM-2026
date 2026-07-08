# 💻 Chapter 11 Projects: Web Servers & Remote Backend States

This document details a mini project (Deploying an EC2 Web Server with Security Groups) and an assignment (Configuring S3 Remote Backend State).

---

## 🚀 Mini Project: EC2 Web Server Deployment with Security Groups

### Objective
Create a complete Terraform module to provision an AWS EC2 instance, allocate an Elastic IP (EIP) address, and configure a Security Group that opens port 80 (HTTP) and port 22 (SSH) to the public.

### Project Files

#### 1. Setup the project directory
```bash
mkdir -p /tmp/terraform-ec2-project
cd /tmp/terraform-ec2-project
```

#### 2. Create the configuration files

Create `/tmp/terraform-ec2-project/providers.tf`:
```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}
```

Create `/tmp/terraform-ec2-project/main.tf`:
```hcl
# 1. Fetch Default VPC
data "aws_vpc" "default" {
  default = true
}

# 2. Create Security Group
resource "aws_security_group" "web_sg" {
  name        = "web-server-sg"
  description = "Allow HTTP and SSH ingress traffic"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "Allow HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Allow SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] # In production, restrict to your admin IP
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# 3. Create EC2 Instance
resource "aws_instance" "web_server" {
  ami             = "ami-0c7217cdde317cfec" # Ubuntu 22.04 LTS AMI in us-east-1
  instance_type   = "t3.micro"
  security_groups = [aws_security_group.web_sg.name]

  # Provision simple web server via user data
  user_data = <<-EOF
              #!/bin/bash
              sudo apt-get update
              sudo apt-get install -y nginx
              sudo systemctl start nginx
              EOF

  tags = {
    Name = "WebServer-Instance"
  }
}

# 4. Associate Elastic IP (EIP)
resource "aws_eip" "web_eip" {
  instance = aws_instance.web_server.id
  domain   = "vpc"
}
```

Create `/tmp/terraform-ec2-project/outputs.tf`:
```hcl
output "public_ip" {
  value       = aws_eip.web_eip.public_ip
  description = "The public Elastic IP of the web server"
}
```

### Execution Steps
1. Initialize the directory:
   ```bash
   terraform init
   ```
2. Plan changes:
   ```bash
   terraform plan -out=tfplan
   ```
3. Apply:
   ```bash
   terraform apply tfplan
   ```
4. Verify HTTP access:
   ```bash
   curl http://<PUBLIC_IP>
   # Confirm response prints the default Nginx welcome page
   ```

---

## 📝 Assignment: S3 Remote Backend and DynamoDB Locking

### Task Description
Move your local state file (`terraform.tfstate`) to a secure remote S3 backend with state locking enabled:

1.  Create an S3 bucket manually (or via a separate bootstrap script) named `corp-tf-state-1234` with versioning enabled.
2.  Create a DynamoDB table named `corp-tf-locks` with a partition key named `LockID` (type string).
3.  Add the backend block configuration to your `providers.tf` file:
    ```hcl
    terraform {
      backend "s3" {
        bucket         = "corp-tf-state-1234"
        key            = "dev/webserver/terraform.tfstate"
        region         = "us-east-1"
        dynamodb_table = "corp-tf-locks"
        encrypt        = true
      }
    }
    ```
4.  Run `terraform init` to migrate the local state file to S3. Confirm the migration.

### Submission Guidelines
Submit your `providers.tf` file code showing the backend configuration block, and paste the console logs showing the migration validation step.
```
