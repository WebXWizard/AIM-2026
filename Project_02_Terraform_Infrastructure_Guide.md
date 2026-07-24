# Project 02: Infrastructure Automation Using Terraform
> **Tech Stack:** Terraform • AWS EC2 • IAM • VPC • Nginx • Linux

---

## 📄 Table of Contents
1. [🎈 10-Year-Old Explanation (Simple Concept & Analogy)](#1-10-year-old-explanation-simple-concept--analogy)
2. [💼 Deep Dive Analysis: What, Why & How](#2-deep-dive-analysis-what-why--how)
3. [🛠️ Step-by-Step Implementation Guide](#3-step-by-step-implementation-guide)
   - [Step 1: Prerequisites & AWS Credentials Setup](#step-1-prerequisites--aws-credentials-setup)
   - [Step 2: Terraform Provider & Variables](#step-2-terraform-provider--variables)
   - [Step 3: Networking Architecture (VPC, Subnet, IGW)](#step-3-networking-architecture-vpc-subnet-igw)
   - [Step 4: Security Groups & Firewall Rules](#step-4-security-groups--firewall-rules)
   - [Step 5: IAM Roles & Least Privilege Security](#step-5-iam-roles--least-privilege-security)
   - [Step 6: EC2 Virtual Machine Provisioning](#step-6-ec2-virtual-machine-provisioning)
   - [Step 7: Terraform Outputs](#step-7-terraform-outputs)
   - [Step 8: Execution Commands](#step-8-execution-commands)
4. [🎯 Interview Preparation & Resume Defense](#4-interview-preparation--resume-defense)

---

## 1. 🎈 10-Year-Old Explanation (Simple Concept & Analogy)

### The LEGO & Magical Blueprint Analogy 🧱✨

Imagine you love building **LEGO Castles**.

* **Without Terraform (The Manual Way):**
  Every time your friends come over, you have to search through a giant toy box for each LEGO piece, click them together one by one, build the walls, put in doors, set up security guards, and plug in lights. It takes 5 hours! If you want a second castle for your brother, you have to do the entire 5-hour building process all over again. And if you make a mistake, you have to pull pieces apart manually.

* **With Terraform (The Magical Blueprint Way):**
  Instead of building by hand, you write down a **Magic Recipe (Code)** on a sheet of paper:
  > *"Magic robot! Build 1 castle on the Cloud, make 1 secure front door, add 2 guard posts, and give key #1 to the guard!"*
  
  You press **one button**, and **BOOM! 💥** The magic robot reads your sheet of paper and builds the whole castle in 30 seconds on the Cloud (AWS)! Need 10 castles? Just change `1` to `10` on your sheet of paper, press the button, and you have 10 identical castles in seconds!

---

### Key Terminology Simplified

* **AWS (Amazon Web Services):** A gigantic computer room in the sky where you rent computers, hard drives, and internet cables over the web instead of buying hardware.
* **VPC (Virtual Private Cloud):** The fenced yard around your house in the cloud so random strangers can't enter without permission.
* **EC2 (Elastic Compute Cloud):** A virtual computer living in Amazon's server building.
* **Security Groups:** Digital security guards at your castle gate checking who is allowed to enter (e.g., HTTP on port 80 or SSH on port 22).
* **IAM (Identity and Access Management):** ID cards and keys. You only give people the exact keys they need to do their job (*Principle of Least Privilege*).
* **Terraform:** The magic robot tool that reads your `.tf` blueprint files and builds all your cloud infrastructure automatically.

---

## 2. 💼 Deep Dive Analysis: What, Why & How

### 1. WHAT is this Project?
This project is an **Infrastructure as Code (IaC)** solution. Instead of logging into the AWS Web Console and manually clicking buttons to launch servers, networks, and permissions, you write code in **HCL (HashiCorp Configuration Language)** to describe your cloud setup. Terraform reads this code and automatically builds, updates, or destroys the cloud infrastructure on AWS.

---

### 2. WHY do we use Terraform?

| Problem with Manual Creation | Solution with Terraform Automation |
| :--- | :--- |
| **Human Errors:** Clicking the wrong checkbox in AWS console can leak data or break apps. | **Version Control:** Infrastructure code is exact, tested, and tracked in Git. |
| **Too Slow:** Setting up a VPC, Subnets, EC2, and IAM manually takes hours. | **Fast Provisioning:** Complete cloud setups launch in under 2 minutes. |
| **Configuration Drift:** Someone changes a server setting manually and forgets what they changed. | **State Management:** Terraform tracks real-world resources via `terraform.tfstate`. |
| **Hard to Replicate:** Creating staging and production environments manually repeats 100+ clicks. | **Reusability:** Reuse identical code modules with variables for `dev`, `staging`, and `prod`. |

---

### 3. HOW does it work? (Architecture Workflow)

```mermaid
graph TD
    A[DevOps Engineer] -->|1. Write HCL Code .tf| B[Terraform CLI]
    B -->|2. terraform plan| C[Preview Changes]
    B -->|3. terraform apply| D[AWS API Call]
    D --> E[AWS Cloud Environment]
    E --> F[VPC - Network Isolation]
    F --> G[Subnet & Route Table]
    F --> H[Security Group Firewall]
    F --> I[EC2 Server Virtual Machine]
    F --> J[IAM Security Policies]
    B <-->|Track real state| K[terraform.tfstate File]
```

#### Core Terraform Operations:
1. `terraform init`: Downloads provider plugins (e.g. AWS Provider) required to execute the configuration.
2. `terraform plan`: Performs a dry run to compare local code against active AWS resources.
3. `terraform apply`: Issues execution commands via AWS APIs to provision the resources.
4. `terraform.tfstate`: State file that maps declarative configuration to real-world resource IDs.

---

## 3. 🛠️ Step-by-Step Implementation Guide

### Step 1: Prerequisites & AWS Credentials Setup

1. Install **Terraform** (v1.5+), **AWS CLI**, and **VS Code**.
2. Configure AWS credentials in your terminal:
   ```bash
   aws configure
   ```
   *Enter Access Key, Secret Access Key, Region (`us-east-1`), and output format (`json`).*

3. Create project folder:
   ```bash
   mkdir terraform-aws-infrastructure
   cd terraform-aws-infrastructure
   ```

---

### Step 2: Terraform Provider & Variables

#### File: `provider.tf`
```hcl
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
}
```

#### File: `variables.tf`
```hcl
variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for Public Subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "instance_type" {
  description = "EC2 Instance type"
  type        = string
  default     = "t2.micro"
}
```

---

### Step 3: Networking Architecture (VPC, Subnet, IGW)

#### File: `vpc.tf`
```hcl
# 1. Virtual Private Cloud (VPC)
resource "aws_vpc" "main_vpc" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name        = "DevOps-VPC"
    Environment = "Production"
  }
}

# 2. Internet Gateway (IGW)
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main_vpc.id

  tags = {
    Name = "DevOps-IGW"
  }
}

# 3. Public Subnet
resource "aws_subnet" "public_subnet" {
  vpc_id                  = aws_vpc.main_vpc.id
  cidr_block              = var.public_subnet_cidr
  map_public_ip_on_launch = true
  availability_zone       = "${var.aws_region}a"

  tags = {
    Name = "DevOps-Public-Subnet"
  }
}

# 4. Public Route Table
resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.main_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = {
    Name = "DevOps-Public-RouteTable"
  }
}

# 5. Route Table Association
resource "aws_route_table_association" "public_assoc" {
  subnet_id      = aws_subnet.public_subnet.id
  route_table_id = aws_route_table.public_rt.id
}
```

---

### Step 4: Security Groups & Firewall Rules

#### File: `security_groups.tf`
```hcl
resource "aws_security_group" "web_sg" {
  name        = "devops-web-sg"
  description = "Allow HTTP, HTTPS and SSH traffic"
  vpc_id      = aws_vpc.main_vpc.id

  # HTTP Rule
  ingress {
    description = "HTTP access"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # HTTPS Rule
  ingress {
    description = "HTTPS access"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # SSH Rule
  ingress {
    description = "SSH access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Outbound Rule (Allow all egress)
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "DevOps-Web-SG"
  }
}
```

---

### Step 5: IAM Roles & Least Privilege Security

#### File: `iam.tf`
```hcl
# 1. IAM Role for EC2 Instance
resource "aws_iam_role" "ec2_role" {
  name = "devops_ec2_s3_read_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })
}

# 2. Attach S3 Read-Only Managed Policy
resource "aws_iam_role_policy_attachment" "s3_read_policy" {
  role       = aws_iam_role.ec2_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
}

# 3. Instance Profile
resource "aws_iam_instance_profile" "ec2_profile" {
  name = "devops_ec2_instance_profile"
  role = aws_iam_role.ec2_role.name
}
```

---

### Step 6: EC2 Virtual Machine Provisioning

#### File: `ec2.tf`
```hcl
# Fetch Latest Ubuntu 22.04 AMI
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

  owners = ["099720109477"] # Canonical
}

# Deploy EC2 Instance
resource "aws_instance" "web_server" {
  ami                  = data.aws_ami.ubuntu.id
  instance_type        = var.instance_type
  subnet_id            = aws_subnet.public_subnet.id
  vpc_security_group_ids = [aws_security_group.web_sg.id]
  iam_instance_profile = aws_iam_instance_profile.ec2_profile.name

  user_data = <<-EOF
              #!/bin/bash
              apt-get update -y
              apt-get install -y nginx
              systemctl start nginx
              systemctl enable nginx
              echo "<h1>Deployed via Terraform!</h1>" > /var/www/html/index.html
              EOF

  tags = {
    Name = "DevOps-Web-Server"
  }
}
```

---

### Step 7: Terraform Outputs

#### File: `outputs.tf`
```hcl
output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main_vpc.id
}

output "server_public_ip" {
  description = "Public IP of Web Server"
  value       = aws_instance.web_server.public_ip
}

output "web_url" {
  description = "Access URL"
  value       = "http://${aws_instance.web_server.public_ip}"
}
```

---

### Step 8: Execution Commands

Execute the following commands sequentially:

```bash
# 1. Initialize working directory & download providers
terraform init

# 2. Validate HCL syntax and configuration integrity
terraform validate

# 3. View upcoming execution plan
terraform plan

# 4. Provision cloud resources on AWS
terraform apply -auto-approve

# 5. Destroy infrastructure when finished to prevent unwanted costs
terraform destroy -auto-approve
```

---

## 4. 🎯 Interview Preparation & Resume Defense

### STAR Method Explanation

* **Situation:** Cloud infrastructure was created manually via the AWS Console, resulting in human error, configuration drift, and unrepeatable deployments.
* **Task:** Automate the provisioning of a secure AWS network infrastructure (VPC, Subnet, Route Tables, Security Groups, IAM roles, EC2) using Infrastructure as Code (IaC).
* **Action:** Developed modular Terraform code (`.tf`) leveraging variables, dynamic AMI data sources, strict ingress/egress firewall rules, and IAM least-privilege policies.
* **Result:** Reduced provisioning time from hours to under 2 minutes, achieving zero-drift, version-controlled, and repeatable cloud infrastructure deployments.

---

### Key Interview Technical Q&A

1. **How do you handle Remote State and State Locking in team environments?**
   * **Answer:** We configure a remote backend using an AWS S3 bucket with server-side encryption enabled and state locking via a DynamoDB table (`LockID` hash key).

2. **How does Terraform manage existing cloud resources not created by Terraform?**
   * **Answer:** By running `terraform import <resource_type>.<resource_name> <resource_id>`, Terraform updates the `.tfstate` file to map existing resources into management.

3. **What is Configuration Drift and how does Terraform solve it?**
   * **Answer:** Configuration drift occurs when real-world resources are altered manually outside of Terraform. Running `terraform plan` detects differences between the real state and code configuration, allowing `terraform apply` to realign resources back to the desired code state.
