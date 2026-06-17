# 🏗️ Module 07: Terraform & Infrastructure as Code (1-Year Mastery)

---

## 1. Concept Explanation
Terraform is an open-source Infrastructure as Code (IaC) tool created by HashiCorp. It enables developers to define and provision cloud and on-premise infrastructure resources (such as VPCs, subnets, EC2 instances, database nodes) using HCL configurations.

---

## 2. Architecture
Terraform compares configuration code against the State File (`terraform.tfstate`) to calculate updates, calling provider APIs to apply changes:

```
+--------------------+
|  Terraform Code    |
|   (HCL Configs)    |
+---------+----------+
          |
          v Computes Diff
+---------+----------+              +------------------------+
|  Terraform State   | ===========> |   Cloud Provider APIs  |
|  (State File)      |              |   (AWS, Azure, GCP)    |
+--------------------+              +------------------------+
```

---

## 3. Hands-on Practical
### Key Commands
```bash
terraform init          # Install provider plugins and initialize backend
terraform plan          # Dry-run check showing changes to be made
terraform apply         # Execute changes and provision real resources
terraform destroy       # Delete all resources managed by configurations
terraform state list    # List resources tracked by the state file
```

---

## 4. Production Scenario
### Incident: "State file got corrupted or is out of sync after manual changes."
* **Resolution:**
  1. If someone made manual edits, run `terraform refresh` to reconcile the state file with current real-world configurations.
  2. If resources exist but are untracked by the state file, run `terraform import <resource_type>.<name> <real_id>` to import them without recreations.
  3. Keep state file backups on an S3 remote backend with **Object Versioning** enabled to allow quick restores of previous snapshots.

---

## 5. Interview Preparation
### Q1: What is the Terraform State File?
* The state file (`terraform.tfstate`) maps your HCL resource configurations to real-world infrastructure resources in the cloud provider. It tracks resource attributes, metadata, and dependencies.

### Q2: Why use a Remote Backend?
* Storing state files locally blocks team collaboration. A **Remote Backend** (like S3) stores state centrally. Coupled with **State Locking** (using DynamoDB), it prevents concurrent executions from corrupting the state.

---

## 6. Resume Preparation
* **Resume Point:** "Automated cloud infrastructure provisioning using Terraform modules, managing state files securely with S3 backends and DynamoDB locks."
* **Project Idea:** Define a modular Terraform configuration provisioning a complete 3-tier VPC with Auto Scaling groups on AWS.

---

## 7. Common Mistakes
* **Git Commit State File:** Storing `terraform.tfstate` in public repositories. It contains plain-text passwords and secure cloud metadata. Add it to `.gitignore` and use remote backends.
* **Console Edits:** Modifying resources manually in the AWS Console, causing configuration drift. Always update resources via HCL configurations.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Use Terraform dry-runs in CI pipelines to audit changes before merging to master.
* **Security:** Keep passwords out of configurations using variables passed via environment variables or secret stores (e.g. HashiCorp Vault).
* **Scalability & HA:** Build configurations using reusable **Modules** to standardize resources (such as subnets, EC2 nodes) across multiple environments.

---

## 9. Mini Project: Terraform EC2 & Security Group Setup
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

## 10. Cheat Sheet
* `terraform fmt`: Formats code to match standard HCL styles.
* `terraform validate`: Validates configuration syntax errors.
* `terraform output`: Query outputs declared in variables configuration files.
