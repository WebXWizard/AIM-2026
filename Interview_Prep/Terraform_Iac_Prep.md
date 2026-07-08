# DevOps Interview Prep: Terraform (IaC)

This module covers declarative infrastructure provisioning, state file safety, concurrency locking, modular declarations, variables precedence, and configuration imports.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is Infrastructure as Code (IaC), and what are its benefits?
- **Answer**: IaC is the practice of managing and provisioning computing infrastructure (servers, networks, databases) using machine-readable configuration files (like HCL in Terraform) rather than manually through web consoles. 
- **Benefits**: Consistency (no configuration drift), speed, version-control history, repeatability, and documentation.

### Q2: What is the purpose of the `.terraform` folder and the `terraform.tfstate` file?
- **Answer**:
  - The `.terraform/` folder is created during `terraform init`. It contains the downloaded provider plugins and module code.
  - The `terraform.tfstate` file stores the current state of your managed infrastructure, mapping your code resources to actual live IDs in AWS.

### Q3: What is the difference between `terraform plan` and `terraform apply`?
- **Answer**: 
  - `terraform plan` is a dry-run command that parses your code, queries AWS to see what exists, and lists exactly what changes will be made (adds, modifications, deletes).
  - `terraform apply` executes the actions planned, creating or modifying real infrastructure live in your cloud account.

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q4: Why is S3 and DynamoDB remote state backend locking critical for teams?
- **Answer**:
  - Storing the state file in an S3 bucket provides a single source of truth for the entire team, preventing local state files from getting out of sync.
  - DynamoDB provides state locking. When one engineer runs `terraform apply`, Terraform locks the state in DynamoDB. This blocks other team members from running configurations concurrently, which would otherwise corrupt the state file or create duplicate resources.

### Q5: Explain the difference between Input Variables, Outputs, and Local Values.
- **Answer**:
  - **Input Variables**: Act as parameters or arguments for modules, letting users customize inputs without changing code logic.
  - **Outputs**: Act like return values, exposing specific resource properties (like public IPs or database endpoints) to the console or other modules.
  - **Local Values (Locals)**: Act like internal variables, simplifying complex math or strings to prevent code repetition.

### Q6: What is a Terraform Module?
- **Answer**: A module is a container for multiple resources that are used together. It allows you to package infrastructure components (like a standardized VPC or ECS cluster setup) and reuse them across different environments (dev, staging, prod) by passing different variables.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: Someone manually deleted an EC2 instance in the AWS console. What happens when you run `terraform plan`? How do you fix it?
- **Answer**:
  - When you run `terraform plan`, Terraform queries the AWS APIs. Since the instance no longer exists, it detects a discrepancy between the remote provider and the state file.
  - Terraform will update the state file internally (marking the instance as gone) and output a plan indicating that it will **re-create the EC2 instance** to match your code.
  - **Fix**: To match the deletion, you must remove the instance code block from your configuration, or simply run `terraform apply` to allow Terraform to automatically launch a new EC2 instance.

### Scenario 2: There is an existing S3 bucket in your AWS account created manually. You want to manage it using Terraform. How do you import it?
- **Answer**:
  1. Write the resource block for the bucket in your code:
     ```hcl
     resource "aws_s3_bucket" "my_bucket" {
       bucket = "manually-created-bucket-name"
     }
     ```
  2. Run `terraform import` pointing to the resource address and the S3 bucket name:
     ```bash
     terraform import aws_s3_bucket.my_bucket manually-created-bucket-name
     ```
  3. Run `terraform plan` to ensure the configuration attributes in your code match the actual settings of the imported bucket, correcting any differences.
