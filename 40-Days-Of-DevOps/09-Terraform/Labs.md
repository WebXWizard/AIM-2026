# 🧪 Phase 9 Labs: Infrastructure Provisioning & Remote Backends

Hands-on exercises to deploy AWS EC2 instances using Terraform and configure secure remote state backends with S3 and DynamoDB.

---

## 🛠️ Lab 1: Deploying AWS Instances using Terraform HCL

### Goal
Configure HCL files to launch a secure EC2 Web Server instance associated with a public security group.

### Step-by-Step Instructions

1. **Create the Project Directory**:
   ```bash
   mkdir -p terraform-ec2-lab
   cd terraform-ec2-lab
   ```

2. **Define Variables (`variables.tf`)**:
   ```hcl
   variable "aws_region" {
     type        = string
     default     = "us-east-1"
     description = "Target deployment region"
   }

   variable "instance_type" {
     type    = string
     default = "t2.micro"
   }
   ```

3. **Define Provider & Resources (`main.tf`)**:
   ```hcl
   terraform {
     required_providers {
       aws = {
         source  = "hashicorp/aws"
         version = "~> 4.0"
       }
     }
   }

   provider "aws" {
     region = var.aws_region
   }

   # Create a Security Group
   resource "aws_security_group" "web_sg" {
     name        = "web-server-sg"
     description = "Allow port 80 and 22 inbound"

     ingress {
       from_port   = 22
       to_port     = 22
       protocol    = "tcp"
       cidr_blocks = ["0.0.0.0/0"]
     }

     ingress {
       from_port   = 80
       to_port     = 80
       protocol    = "tcp"
       cidr_blocks = ["0.0.0.0/0"]
     }

     egress {
       from_port   = 0
       to_port     = 0
       protocol    = "-1"
       cidr_blocks = ["0.0.0.0/0"]
     }
   }

   # Launch EC2 instance
   resource "aws_instance" "web_server" {
     ami                    = "ami-0c55b159cbfafe1f0" # Ubuntu Server 20.04 LTS
     instance_type          = var.instance_type
     vpc_security_group_ids = [aws_security_group.web_sg.id]

     tags = {
       Name        = "ProdWebServer"
       Environment = "Production"
     }
   }
   ```

4. **Define Outputs (`outputs.tf`)**:
   ```hcl
   output "public_ip" {
     value       = aws_instance.web_server.public_ip
     description = "Public IP of the web server"
   }
   ```

5. **Deploy the Infrastructure**:
   - Initialize: `terraform init`
   - Plan/Preview: `terraform plan`
   - Apply changes: `terraform apply -auto-approve`

---

## 🛠️ Lab 2: Configuring S3 & DynamoDB Remote Backends

### Goal
Migrate your local `terraform.tfstate` file to a secure, remote S3 bucket with state locking managed by DynamoDB.

### Step-by-Step Instructions

1. **Provision S3 and DynamoDB using AWS CLI**:
   - Create S3 bucket (must be globally unique):
     ```bash
     aws s3api create-bucket --bucket company-tf-state-bucket --region us-east-1
     # Enable bucket versioning (Mandatory for state recovery)
     aws s3api put-bucket-versioning --bucket company-tf-state-bucket --versioning-configuration Status=Enabled
     ```
   - Create DynamoDB Table with Primary Key `LockID` (string format):
     ```bash
     aws dynamodb create-table \
       --table-name company-tf-locks-table \
       --attribute-definitions AttributeName=LockID,AttributeType=S \
       --key-schema AttributeName=LockID,KeyType=HASH \
       --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5 \
       --region us-east-1
     ```

2. **Configure Remote Backend Block in HCL**:
   Add this backend block inside the `terraform { ... }` block in `main.tf`:
   ```hcl
   terraform {
     backend "s3" {
       bucket         = "company-tf-state-bucket"
       key            = "global/s3/terraform.tfstate"
       region         = "us-east-1"
       dynamodb_table = "company-tf-locks-table"
       encrypt        = true
     }
   }
   ```

3. **Migrate State File**:
   Run the initialization command:
   ```bash
   terraform init
   ```
   *Terraform will detect the new backend configuration and prompt: "Do you want to copy existing state to the new backend?". Type `yes`.*
   *Verify that your local `terraform.tfstate` is now empty, and the state has successfully migrated to your secure S3 bucket.*

---

## 📝 Assignments

### Assignment 1: Infrastructure Pruning (Destroy)
- Tear down the resources created in Lab 1 using `terraform destroy`. Document the commands and explain why it is important to destroy sandbox testing environments.

### Assignment 2: Multi-Environment Workspaces
- Configure two Terraform workspaces: `development` and `production` using the command `terraform workspace`. Write a variable configuration that provisions a `t2.micro` instance in the development workspace and a `t2.medium` instance in the production workspace.
