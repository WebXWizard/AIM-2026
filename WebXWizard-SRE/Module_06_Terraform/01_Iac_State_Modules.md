# Module 6: Terraform - 01: IaC, State & Modules

This module covers Infrastructure as Code (IaC), Terraform architecture, S3 remote state backend storage, DynamoDB concurrent locking, variables precedence, and reusable infrastructure modules.

---

## STEP 1: THEORY

### 1. What is Terraform & IaC?
- **Infrastructure as Code (IaC)**: The process of provisioning and managing computer data centers through machine-readable definition files, rather than physical hardware configuration or interactive configuration tools.
- **Terraform**: An open-source, declarative IaC tool created by HashiCorp.
- **State File**: A JSON database (`terraform.tfstate`) that acts as Terraform's source of truth, mapping your declarative code to actual resource IDs in your cloud environment.
- **State Locking**: A mechanism that locks the state file during active modifications, preventing multiple team members from executing conflicts simultaneously.

### 2. Why Was It Created?
Before Terraform, provisioning cloud resources meant manually clicking through the AWS console or writing complex API scripts (using AWS CLI or Boto3). If a cloud engineer made a mistake, the dev and prod environments became inconsistent ("environment drift"). Replicating infrastructure in a new region took days.

### 3. What Problem Does It Solve?
Terraform solves environment drift. By defining infrastructure as code, the configuration is version-controlled, testable, and reusable. You can spin up an identical VPC, security group, and cluster in any region within minutes by changing a single variable.

### 4. Real-World Example
An e-commerce app experiences a major outage in the `us-east-1` region. Using Terraform configurations, SREs run `terraform apply` targeting `us-west-2` and recreate the entire network, web servers, and load balancers in 5 minutes.

### 5. Interview Explanation
> *"Terraform is a declarative IaC tool that parses your configurations to build a dependency graph. It compares your code to the active `terraform.tfstate` state file to identify changes, and then executes API calls to make the cloud provider match your desired state. In production, we host this state file securely inside an S3 bucket and use a DynamoDB table to lock it during updates."*

---

## STEP 2: ARCHITECTURE

Here is the internal execution architecture of Terraform:

```text
    +-------------------------------------------------------+
    |                    TERRAFORM CORE                     |
    |                                                       |
    |  * Parses HCL Config Files (*.tf)                     |
    |  * Generates Dependency Graph                         |
    |  * Compares desired state to state database           |
    +---------------------------┬---------------------------+
                                │
                                │ (RPC Protocol calls)
                                ▼
    +-------------------------------------------------------+
    |                   PROVIDER PLUGINS                    |
    |                   (AWS, GCP, Azure)                   |
    |  * Translates HCL instructions into cloud API calls   |
    +---------------------------┬---------------------------+
                                │
          ┌─────────────────────┴─────────────────────┐
          ▼ (Reads / Writes)                          ▼ (Executes API)
  +-------------------------------+           +-------------------------------+
  |        State Database         |           |       Cloud Resources         |
  |     (terraform.tfstate)       |           |     (VPC, EC2, Security Gs)   |
  +-------------------------------+           +-------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Provision a Custom S3 Bucket and EC2 Instance

#### Install Terraform:
Refer to Module 1, Step 3 for the Debian/Ubuntu installation instructions.

#### Create Configuration Files:
Create a directory and initialize the files:
```bash
mkdir -p ~/terraform_lab
cd ~/terraform_lab
```

Create `main.tf`:
```hcl
terraform {
  required_version = ">= 1.0.0"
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

resource "aws_s3_bucket" "my_bucket" {
  bucket        = var.bucket_name
  force_destroy = true

  tags = {
    Name        = "Devops-Mastery-Bucket"
    Environment = "Dev"
  }
}
```

Create `variables.tf`:
```hcl
variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "bucket_name" {
  type    = string
  default = "my-unique-mastery-bucket-90444"
}
```

Create `outputs.tf`:
```hcl
output "bucket_arn" {
  value       = aws_s3_bucket.my_bucket.arn
  description = "The Amazon Resource Name of the S3 bucket"
}
```

#### Execute Terraform Workflow:
```bash
terraform init
terraform plan
terraform apply -auto-approve
```
* **terraform init**: Initialize configuration directory and download target provider plugins.
* **terraform plan**: Review changes before executing.
* **terraform apply**: Run configuration API calls.
* *Expected Output*: Prints status updates ending with `Apply complete! Resources: 1 added, 0 changed, 0 destroyed.` and displays the bucket ARN.

---

## STEP 4: DEEP DIVE

### 1. S3 Remote State Backend & DynamoDB State Locking
Storing the `terraform.tfstate` file locally is highly discouraged in team environments. If two engineers run `terraform apply` concurrently, they will overwrite each other's configurations, corrupting the state file.
- **S3 Bucket**: Hosts the state file securely with encryption and versioning.
- **DynamoDB Table**: Stores a lock key. When an engineer runs `apply`, Terraform writes a lock ID to DynamoDB. Any other concurrent execution detects the lock and aborts immediately.

#### Example remote backend declaration:
```hcl
terraform {
  backend "s3" {
    bucket         = "my-terraform-state-bucket-90444"
    key            = "global/s3/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-locks"
    encrypt        = true
  }
}
```

### 2. Variable Precedence
Terraform loads variables in a specific priority sequence (from lowest to highest):
1. Environment variables (e.g. `TF_VAR_aws_region`)
2. `terraform.tfvars` file
3. `terraform.tfvars.json` file
4. Any `*.auto.tfvars` files
5. `-var` or `-var-file` flags passed in CLI execution (highest precedence)

---

## STEP 5: TROUBLESHOOTING

### 1. Lock Table Conflict
- **Error**: `Error: Error acquiring the state lock`
- **Cause**: Another engineer is running an apply, or your previous execution crashed before releasing the lock in DynamoDB.
- **Fix**: Verify no other execution is running. Force release the lock using the lock ID from the error:
  ```bash
  terraform force-unlock <lock-id>
  ```

### 2. State Out of Sync (Manual Modification / Drift)
- **Error**: Resources fail to update, or Terraform tries to recreate a resource that already exists.
- **Cause**: Someone manually deleted or modified a resource in the AWS Console.
- **Fix**: Run `terraform refresh` to force Terraform to reconcile state with reality, or pull the latest state configurations and fix manual changes.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What does the command `terraform destroy` do?
  - **A**: It identifies all resources tracked in the state file and terminates them in reverse dependency order.
- **Q**: Why do we use variables in Terraform?
  - **A**: To make configurations dynamic, dry, and customizable without hardcoding IDs and credentials.

### 2. Intermediate Questions
- **Q**: What is a Provisioner in Terraform? Why are they considered a last resort?
  - **A**: Provisioners (e.g., `local-exec`, `remote-exec`) execute shell commands on the host or remote machine during resource creation. They are a last resort because they do not track state or offer declarative idempotency. Use user_data or Ansible instead.
- **Q**: How do you reference an output value from one module inside another module?
  - **A**: Access it via `module.<MODULE_NAME>.<OUTPUT_NAME>`.

### 3. Advanced Questions
- **Q**: Explain the difference between `terraform state rm` and `terraform destroy`.
  - **A**: `state rm` deletes a resource from the local tracking state database without terminating the physical resource in AWS. `destroy` terminates the actual physical resource in AWS and deletes it from state.
- **Q**: What is the purpose of the `lifecycle` block inside resources? Detail one flag.
  - **A**: It controls resource deletion/creation behavior. For example, `prevent_destroy = true` protects database instances from accidental deletion during apply executions.

### 4. Scenario-Based Questions
- **Q**: *"A developer changed an instance type in HCL from t2.micro to t2.medium. When applying, Terraform warns it will delete and recreate the instance, which will destroy data. Why is this happening, and how do we prevent it?"*
  - **A**: Some resource updates (like modifying specific disk types or changing subnets in older AMIs) require instance recreation because the cloud provider API does not support dynamic modification. To prevent data loss, separate stateless servers from stateful database storage (EBS/EFS/RDS).

---

## STEP 7: REAL COMPANY USE CASES

### 1. HashiCorp (Multi-Cloud Provisioning)
HashiCorp uses Terraform internally to manage cloud resources across AWS, GCP, and Azure. By coding resource definitions, they manage global dev infrastructure automatically across multiple platforms.

---

## STEP 8: PROJECT

Let's create a reusable Terraform Module to provision a secure private S3 bucket.

Create directory `modules/s3_bucket/main.tf`:
```hcl
resource "aws_s3_bucket" "bucket" {
  bucket = var.bucket_name
}

resource "aws_s3_bucket_public_access_block" "block" {
  bucket                  = aws_s3_bucket.bucket.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

variable "bucket_name" { type = string }
output "bucket_id"     { value = aws_s3_bucket.bucket.id }
```

Invoke the module from your root folder `main.tf`:
```hcl
module "my_secure_bucket" {
  source      = "./modules/s3_bucket"
  bucket_name = "production-app-bucket-90444"
}
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a variable block that validates input strings using a custom regex check.
2. Initialize and configure a local file provider resource.
3. Import a manually created S3 bucket into your Terraform state.
4. Output the public IP of an EC2 instance dynamically.
5. Setup a backend S3 block and migrate local state to S3.

### Debugging Tasks (5)
1. **Scenario**: Running `plan` throws `Provider credentials not found`. *Fix*: Export `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` to your environment variables.
2. **Scenario**: Terraform fails with `Duplicate resource block configuration`. *Fix*: Rename resource names; every resource must have a unique identifier in the same namespace folder.
3. **Scenario**: You modified variables, but the output still uses defaults. *Fix*: Ensure you provide input via `terraform.tfvars` or pass `-var` flag in CLI execution.
4. **Scenario**: `terraform apply` fails because of resource dependency cycles. *Fix*: Remove circular references between resources (e.g. A depends on B, B depends on A).
5. **Scenario**: S3 bucket creation fails with `BucketAlreadyExists`. *Fix*: S3 bucket names are globally shared. Append a unique sequence number to the bucket name variable.

---

## STEP 10: REVISION NOTES

### Core Terraform Commands
- `terraform init`: Download provider plugins and initialize workspaces.
- `terraform validate`: Validate configuration files syntax.
- `terraform plan`: Review execution actions.
- `terraform apply`: Execute API infrastructure actions.
- `terraform destroy`: Tear down all active infrastructure.
- `terraform show`: Inspect active state file.
- `terraform state list`: List all resources tracked by state.
- `terraform fmt`: Automatically format HCL files style formatting.
