# 🏗️ Module 07: Terraform & Infrastructure as Code (IaC)

---

## 1. Concept
Terraform is an open-source Infrastructure as Code (IaC) software tool created by HashiCorp. It enables developers to define and provision cloud and on-premise infrastructure resources (such as servers, databases, firewalls, and networks) using a human-readable declarative configuration language called HashiCorp Configuration Language (HCL).

---

## 2. Why Companies Use It
* **Consistency:** Eliminates manual cloud resource provisioning errors via console click-throughs.
* **Version Control:** Infrastructure configuration is represented in text files, allowing it to be version-controlled in Git, audited, and peer-reviewed via Pull Requests.
* **Dependency Resolution:** Terraform automatically constructs a dependency graph of resources, launching them in the correct sequential order.
* **Multi-Cloud Support:** A single tool can manage resources on AWS, Azure, GCP, Kubernetes, and SaaS providers.

---

## 3. Real-world Examples
* **Environment Duplication:** Writing a single HCL template to provision identical development, staging, and production environments with simple variable inputs.
* **Auto-Provisioning:** Spinning up virtual networks, subnets, route tables, and load balancers on AWS in less than 2 minutes.

---

## 4. Key Configurations & Commands
### Terraform Command Reference
* `terraform init`: Downloads and installs the required provider plugins (such as the AWS provider) and sets up the backend.
* `terraform plan`: Generates an execution plan, showing what resources will be created, updated, or destroyed without modifying real infrastructure.
* `terraform apply`: Executes the changes outlined in the plan file, provisioning target resources.
* `terraform destroy`: Deletes all resources managed by the local Terraform configuration files.
* `terraform state`: Commands used to inspect or modify the state file.

### Basic HCL Resource Example (`main.tf`)
```hcl
provider "aws" {
  region = "us-east-1"
}

resource "aws_s3_bucket" "my_bucket" {
  bucket = "my-unique-company-assets-bucket"

  tags = {
    Environment = "Production"
    ManagedBy   = "Terraform"
  }
}
```

---

## 5. Common Interview Questions
### Q1: What is Infrastructure as Code (IaC) and what are its benefits?
* IaC is the practice of managing and provisioning infrastructure through machine-readable configuration files rather than manual console commands. Key benefits include speed of delivery, reproducibility, reduction of human errors, environment alignment, and integration with CI/CD systems.

### Q2: What is the Terraform State File?
* The state file (`terraform.tfstate`) is a JSON file that acts as Terraform's source of truth. It maps real-world infrastructure resources in your cloud provider to the resources defined in your HCL code. It tracks metadata, resource attributes, and dependencies to calculate what changes are necessary during subsequent runs.

### Q3: What is the difference between `terraform plan` and `terraform apply`?
* `terraform plan` is a dry-run check. It compares your HCL configurations against the active state file to calculate differences, displaying what resources will be added, modified, or destroyed.
* `terraform apply` executes the actions described in the plan, calling the cloud provider APIs to provision or modify the infrastructure resources.

### Q4: Why do we use a Remote State Backend and State Locking?
* If multiple team members run Terraform simultaneously, their local state files will get out of sync, leading to corruption.
* A **Remote Backend** (like S3) stores the state file in a central cloud bucket.
* **State Locking** (using DynamoDB) prevents concurrent executions by locking the state file during runs, ensuring only one deployment happens at a time.

---

## 6. Scenario-based Questions
### Scenario 1: `terraform apply` failed. How do you troubleshoot?
1. **Analyze API Errors:** Check the console output logs. It usually displays API errors from the cloud provider (e.g. `AuthFailure`, `InvalidParameterValue`, or resource limit limits reached).
2. **Review State File:** Run `terraform refresh` to sync the state file with the current real-world state.
3. **Isolate Changes:** Run `terraform plan` to verify which specific resource caused the failure.

### Scenario 2: The Terraform State File is corrupted. How do you recover?
1. **Restore Backup:** If using local state, Terraform automatically creates a backup (`terraform.tfstate.backup`). Revert to this backup. If using S3 remote backend, enable S3 Object Versioning to restore a previous state file snapshot.
2. **Re-import Resources:** If resources exist but are missing from the state file, run `terraform import <resource_type>.<name> <real_id>` to import them back into the state tracking index without deleting them.

---

## 7. Troubleshooting Steps
1. **Credential Validation:** Verify your shell session has valid cloud credentials (`aws sts get-caller-identity`).
2. **Provider Sync:** Run `terraform init -upgrade` if providers are out of sync or throwing initialization errors.
3. **Inspect Active State:** Run `terraform show` or `terraform state list` to see what resources Terraform is currently tracking.

---

## 8. Hands-on Project: Terraform EC2 & Security Group Setup
Deploy an EC2 instance with custom security firewall configurations:
1. Create `variables.tf`:
   ```hcl
   variable "key_name" {
     type        = string
     description = "Name of the AWS SSH keypair"
   }
   ```
2. Create `main.tf`:
   ```hcl
   provider "aws" {
     region = "us-east-1"
   }

   resource "aws_security_group" "ssh_sg" {
     name        = "allow-ssh-sg"
     description = "Allow inbound SSH access"

     ingress {
       from_port   = 22
       to_port     = 22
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

   resource "aws_instance" "app_server" {
     ami           = "ami-053b0d53c279acc90" # Ubuntu 22.04 LTS
     instance_type = "t2.micro"
     key_name      = var.key_name

     vpc_security_group_ids = [aws_security_group.ssh_sg.id]

     tags = {
       Name = "Terraform-Server-Lab"
     }
   }
   ```
3. Initialize and apply:
   ```bash
   terraform init
   terraform plan -var="key_name=my-key"
   terraform apply -var="key_name=my-key" -auto-approve
   ```

---

## 9. Resume Points
* "Provisioned modular, version-controlled cloud infrastructure (VPC, SG, EC2) on AWS using Terraform (HCL), improving environment consistency."
* "Configured Terraform remote backends on S3 with state locking via DynamoDB, preventing concurrent modifications and state corruption."

---

## 10. Common Mistakes
* **Committing the `.tfstate` file to Git:** The state file contains plain-text passwords, DB credentials, and private infrastructure details. Always add `*.tfstate` to your `.gitignore` and use remote backends instead.
* **Modifying managed resources manually:** Making manual changes to resources via the AWS Console. This causes "configuration drift," causing subsequent `terraform apply` operations to fail or overwrite your manual edits.
