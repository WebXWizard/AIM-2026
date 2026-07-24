# 📘 DevOps Interview Bible - Volume 6: Terraform (Part 1: Q1 to Q50)

> **Domain:** Infrastructure as Code (IaC), HCL Syntax, Terraform Core Architecture, State Management & Resources  
> **Target Audience:** Junior to Lead DevOps / Cloud Engineers / SREs  
> **Contents:** Questions 1 - 50

---

## 📑 Table of Contents (Part 1)
- [Section 1: Infrastructure as Code (IaC) & Terraform Basics (Q1 - Q12)](#section-1-infrastructure-as-code-iac--terraform-basics-q1---q12)
- [Section 2: Terraform Architecture & Command Lifecycle (Q13 - Q25)](#section-2-terraform-architecture--command-lifecycle-q13---q25)
- [Section 3: Terraform HCL Syntax, Variables & Outputs (Q26 - Q38)](#section-3-terraform-hcl-syntax-variables--outputs-q26---q38)
- [Section 4: Terraform State File Deep Dive (Q39 - Q50)](#section-4-terraform-state-file-deep-dive-q39---q50)

---

## Section 1: Infrastructure as Code (IaC) & Terraform Basics (Q1 - Q12)

### Q1: What is Infrastructure as Code (IaC) and what problems does it solve?
**Answer:**
IaC is the practice of managing and provisioning cloud infrastructure (servers, networks, databases) using machine-readable configuration code files instead of manual GUI point-and-click operations.

**Problems Solved:**
1. **Eliminates Human Error:** Prevents configuration drift and misconfigurations.
2. **Speed & Automation:** Provisions complex multi-region environments in minutes.
3. **Version Control:** Infrastructure code is stored in Git with history, pull requests, and peer reviews.
4. **Reusability & Consistency:** Identical environments (Dev, Staging, Prod) built from same code modules.

---

### Q2: Compare Declarative vs Imperative IaC Approaches. Where does Terraform fit?
**Answer:**
* **Imperative (e.g. AWS CLI, Bash scripts):** You define the exact step-by-step commands to achieve a result (*"Run command X, then run command Y"*). You must manually handle state changes.
* **Declarative (e.g. Terraform, CloudFormation):** You define the **desired end state** (*"I want 3 EC2 instances and 1 VPC"*). The IaC engine automatically figures out what needs to be created, updated, or deleted to reach that state.
* *Terraform is strictly **Declarative**.*

---

### Q3: How does Terraform differ from Ansible?
**Answer:**

```text
Terraform:  Infrastructure Provisioning (Creates VPCs, EC2s, Databases, S3 buckets)
Ansible:    Configuration Management (Installs packages, updates configs on existing servers)
```

| Feature | Terraform | Ansible |
| :--- | :--- | :--- |
| **Primary Focus** | Infrastructure Provisioning | Configuration Management & App Deployment |
| **Approach** | Declarative | Procedural / Declarative |
| **Architecture** | Agentless (API-based) | Agentless (SSH / WinRM-based) |
| **State Tracking**| Tracks state in `.tfstate` file | No state file (Idempotent execution) |

*Best Practice:* Use Terraform to provision cloud infrastructure, and pass bootstrap scripts / Ansible playbooks to configure inside servers.

---

### Q4: Compare Terraform vs CloudFormation.
**Answer:**
* **CloudFormation:** AWS-exclusive, proprietary JSON/YAML, managed service by AWS.
* **Terraform:** Cloud-agnostic (AWS, Azure, GCP, Kubernetes), open-source / BUSL, uses HCL syntax, supports thousands of third-party providers.

---

### Q5: What is HashiCorp Configuration Language (HCL)?
**Answer:**
HCL is the human-readable, declarative configuration language created by HashiCorp specifically for Terraform, balancing easy reading with JSON compatibility.

---

### Q6: What is a Terraform Provider?
**Answer:**
A plugin that translates HCL configuration code into API calls for a specific cloud provider or platform (e.g. `hashicorp/aws`, `hashicorp/kubernetes`, `cloudflare/cloudflare`).

---

### Q7: Where does Terraform download providers during `terraform init`?
**Answer:**
Downloads from the **Terraform Registry** (`registry.terraform.io`) and caches provider binaries in local `.terraform/providers/` directory.

---

### Q8: What is a Resource in Terraform?
**Answer:**
The core element in HCL representing a managed cloud infrastructure component (e.g., `aws_instance`, `aws_vpc`, `aws_s3_bucket`).

---

### Q9: What is a Data Source (`data` block) in Terraform?
**Answer:**
Data sources allow Terraform to **read / fetch information** about existing infrastructure resources created outside of Terraform (or by another stack) without creating or managing them.

```hcl
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}
```

---

### Q10: What is Terraform Registry?
**Answer:**
A centralized public/private repository hosting community and verified Terraform Providers and reusable Modules.

---

### Q11: What is `main.tf`, `variables.tf`, and `outputs.tf` standard structure?
**Answer:**
* `main.tf`: Primary entrypoint defining resource blocks and core architecture.
* `variables.tf`: Declarations of configurable input variables.
* `outputs.tf`: Exports values (IPs, URLs, IDs) after provisioning.

---

### Q12: Is Terraform Idempotent? What does Idempotency mean?
**Answer:**
Yes! **Idempotency** means running `terraform apply` multiple times with the exact same code produces the exact same result. If no code has changed, Terraform performs 0 modifications.

---

## Section 2: Terraform Architecture & Command Lifecycle (Q13 - Q25)

### Q13: Explain the 4 Primary Commands in Terraform Execution Lifecycle.
**Answer:**

```text
1. terraform init   ---> Initializes backend & downloads provider plugins
2. terraform plan   ---> Previews execution plan (Dry Run)
3. terraform apply  ---> Executes API calls to create/modify real infrastructure
4. terraform destroy---> Destroys all managed infrastructure resources
```

---

### Q14: What does `terraform init` do under the hood?
**Answer:**
1. Parses HCL files in current directory.
2. Configures remote backend storage (e.g. S3).
3. Downloads required provider plugin binaries into `.terraform/`.
4. Creates dependency lock file (`.terraform.lock.hcl`).

---

### Q15: What is `.terraform.lock.hcl` file and why MUST it be committed to Git?
**Answer:**
It locks exact provider dependency versions and cryptographic checksum hashes. Committing it to Git ensures every developer and CI/CD pipeline uses the identical provider versions, preventing unexpected breaking provider updates.

---

### Q16: What does `terraform plan` do?
**Answer:**
Compares your local HCL code against the current `terraform.tfstate` file and real-world cloud API state, generating a dry-run execution plan showing:
* `+` Resources to be **Created**.
* `~` Resources to be **Modified in-place**.
* `-` Resources to be **Destroyed**.

---

### Q17: What is `terraform plan -out=tfplan`?
**Answer:**
Saves the generated execution plan to an encrypted binary file `tfplan`. Passing `terraform apply tfplan` guarantees that ONLY the exact plan reviewed is executed in production without re-evaluating state.

---

### Q18: What is `terraform validate` vs `terraform fmt`?
**Answer:**
* `terraform fmt`: Automatically formats HCL code to conform to standard indentation styles.
* `terraform validate`: Checks HCL files for internal syntax and type consistency errors without querying cloud APIs.

---

### Q19: What is `terraform refresh`?
**Answer:**
Queries cloud provider APIs to update the local `terraform.tfstate` file to reflect real-world infrastructure states (detecting external manual changes).

---

### Q20: What is `terraform destroy` and how do you protect production resources from accidental destruction?
**Answer:**
Destroys all infrastructure managed by the state file.

**Protection:** Add `lifecycle` block inside resource definition:
```hcl
resource "aws_db_instance" "prod_db" {
  # ...
  lifecycle {
    prevent_destroy = true
  }
}
```

---

### Q21: What is `terraform show`?
**Answer:**
Inspects and outputs human-readable content of a state file or plan file.

---

### Q22: What is `terraform target` flag and when should you use it?
**Answer:**
`terraform apply -target=aws_instance.web_server` instructs Terraform to apply changes ONLY to a specific resource.
* *Warning:* Use ONLY for targeted emergency fixes; abusing `-target` causes state isolation drift.

---

### Q23: What is `terraform graph`?
**Answer:**
Generates a visual Directed Acyclic Graph (DAG) representation of resource dependencies rendered using Graphviz.

---

### Q24: What is `terraform console`?
**Answer:**
An interactive command-line shell used to test, evaluate, and debug HCL expressions, functions, and variables dynamically.

---

### Q25: How do you force re-creation of a specific resource without altering code?
**Answer:**
Use `-replace` flag in modern Terraform:
```bash
terraform apply -replace="aws_instance.web_server"
```
*(Legacy method: `terraform taint aws_instance.web_server`).*

---

## Section 3: Terraform HCL Syntax, Variables & Outputs (Q26 - Q38)

### Q26: What are Data Types supported in Terraform variables?
**Answer:**
* **Primitive Types:** `string`, `number`, `bool`.
* **Complex Types:** `list()`, `set()`, `map()`, `object()`, `tuple()`.

```hcl
variable "instance_config" {
  type = object({
    instance_type = string
    port          = number
    enable_public = bool
  })
  default = {
    instance_type = "t3.micro"
    port          = 80
    enable_public = true
  }
}
```

---

### Q27: How can you pass Input Variable values to Terraform? (Precedence order)
**Answer:**
Order of Precedence (Highest overrides Lowest):
1. `-var` or `-var-file` CLI flags (`terraform apply -var="region=us-east-1"`).
2. `*.auto.tfvars` files.
3. `terraform.tfvars` file.
4. Environment variables (`TF_VAR_variable_name`).
5. Default value inside `variables.tf`.

---

### Q28: What is `terraform.tfvars` file?
**Answer:**
A dedicated file storing explicit variable assignments in plaintext (`aws_region = "us-east-1"`).
* *Warning:* Add `terraform.tfvars` to `.gitignore` if it contains sensitive keys!

---

### Q29: How do you mark a Variable or Output as Sensitive in Terraform?
**Answer:**
Add `sensitive = true`. Prevents secret values from displaying in CLI logs or CI/CD build outputs.

```hcl
variable "db_password" {
  type      = string
  sensitive = true
}
```

---

### Q30: What is Output Values (`output` block) and why are they used?
**Answer:**
Exports values from provisioning.
1. Prints key details (Public IP, URL) to terminal after apply.
2. Allows parent modules to consume outputs from child modules.

---

### Q31: Explain Local Values (`locals` block).
**Answer:**
`locals` assign names to repeated expressions or calculations to avoid duplicating logic in HCL code.

```hcl
locals {
  common_tags = {
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
```

---

### Q32: Explain `count` meta-argument in Terraform.
**Answer:**
`count` creates multiple instances of a resource based on an integer value:

```hcl
resource "aws_instance" "server" {
  count         = 3
  ami           = data.aws_ami.ubuntu.id
  instance_type = "t3.micro"

  tags = {
    Name = "Server-${count.index}"
  }
}
```

---

### Q33: Explain `for_each` meta-argument in Terraform.
**Answer:**
`for_each` iterates over a map or set of strings to create multiple distinct resources identified by unique keys.

```hcl
resource "aws_iam_user" "dev_users" {
  for_each = toset(["alice", "bob", "charlie"])
  name     = each.key
}
```

---

### Q34: Compare `count` vs `for_each`. Why is `for_each` preferred for dynamic resources?
**Answer:**
* **`count`:** Identifies resources by **list index array position** (`server[0]`, `server[1]`). If you delete `server[0]`, Terraform shifts all array indexes, destroying and re-creating un-touched resources!
* **`for_each`:** Identifies resources by **unique map keys** (`users["alice"]`). Deleting one item affects ONLY that specific resource without touching others!

---

### Q35: What is `depends_on` meta-argument?
**Answer:**
Forces explicit creation dependency order when Terraform cannot automatically infer implicit relationships between resources.

```hcl
resource "aws_instance" "web" {
  # ...
  depends_on = [aws_internet_gateway.igw]
}
```

---

### Q36: What is `lifecycle` block options (`create_before_destroy`, `prevent_destroy`, `ignore_changes`)?
**Answer:**
* `create_before_destroy = true`: Creates replacement resource BEFORE destroying old one (Zero downtime updates).
* `prevent_destroy = true`: Rejects destroy actions on production databases/buckets.
* `ignore_changes = [tags]`: Ignores drift modifications to specific attributes made outside Terraform.

---

### Q37: How do conditional expressions work in Terraform?
**Answer:**
Uses ternary syntax: `condition ? true_val : false_val`.

```hcl
resource "aws_instance" "app" {
  count         = var.enable_server ? 1 : 0
  instance_type = var.environment == "prod" ? "t3.large" : "t3.micro"
}
```

---

### Q38: What are built-in HCL Functions? Give examples.
**Answer:**
* `lookup(map, key, default)`: Look up key in map.
* `element(list, index)`: Safely fetch element from list.
* `jsonencode(map)` / `jsondecode(string)`: Convert to/from JSON strings.
* `file(path)`: Reads local file contents.

---

## Section 4: Terraform State File Deep Dive (Q39 - Q50)

### Q39: What is `terraform.tfstate` file and why is it critical?
**Answer:**
The state file maps declarative HCL code to real-world cloud API resource IDs (`i-0123456789`). It acts as Terraform's single source of truth to track resource metadata and performance dependencies.

---

### Q40: What happens if `terraform.tfstate` is lost or corrupted?
**Answer:**
Terraform loses track of managed infrastructure. Running `terraform apply` will attempt to re-create existing cloud resources from scratch, causing resource collisions or duplicate infrastructure!

---

### Q41: Why MUST you NEVER edit `terraform.tfstate` manually?
**Answer:**
Manual edits corrupt JSON formatting or resource checksum dependencies, causing state corruption and unrecoverable `terraform plan` execution errors.

---

### Q42: Why is Local State storage dangerous for DevOps teams?
**Answer:**
1. **No Collaboration:** Teammates cannot see or apply updates concurrently.
2. **State Overwrites:** Race conditions overwrite state files.
3. **Security Vulnerability:** Plaintext passwords and secrets are exposed on local developer disk.

---

### Q43: How do you inspect state using `terraform state` CLI commands?
**Answer:**
```bash
# List all resources tracked in state
terraform state list

# Display details of a specific resource in state
terraform state show aws_instance.web_server

# Move/rename resource in state without destroying real cloud resource
terraform state mv aws_instance.old_name aws_instance.new_name

# Remove resource from state tracking without destroying real cloud resource
terraform state rm aws_instance.web_server
```

---

### Q44: What is `terraform import`?
**Answer:**
Imports existing cloud resources created manually via AWS Console into Terraform management by creating state mappings.

```bash
# 1. Write empty resource block in main.tf: resource "aws_s3_bucket" "my_bucket" {}
# 2. Run import command:
terraform import aws_s3_bucket.my_bucket my-manual-bucket-name
```

---

### Q45: Does `terraform import` automatically write HCL code for you?
**Answer:**
Prior to Terraform 1.5, NO! `import` updated state file only; you had to write matching HCL code manually.
* *Terraform 1.5+ feature:* Introduces declarative `import` block with automatic code generation (`terraform plan -generate-config-out=generated.tf`).

---

### Q46: What is State Drift (Configuration Drift)?
**Answer:**
Occurs when someone modifies cloud resources manually outside of Terraform (via AWS Console). `terraform plan` detects drift by comparing real cloud state against `.tfstate` file.

---

### Q47: How does Terraform handle secrets in state files?
**Answer:**
**State files store ALL attribute values in PLAINTEXT**, including sensitive DB passwords!
* *Remediation:* Store state files in encrypted remote backends (AWS S3 with SSE-KMS) with strict IAM bucket permissions.

---

### Q48: What is `terraform state rm` vs `terraform destroy`?
**Answer:**
* `terraform state rm`: Deletes resource tracking from `.tfstate` file. **The real AWS server is NOT destroyed.**
* `terraform destroy`: Deletes resource tracking AND **destroys the real physical AWS server**.

---

### Q49: What is `terraform state pull` and `terraform state push`?
**Answer:**
Commands used to download or manually upload raw JSON state content directly from remote backends.

---

### Q50: How do you migrate local state to a Remote Backend?
**Answer:**
Add `backend "s3"` block in `provider.tf` and run:
```bash
terraform init -migrate-state
```
