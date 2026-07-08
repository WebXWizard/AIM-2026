# 💻 Terraform Commands & Configuration Files

This document details standard Terraform module layouts, explains core configuration files line-by-line, and covers managing infrastructure runs using the Terraform CLI.

---

## 1. Project Directory Structure: Standard Terraform Module

A clean Terraform project splits code into distinct files based on concern:

```text
my-terraform-project/
├── providers.tf      -> Declares target cloud providers, versions, and backend states
├── variables.tf      -> Declares input variables and parameters defaults
├── outputs.tf        -> Declares outputs exported after apply runs
├── main.tf           -> The primary resource configurations definitions
└── terraform.tfvars  -> Set values matching variables (never commit secrets!)
```

---

## 2. Configuration Files Explained Line-by-Line

### A. Provider and Backend State Setup (`providers.tf`)

This file configures which provider plugins to download and declares where the state file is stored.

```hcl
terraform {
  required_version = ">= 1.5.0"
  # Line Explanation: Restricts execution to Terraform CLI versions 1.5.0 or higher.

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  # Line Explanation: Declares that the AWS provider plugin should be downloaded from the HashiCorp registry, using versions in the 5.x branch.

  backend "s3" {
    bucket         = "prod-terraform-state-bucket"
    key            = "global/s3/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-locks"
    encrypt        = true
  }
  # Line Explanation: Configures S3 for remote state storage, using a DynamoDB table to handle state locking during runs.
}

provider "aws" {
  region = var.aws_region
}
# Line Explanation: Initializes the AWS provider, setting the target region using a variable.
```

### B. Core Resource Declarations (`main.tf`)

This configuration provisions a secure VPC, subnet, and EC2 server instance.

```hcl
resource "aws_vpc" "prod_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true

  tags = {
    Name = "Production-VPC"
  }
}
# Line Explanation: Provisions an isolated virtual private network with a Class A private CIDR block.

resource "aws_subnet" "public_subnet" {
  vpc_id                  = aws_vpc.prod_vpc.id
  cidr_block              = "10.0.1.0/24"
  map_public_ip_on_launch = true

  tags = {
    Name = "Public-Subnet"
  }
}
# Line Explanation: Creates a public subnet inside the newly created VPC, enabling public IP assignments.

resource "aws_instance" "web_server" {
  ami           = "ami-0c7217cdde317cfec"
  instance_type = "t3.micro"
  subnet_id     = aws_subnet.public_subnet.id

  tags = {
    Name = "Web-Server-01"
  }
}
# Line Explanation: Provisions a virtual machine using an Ubuntu AMI, sizing it as a t3.micro, and placing it in the public subnet.
```

---

## 3. Command Reference Guide: Terraform CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Lifecycle Workflow

#### 1. `terraform init` (Initialize Directory)
* **Syntax**: `terraform init [options]`
* **Common Options**:
  * `-upgrade`: Update all downloaded provider plugins to the latest matching versions.
* **Command Example**:
  ```bash
  terraform init
  ```
* **Production Use Case**: First command run inside a directory to download provider files and initialize backend state connections.

#### 2. `terraform plan` (Create Execution Plan)
* **Syntax**: `terraform plan [options]`
* **Common Options**:
  * `-out=<path>`: Save the compiled plan to a file.
  * `-var '<key>=<val>'`: Set input variables inline.
* **Command Example**:
  ```bash
  terraform plan -out=tfplan -var 'aws_region=us-east-1'
  ```
* **Production Use Case**: Dry-running changes to inspect the exact resources Terraform will create, change, or destroy before applying them.

#### 3. `terraform apply` (Execute Modifications)
* **Syntax**: `terraform apply [options] [plan_file]`
* **Common Options**:
  * `-auto-approve`: Apply changes immediately without prompting for "yes" confirmation (use with caution!).
* **Command Example**:
  ```bash
  terraform apply tfplan
  ```
* **Production Use Case**: Executing API calls to provision the compiled infrastructure layout.

---

### B. Maintenance & State

#### 4. `terraform fmt` (Auto-Format HCL Code)
* **Syntax**: `terraform fmt [options]`
* **Common Options**:
  * `-recursive`: Format files inside subdirectories.
  * `-check`: Check format, exiting with non-zero code if files require formatting.
* **Command Example**:
  ```bash
  terraform fmt -recursive
  ```
* **Production Use Case**: Adding to git pre-commit hooks or CI validation gates to enforce code formatting styles.

#### 5. `terraform state` (Manipulate the State File)
* **Syntax**: `terraform state <subcommand> [options]`
* **Common Options**:
  * `list`: List all resources tracked in the state file.
  * `show <resource>`: Display metadata details of a specific tracked resource.
  * `rm <resource>`: Stop tracking a resource (does not destroy the physical object).
* **Command Example**:
  ```bash
  terraform state list
  ```
* **Production Use Case**: Auditing or editing tracked resources during manual state migrations.
```
