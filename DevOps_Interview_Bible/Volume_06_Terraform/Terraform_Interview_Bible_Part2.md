# 📘 DevOps Interview Bible - Volume 6: Terraform (Part 2: Q51 to Q100)

> **Domain:** Terraform Modules, Remote Backends, State Locking, Provisioners, Dynamic Blocks & Production Hardening  
> **Target Audience:** Junior to Lead DevOps / Cloud Engineers / SREs  
> **Contents:** Questions 51 - 100

---

## 📑 Table of Contents (Part 2)
- [Section 5: Remote Backends & State Locking (Q51 - Q62)](#section-5-remote-backends--state-locking-q51---q62)
- [Section 6: Terraform Modules Architecture & Best Practices (Q63 - Q75)](#section-6-terraform-modules-architecture--best-practices-q63---q75)
- [Section 7: Workspaces, Environments & Dynamic HCL (Q76 - Q85)](#section-7-workspaces-environments--dynamic-hcl-q76---q85)
- [Section 8: Provisioners, Terraform Cloud & Security (Q86 - Q100)](#section-8-provisioners-terraform-cloud--security-q86---q100)

---

## Section 5: Remote Backends & State Locking (Q51 - Q62)

### Q51: What is a Remote Backend in Terraform?
**Answer:**
A Remote Backend stores the `terraform.tfstate` file in a centralized, shared cloud location (e.g. AWS S3, Azure Blob Storage, HashiCorp Terraform Cloud) instead of local developer disks.

---

### Q52: What is State Locking and why is it mandatory for teams?
**Answer:**
State Locking locks the state file during an active `terraform plan` or `terraform apply` operation.
* **Why:** Prevents two team members from running concurrent executions that would collide, corrupt, or overwrite state data.

---

### Q53: How do you implement Remote Backend and State Locking on AWS?
**Answer:**
Use **AWS S3** for remote state storage and **AWS DynamoDB** for state locking.

```hcl
terraform {
  backend "s3" {
    bucket         = "my-company-tfstate-bucket"
    key            = "prod/vpc/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-state-locks"
  }
}
```

#### DynamoDB Table Requirements:
Must have a Primary Hash Key named **`LockID`** (String).

---

### Q54: What happens under the hood when State Locking occurs with DynamoDB?
**Answer:**
1. Terraform writes a temporary lock entry containing MD5 hash, user name, and timestamp into the DynamoDB table with `LockID = "my-bucket/key/terraform.tfstate"`.
2. If another user runs `terraform apply`, Terraform checks DynamoDB, sees the active lock, and aborts execution with `Error: Error acquiring the state lock`.
3. Upon completion, Terraform releases and deletes the lock item from DynamoDB.

---

### Q55: How do you force unlock a stuck state file lock?
**Answer:**
If an execution process was forcefully killed (e.g. CI/CD crash), the lock entry may remain stuck in DynamoDB.

```bash
# Force unlock passing the Lock ID provided in error message
terraform force-unlock <LOCK_ID>
```

---

### Q56: Can you reference outputs from another completely separate Terraform state file?
**Answer:**
Yes! Use the `terraform_remote_state` data source:

```hcl
data "terraform_remote_state" "vpc" {
  backend = "s3"
  config = {
    bucket = "my-company-tfstate-bucket"
    key    = "prod/vpc/terraform.tfstate"
    region = "us-east-1"
  }
}

# Reference VPC ID output from VPC state file inside EC2 stack:
resource "aws_instance" "web" {
  subnet_id = data.terraform_remote_state.vpc.outputs.public_subnet_id
}
```

---

### Q57: What is Partial Backend Configuration?
**Answer:**
Leaving sensitive backend configurations (like bucket names, keys, or regions) out of source code, passing them dynamically during initialization:

```bash
terraform init -backend-config="bucket=my-tf-bucket" -backend-config="key=dev/tf.tfstate"
```

---

### Q58: How do you secure an S3 Remote State bucket?
**Answer:**
1. Enable **SSE-KMS Encryption**.
2. Enable **S3 Versioning** (Allows recovering corrupted state files).
3. Enable **Block Public Access**.
4. Restrict Bucket Policy to allowed DevOps IAM roles only.

---

### Q59: What is `local` backend vs `s3` backend vs `remote` backend?
**Answer:**
* `local`: State stored in local directory `.tfstate`.
* `s3`: State stored remotely in AWS S3 with DynamoDB locking.
* `remote`: State managed by HashiCorp Terraform Cloud / Enterprise.

---

### Q60: What happens if `terraform init` detects a backend configuration change?
**Answer:**
Prompt to migrate state data from old backend to new backend (`terraform init -migrate-state`).

---

### Q61: What is S3 Object Versioning benefit for State Files?
**Answer:**
If a bad `terraform apply` corrupts the state file, S3 versioning allows rolling back state to the previous version object snapshot in seconds!

---

### Q62: Why shouldn't you store all company infrastructure in 1 single giant state file?
**Answer:**
1. **Blast Radius:** A mistake in 1 resource can destroy the entire company cloud!
2. **Performance:** `terraform plan` queries every single API resource, becoming extremely slow.
3. **Locking Bottleneck:** Team members block each other continuously.
*Best Practice:* Blast radius isolation (separate state files for Network/VPC, Database, and Apps).

---

## Section 6: Terraform Modules Architecture & Best Practices (Q63 - Q75)

### Q63: What is a Terraform Module?
**Answer:**
A container for multiple resources configured together. A module allows packaging infrastructure code into reusable, configurable building blocks (like functions in programming).

---

### Q64: Explain Root Module vs Child Module.
**Answer:**
* **Root Module:** The primary directory containing HCL files where `terraform apply` is executed.
* **Child Module:** A module called and instantiated from within another module using a `module` block.

---

### Q65: How do you call a Child Module in Terraform?
**Answer:**

```hcl
module "vpc" {
  source   = "git::https://github.com/myorg/terraform-aws-vpc.git?ref=v1.2.0"
  vpc_cidr = "10.0.0.0/16"
  env      = "production"
}

# Access module output:
resource "aws_instance" "web" {
  subnet_id = module.vpc.public_subnet_id
}
```

---

### Q66: What are Module Source options?
**Answer:**
1. **Local Path:** `source = "./modules/vpc"`
2. **Terraform Registry:** `source = "terraform-aws-modules/vpc/aws"`
3. **GitHub / Git Repo:** `source = "git::git@github.com:myorg/repo.git?ref=v1.0.0"`
4. **S3 Bucket:** `source = "s3::https://s3-us-west-2.amazonaws.com/my-bucket/module.zip"`

---

### Q67: Standard directory structure of a Reusable Terraform Module.
**Answer:**
```text
terraform-aws-vpc-module/
├── README.md           # Documentation
├── main.tf             # Core resource definitions
├── variables.tf        # Input variables definitions
├── outputs.tf          # Output values definitions
├── versions.tf         # Required Terraform & provider versions
└── examples/           # Usage examples
    └── complete/
```

---

### Q68: Why MUST you lock Module versions (`?ref=v1.2.0`) in Production?
**Answer:**
Prevents breaking upstream updates in module source code from disrupting your production deployments unexpectedly.

---

### Q69: Can a Child Module directly access variables from the Root Module?
**Answer:**
No! Modules are strictly encapsulated. Input parameters must be explicitly passed into the `module` block arguments.

---

### Q70: How do you pass outputs from one Module into another Module?
**Answer:**
```hcl
module "network" {
  source = "./modules/network"
}

module "app" {
  source    = "./modules/app"
  subnet_id = module.network.public_subnet_id  # Reference output from network module
}
```

---

### Q71: What is the Official Terraform AWS VPC Module?
**Answer:**
A battle-tested open-source community module (`terraform-aws-modules/vpc/aws`) widely used in industry to provision complex multi-AZ VPC networks with minimal code.

---

### Q72: What is `terraform get`?
**Answer:**
Downloads and updates child modules referenced in `main.tf`.

---

### Q73: What is `count` or `for_each` on a Module block?
**Answer:**
Terraform 13+ allows instantiating multiple instances of an entire module dynamically using `count` or `for_each`.

```hcl
module "microservice" {
  for_each = toset(["auth", "payment", "orders"])
  source   = "./modules/service"
  name     = each.key
}
```

---

### Q74: What is `providers` argument inside a `module` block?
**Answer:**
Allows passing explicit custom provider aliases (e.g. multi-region setups) into child modules.

---

### Q75: Best Practices for creating enterprise-grade Terraform Modules.
**Answer:**
1. Keep modules focused on a single architectural responsibility (e.g. VPC module, EKS module).
2. Avoid hardcoding resource names or CIDR blocks.
3. Expose comprehensive output variables.
4. Document inputs/outputs using `terraform-docs`.
5. Version control modules using Git semantic tags (`v1.0.0`).

---

## Section 7: Workspaces, Environments & Dynamic HCL (Q76 - Q85)

### Q76: What are Terraform Workspaces?
**Answer:**
Workspaces allow managing multiple isolated state files from the exact same HCL code configuration directory.
Default workspace is named `default`.

```bash
# Create and switch to 'staging' workspace
terraform workspace new staging

# List workspaces
terraform workspace list

# Switch to 'prod' workspace
terraform workspace select prod
```

---

### Q77: How do you reference current workspace name in HCL code?
**Answer:**
Using `terraform.workspace` variable:

```hcl
resource "aws_instance" "web" {
  instance_type = terraform.workspace == "prod" ? "t3.large" : "t3.micro"
  tags = {
    Environment = terraform.workspace
  }
}
```

---

### Q78: Compare Workspaces vs Directory-Based Environment Structure. Which is better for Production?
**Answer:**

```text
Directory-Based Structure (RECOMMENDED FOR PRODUCTION):
environments/
├── dev/   (main.tf, terraform.tfvars, backend.tf -> s3://bucket/dev/tf.state)
├── stage/ (main.tf, terraform.tfvars, backend.tf -> s3://bucket/stage/tf.state)
└── prod/  (main.tf, terraform.tfvars, backend.tf -> s3://bucket/prod/tf.state)
```

* **Workspaces:** Shares code completely; hard to apply different provider credentials or custom modules per environment. Risk of executing actions on wrong workspace.
* **Directory-Based (Directory Isolation):** Complete separation of backend states, variables, provider credentials, and access permissions per environment. **Preferred in enterprise production.**

---

### Q79: What is a Dynamic Block in Terraform (`dynamic`)?
**Answer:**
Constructs nested repeated blocks (like multiple `ingress` rules in a security group) dynamically by iterating over a collection.

```hcl
resource "aws_security_group" "sg" {
  name = "web-sg"

  dynamic "ingress" {
    for_each = var.allowed_ports
    content {
      from_port   = ingress.value
      to_port     = ingress.value
      protocol    = "tcp"
      cidr_blocks = ["0.0.0.0/0"]
    }
  }
}
```

---

### Q80: What is `override.tf` in Terraform?
**Answer:**
Files named `override.tf` or `*_override.tf` overwrite specific resource attributes loaded from standard HCL files. Used for temporary local overrides.

---

### Q81: What is `terraform-docs` tool?
**Answer:**
An automated utility that scans HCL code and generates markdown documentation tables listing all input variables, outputs, and provider dependencies into `README.md`.

---

### Q82: What is `terragrunt` and why do teams use it?
**Answer:**
A thin wrapper for Terraform that provides extra tools for:
1. Keeping backend configurations 100% DRY (Don't Repeat Yourself).
2. Executing terraform commands across multiple directories simultaneously.
3. Managing complex multi-module dependency chains cleanly.

---

### Q83: How do you check string manipulation functions in HCL?
**Answer:**
* `substr(string, offset, length)`
* `replace(string, substring, replacement)`
* `lower(string)` / `upper(string)`
* `join(delimiter, list)` / `split(delimiter, string)`

---

### Q84: How do you flatten nested data structures using `flatten()`?
**Answer:**
Flattens nested lists of lists into a single flat list, often combined with `for_each` inside dynamic blocks.

---

### Q85: What is `moved` block in Terraform 1.1+?
**Answer:**
Allows refactoring resource names or moving resources into modules **without destroying real cloud infrastructure**!

```hcl
moved {
  from = aws_instance.web
  to   = module.web_server.aws_instance.web
}
```

---

## Section 8: Provisioners, Terraform Cloud & Security (Q86 - Q100)

### Q86: What are Terraform Provisioners (`local-exec`, `remote-exec`)?
**Answer:**
* `local-exec`: Executes shell script commands on the local machine running Terraform.
* `remote-exec`: Connects to newly created remote server via SSH/WinRM to execute shell commands.

---

### Q87: Why does HashiCorp state Provisioners should be used as a LAST RESORT?
**Answer:**
1. Breaks Terraform's declarative model.
2. If provisioner script fails, resource is left in a tainted/inconsistent state.
3. Requires storing SSH private keys and opening SSH firewall ports.
*Alternative:* Use EC2 `user_data`, cloud-init, or Packer custom AMIs instead!

---

### Q88: What is `null_resource` in Terraform?
**Answer:**
A dummy resource that manages no actual cloud infrastructure, used to trigger `local-exec` or `remote-exec` provisioners tied to arbitrary dependency triggers.

---

### Q89: What is `terraform_data` resource (Terraform 1.4+)?
**Answer:**
Built-in replacement for `null_resource` that stores arbitrary data and triggers provisioner re-executions without requiring external null provider downloads.

---

### Q90: What is HashiCorp Packer and how does it integrate with Terraform?
**Answer:**
* **Packer:** Builds custom pre-configured machine images (AMIs) containing all application code and dependencies pre-installed.
* **Workflow:** Packer builds AMI $\rightarrow$ Terraform provisions EC2 using Packer AMI ID. Enables fast, immutable deployments!

---

### Q91: What is Terraform Cloud & Terraform Enterprise?
**Answer:**
SaaS / Self-hosted management platform for Terraform:
* Remote execution environment for `apply`/`plan`.
* Automated PR plan previews on GitHub.
* Centralized secret management and state locking.
* Governance using **Sentinel / OPA policy-as-code**.

---

### Q92: What is Sentinel / Open Policy Agent (OPA) Policy as Code in Terraform?
**Answer:**
Policy enforcement engine that checks Terraform plans BEFORE execution against enterprise compliance rules (e.g. *"Reject plan if any S3 bucket is public"* or *"Reject EC2 instances larger than t3.medium"*).

---

### Q93: Top 5 Security Tools for Scanning Terraform Code (Static Analysis).
**Answer:**
1. **tfsec:** Fast static security scanner for Terraform code.
2. **Checkov:** Static analysis tool for IaC (Terraform, K8s, CloudFormation).
3. **tflint:** Linter catching provider-specific errors and invalid instance types.
4. **Terrascan:** Vulnerability scanner for IaC.
5. **Trivy:** Scans IaC files for security misconfigurations.

---

### Q94: How do you integrate `tfsec` / `checkov` into GitHub Actions CI/CD?
**Answer:**
Add step in PR workflow to run `checkov -d .`. Fail pipeline if high-severity security misconfigurations are detected.

---

### Q95: How do you prevent sensitive credentials from leaking in Git repositories when writing Terraform?
**Answer:**
1. Use IAM Roles / Environment variables for provider authentication instead of hardcoding keys in `provider.tf`.
2. Add `*.tfvars`, `*.tfstate`, `.terraform/` to `.gitignore`.
3. Use pre-commit hooks (`git-secrets`, `trufflehog`) to block commit of API keys.

---

### Q96: Production Troubleshooting 1: `Error: Resource already exists`. How to resolve?
**Answer:**
Occurs when resource exists in cloud, but missing from `.tfstate`.
* Resolution: Run `terraform import <resource_type>.<name> <resource_id>` to import resource into state.

---

### Q97: Production Troubleshooting 2: `Error acquiring the state lock`.
**Answer:**
* Resolution: Verify no teammate or CI job is running. If confirmed crashed job, run `terraform force-unlock <LOCK_ID>`.

---

### Q98: Production Troubleshooting 3: `Cycle error` (Cyclic Dependency).
**Answer:**
Occurs when Resource A depends on Resource B, and Resource B depends on Resource A.
* Resolution: Refactor code, break dependency using local values or separate resources.

---

### Q99: What is `TF_LOG` environment variable and how to debug Terraform API errors?
**Answer:**
Set `TF_LOG` to enable detailed debug logging output:

```bash
export TF_LOG=DEBUG # (Levels: TRACE, DEBUG, INFO, WARN, ERROR)
export TF_LOG_PATH=./terraform_debug.log
terraform apply
```

---

### Q100: Top 15 Master Commands Cheatsheet for Terraform.
**Answer:**

```bash
# 1. Initialize Backend & Download Providers
terraform init

# 2. Format HCL Code Style
terraform fmt -recursive

# 3. Validate Syntax
terraform validate

# 4. Preview Plan and Save to Output File
terraform plan -out=tfplan

# 5. Apply Saved Plan File
terraform apply tfplan

# 6. Destroy Infrastructure
terraform destroy -auto-approve

# 7. List Tracked State Resources
terraform state list

# 8. Show Specific Resource State
terraform state show aws_instance.web

# 9. Target Specific Resource Apply
terraform apply -target=aws_instance.web

# 10. Replace / Re-create Specific Resource
terraform apply -replace="aws_instance.web"

# 11. Import External Resource into State
terraform import aws_s3_bucket.my_bucket my-bucket-name

# 12. Refresh State against Cloud API
terraform apply -refresh-only

# 13. Create & Switch Workspace
terraform workspace new staging

# 14. Unlock Stuck Lock ID
terraform force-unlock <LOCK_ID>

# 15. Enable Trace Debug Logs
export TF_LOG=TRACE
```
