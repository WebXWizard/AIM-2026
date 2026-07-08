# 🧪 Chapter 11 Labs: Terraform Infrastructure Provisioning

Hands-on exercises to write HCL configurations, initialize providers, execute dry-run plans, and apply state modifications.

---

## 🛠️ Lab 1: Provisioning a VPC with Subnets and Route Tables

### Goal
Write Terraform configuration files to provision a basic AWS VPC, a public subnet, and an Internet Gateway.

---

### Step-by-Step Instructions

#### Step 1: Create local project directory
```bash
mkdir -p /tmp/terraform-vpc-lab
cd /tmp/terraform-vpc-lab
```

#### Step 2: Configure the Provider (`providers.tf`)
Create a file named `providers.tf`:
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

#### Step 3: Write Resource Definitions (`main.tf`)
Create a file named `main.tf`:
```hcl
# 1. Create VPC
resource "aws_vpc" "lab_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true

  tags = {
    Name = "Lab-VPC"
  }
}

# 2. Create Internet Gateway
resource "aws_internet_gateway" "lab_igw" {
  vpc_id = aws_vpc.lab_vpc.id

  tags = {
    Name = "Lab-IGW"
  }
}

# 3. Create Public Subnet
resource "aws_subnet" "lab_public_subnet" {
  vpc_id                  = aws_vpc.lab_vpc.id
  cidr_block              = "10.0.1.0/24"
  map_public_ip_on_launch = true

  tags = {
    Name = "Lab-Public-Subnet"
  }
}

# 4. Create Route Table
resource "aws_route_table" "lab_rt" {
  vpc_id = aws_vpc.lab_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.lab_igw.id
  }

  tags = {
    Name = "Lab-Public-RouteTable"
  }
}

# 5. Associate Subnet to Route Table
resource "aws_route_table_association" "lab_rta" {
  subnet_id      = aws_subnet.lab_public_subnet.id
  route_table_id = aws_route_table.lab_rt.id
}
```

#### Step 4: Initialize the Directory
```bash
terraform init
# Confirm provider downloads complete successfully
```

#### Step 5: Test and Validate HCL Syntax
```bash
terraform validate
# Confirm: Success! The configuration is valid.
```

#### Step 6: Create the execution plan
```bash
terraform plan -out=tfplan
# Review plan showing 5 resources to add
```

#### Step 7: Apply the modifications
```bash
terraform apply tfplan
# Confirm execution completes successfully
```

#### Step 8: Clean up resource stack
```bash
terraform destroy -auto-approve
```

---

## 🛠️ Lab 2: Using Input Variables and Output Variables

### Goal
Parameterize your configuration files using variables, configure default values, and retrieve resource properties using outputs.

---

### Step-by-Step Instructions

#### Step 1: Create Variables file
Create a file named `variables.tf`:
```hcl
variable "vpc_cidr" {
  type        = string
  default     = "10.10.0.0/16"
  description = "The CIDR block for the target VPC"
}

variable "subnet_cidr" {
  type        = string
  default     = "10.10.1.0/24"
  description = "The CIDR block for the target Subnet"
}
```

#### Step 2: Reference Variables in `main.tf`
Update the `main.tf` resource blocks to use variables:
```hcl
resource "aws_vpc" "lab_vpc" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
}

resource "aws_subnet" "lab_public_subnet" {
  vpc_id                  = aws_vpc.lab_vpc.id
  cidr_block              = var.subnet_cidr
  map_public_ip_on_launch = true
}
```

#### Step 3: Create Output file
Create a file named `outputs.tf`:
```hcl
output "vpc_id" {
  value       = aws_vpc.lab_vpc.id
  description = "The unique ID of the created VPC"
}

output "subnet_id" {
  value       = aws_subnet.lab_public_subnet.id
  description = "The unique ID of the public subnet"
}
```

#### Step 4: Execute and verify outputs
1. Run:
   ```bash
   terraform plan
   ```
2. Verify output declarations:
   ```bash
   terraform apply -auto-approve
   ```
   *Observe the outputs block prints the VPC ID and Subnet ID directly in the console logs upon completion.*
