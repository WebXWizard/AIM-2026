# DevOps Master Curriculum: Module 08 - Terraform (IaC)

This module provides a production-grade, deep-dive guide to Terraform and Infrastructure as Code (IaC) for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Terraform is an open-source Infrastructure as Code (IaC) tool created by HashiCorp. It allows developers to define, provision, and version cloud and on-premises infrastructure safely and efficiently using a high-level configuration language called HashiCorp Configuration Language (HCL).

### Why is it used?
Managing cloud infrastructure through the web console is slow, prone to errors, and impossible to replicate consistently. Terraform allows you to define your networks, virtual machines, and databases in text files. These files can be version controlled, reviewed in pull requests, and executed automatically to build identical environments (Dev, Staging, Prod).

### What problem does it solve?
1. **Infrastructure Drift**: Ensures environments match configurations exactly.
2. **Manual Errors**: Replaces manual console clicks, preventing configuration mistakes.
3. **Speed of Deployment**: Enables spawning entire datacenters in minutes using automation.

### Real-World Analogy
Think of Terraform as a blueprint printer for a builder. If building infrastructure manually is like a builder laying bricks, wiring outlets, and installing doors from memory, Terraform is the blueprint. You feed the blueprint into the printer (Terraform interpreter), and it automatically constructs the building according to the design specification. If you change a window dimension on the blueprint, the printer replaces only that window.

### Basic Architecture

```text
    [ Terraform Configuration File (.tf) ]
                     │ (terraform plan/apply)
                     ▼
             [ Terraform Core ]
            (creates dependency graph)
                     │
         ┌───────────┴───────────┐
         ▼                       ▼
   [ State File ]           [ Providers ]
  (terraform.tfstate)     (AWS, Azure, K8s)
         │                       │ (API Calls)
         ▼                       ▼
   [ Target Cloud / Local Infrastructure ]
```

---

## 2. Internal Working

### Declarative Execution Engine
Terraform is declarative: you describe the *desired end-state* of the infrastructure, and Terraform determines the steps required to achieve that state.
1. **Dependency Graph**: Terraform reads HCL files, builds a Directed Acyclic Graph (DAG) of all resources, and determines the correct creation sequence (e.g. creating a VPC before creating subnets).
2. **Parallel Operations**: Resources that do not depend on each other are provisioned concurrently (default 10 threads).

### State Management & Concurrency
* **`terraform.tfstate`**: A JSON file mapping your HCL resources to real-world cloud IDs.
* **State Locking**: Prevents race conditions (e.g. two developers running `apply` concurrently). During modifications, Terraform locks the state file (using DynamoDB on AWS or native Locks on GCS) and unlocks it on completion.

### Lifecycle Phases
* **`terraform init`**: Downloads the providers (plugins) declared in configurations.
* **`terraform plan`**: Compares HCL files against the current state file and prints a execution plan (what will be created, modified, or destroyed).
* **`terraform apply`**: Executes the API calls to provision the resources and updates the state file.
* **`terraform destroy`**: Purges all resources declared in the configuration files.

---

## 3. Production Usage

### Enterprise Layout
In production, organizations separate state files by environment and layer:
* **Remote State Backend**: Store state files in S3/GCS with DynamoDB/Firestore locking.
* **Modular Structure**: Write reusable modules to standardize resource creation (e.g. a standard VPC module that automatically creates public/private subnets, NAT gateways, and flow logs).

---

## 4. Hands-On Labs

### Beginner Lab: Local Files Provisioning
Get familiar with HCL syntax and state modifications.

1. Create configuration file `main.tf`:
   ```hcl
   terraform {
     required_version = ">= 1.5.0"
   }
   
   resource "local_file" "welcome" {
     filename = "${path.module}/welcome.txt"
     content  = "Welcome to DevOps Mastery with Terraform!"
   }
   ```
2. Initialize and apply:
   ```bash
   terraform init
   terraform plan
   terraform apply -auto-approve
   ```
3. Inspect `terraform.tfstate`.

### Intermediate Lab: Modular VPC Configuration on AWS
Define reusable modules to spin up network components.

1. **Write Sub-Module** in `./modules/vpc/main.tf`:
   ```hcl
   variable "vpc_cidr" {
     type = string
   }
   
   resource "aws_vpc" "main" {
     cidr_block           = var.vpc_cidr
     enable_dns_hostnames = true
     tags = { Name = "devops-vpc" }
   }
   
   output "vpc_id" {
     value = aws_vpc.main.id
   }
   ```
2. **Root Configuration** `main.tf`:
   ```hcl
   provider "aws" {
     region = "us-east-1"
   }
   
   module "network" {
     source   = "./modules/vpc"
     vpc_cidr = "10.0.0.0/16"
   }
   
   output "created_vpc_id" {
     value = module.network.vpc_id
   }
   ```
3. Initialize and apply:
   ```bash
   terraform init
   terraform apply
   ```

### Advanced Lab: Safe Remote State Backend with DynamoDB Locks
1. Define S3 and DynamoDB resources for the state backend first.
2. Define the backend configuration:
   ```hcl
   # backend.tf
   terraform {
     backend "s3" {
       bucket         = "prod-terraform-state-bucket"
       key            = "global/s3/terraform.tfstate"
       region         = "us-east-1"
       dynamodb_table = "prod-tflocks"
       encrypt        = true
     }
   }
   ```
3. Migrate local state to the remote S3 backend:
   ```bash
   terraform init -migrate-state
   ```

---

## 5. DevOps Perspective

* **CI/CD Integration**: Pipelines run automated syntax and policy checks before merging code:
  `terraform fmt -check` ➔ `terraform validate` ➔ `tflint` ➔ `terraform plan`.
* **GitOps & IaC**: State drift is checked regularly. Pipelines run scheduled plans to detect if manual adjustments have occurred in the cloud console.

---

## 6. Troubleshooting

### Real-World Incident: State Lock Conflicts (Error: State Locked)
* **Symptom**: Execution fails with error `Error: Error acquiring the state lock: ConditionalCheckFailedException`.
* **Root Cause**: A previous `apply` operation crashed abruptly before releasing the DynamoDB lock, or another developer is currently executing an update.
* **Recovery & Debugging Steps**:
  1. Verify if another team member is running updates.
  2. If the lock is orphaned, retrieve the Lock Info ID from the terminal output.
  3. Force unlock the state reference:
     ```bash
     terraform force-unlock <lock-id>
     ```

### Triage Commands Cheat Sheet
* `terraform state list`: List all resources tracked in the active state file.
* `terraform show`: Print a human-readable representation of the active state.
* `terraform taint <resource>`: Flag a resource for destruction and recreation during the next apply run.

---

## 7. Best Practices

* **Always Version Pin Providers**: Prevent breaking changes by locking provider versions:
  ```hcl
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  ```
* **Variables Validation**: Define type checks and constraints on inputs:
  ```hcl
  variable "port" {
    type = number
    validation {
      condition     = var.port >= 1 && var.port <= 65535
      error_message = "Port must be between 1 and 65535."
    }
  }
  ```
* **Protect Sensitive Values**: Mark variables as sensitive to prevent output leakages:
  ```hcl
  variable "db_password" {
    type      = string
    sensitive = true
  }
  ```

---

## 8. Security

### Secrets Handling
Never commit password variables or local state files containing sensitive data to version control. Use `.gitignore` to block `.tfstate` and `.tfvars` files. Retrieve secrets dynamically from key vaults at runtime.

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is Infrastructure as Code (IaC)?**
   - *Answer*: The practice of managing and provisioning infrastructure using machine-readable configuration files rather than manual web console configurations.

2. **What is the difference between Declarative and Imperative tools?**
   - *Answer*: Declarative tools (like Terraform) define the desired end-state. Imperative tools (like Ansible) define the specific step-by-step commands to achieve that state.

3. **What is the purpose of `terraform init`?**
   - *Answer*: Downloads provider plugins, configures remote backends, and prepares the workspace for execution.

4. **What is the Terraform State File?**
   - *Answer*: A JSON file mapping your local configurations to real-world cloud resources.

5. **What is the difference between `terraform plan` and `terraform apply`?**
   - *Answer*: `plan` prints a preview of the changes to be made. `apply` actually executes the API calls to provision the resources.

6. **What is a Provider in Terraform?**
   - *Answer*: A plugin that translates Terraform configuration code into API calls for a specific cloud provider (e.g. AWS, Azure, GCP).

7. **How do you define input variables in Terraform?**
   - *Answer*: Using the `variable` block:
     `variable "region" { type = string }`

8. **What does `terraform destroy` do?**
   - *Answer*: Deletes all resources tracked in the state file.

9. **What is a Module in Terraform?**
   - *Answer*: A container for multiple resources used to package and share reusable infrastructure configurations.

10. **What is the default filename for input variables?**
    - *Answer*: `terraform.tfvars`.

### Intermediate Questions (10)

11. **Explain the purpose of state locking.**
    - *Answer*: Prevents race conditions by locking the state file during execution, preventing other users from running modifications concurrently.

12. **What is the difference between local backend and S3 remote backend?**
    - *Answer*: Local backend stores state on your local laptop disk. S3 remote backend stores state in an S3 bucket, supporting shared state and locking (via DynamoDB).

13. **How do you handle sensitive variables to prevent them from showing in logs?**
    - *Answer*: Declare the variable as `sensitive = true` in configurations, and use environment variables (`TF_VAR_db_password`) to pass them.

14. **What is a dynamic block in Terraform HCL?**
    - *Answer*: A block that allows you to generate nested configuration blocks dynamically based on lists or maps.

15. **What is the difference between `count` and `for_each`?**
    - *Answer*: `count` creates a specific number of resources using numeric lists. `for_each` creates resources based on sets or maps, which is safer because removing an item doesn't trigger shifted index recreations.

16. **Explain the purpose of output variables.**
   - *Answer*: Exposes resource information to the CLI terminal output, or passes attributes from a child module to the parent configuration.

17. **What is `terraform state rm` used for?**
    - *Answer*: Removes a resource from the state file without deleting the actual resource in the cloud.

18. **Explain the difference between `terraform taint` and `terraform apply -replace`.**
    - *Answer*: `taint` flags a resource for recreation in the state file (requires separate apply). `-replace` flags a resource for recreation directly on-the-fly during the apply command.

19. **What is a data source in Terraform?**
    - *Answer*: Allows you to query and import read-only information from cloud APIs (e.g. querying active AMIs) without managing the resource.

20. **What is the difference between `terraform.tfstate` and `terraform.tfstate.backup`?**
    - *Answer*: `terraform.tfstate` is the active state file. `terraform.tfstate.backup` is the copy of the state file created immediately prior to the latest modification.

### Advanced Questions (21-30)

21. **How does Terraform compile its Directed Acyclic Graph (DAG)?**
    - *Answer*: Terraform parses HCL files, identifies dependencies (via variable references like `aws_subnet.main.vpc_id`), and builds a graph of nodes. It traverses the graph using topological sorting to determine the execution path.

22. **What is the difference between import blocks and the old `terraform import` command?**
    - *Answer*: The old command imports resource states but requires manual HCL authorship. The new `import` block allows declarative code generation during init/plan.

23. **How do you handle circular dependency errors in Terraform?**
    - *Answer*: By splitting resources or utilizing intermediate bridging resources (e.g. configuring security group rules as separate `aws_security_group_rule` resources rather than inline blocks).

24. **Explain how `local-exec` provisioners behave during failure.**
    - *Answer*: By default, if a `local-exec` script returns a non-zero exit status code, the resource is flagged as tainted. SREs configure `on_failure = continue` to bypass this.

25. **What is the difference between Terraform workspaces and different state backends?**
    - *Answer*: Workspaces partition state inside the *same* backend configuration. Managing separate state files is preferred for different environment pipelines to prevent security boundary drift.

26. **Explain how `prevent_destroy` lifecycle parameter works.**
    - *Answer*: A safety configuration that causes plan commands to throw an error if the execution path triggers a deletion of the resource (e.g. protecting databases).

27. **What is the difference between `terraform refresh` and `terraform plan`?**
    - *Answer*: `refresh` queries cloud APIs to update the state file. `plan` compares the HCL files against the refreshed state to show pending modifications.

28. **Explain the purpose of `terraform providers schema` output.**
    - *Answer*: Prints the JSON schema definition of all resources supported by active providers, useful for writing automation or validating configs.

29. **What is the difference between standard module sourcing and git-based sourcing?**
    - *Answer*: Standard sourcing loads local directories. Git-based sourcing fetches modules from version control repositories, supporting version pinning:
      `source = "git::https://github.com/org/repo.git?ref=v1.2.0"`.

30. **Explain how Terraform handles null values.**
    - *Answer*: Setting an attribute to `null` instructs Terraform to omit it from the API calls, allowing the cloud provider to apply its default settings.

### Scenario-Based Questions (31-40)

31. **A developer manually modified a Security Group rule in the cloud console. How does Terraform reconcile this?**
    - *Answer*: During the next plan, Terraform queries the cloud API, detects the mismatch (drift), and generates a plan to revert the manual changes to match the HCL configuration.

32. **Your state file got corrupted. How do you recover?**
    - *Answer*: Restore the state file from the remote S3 bucket's S3 versioning history, or use `terraform.tfstate.backup` to restore the state locally.

33. **You need to import an existing RDS instance into Terraform tracking. How do you do it?**
    - *Answer*: Declare the resource block in HCL, then run:
      `terraform import aws_db_instance.my_db <db-identifier>`

34. **You modified the region variable but want to check impacts without touching active workloads. How?**
    - *Answer*: Run: `terraform plan` to view a preview of changes.

35. **Your apply fails because the AMI ID in your configuration no longer exists. How do you resolve this?**
    - *Answer*: Update the HCL configuration to use a data source to query active AMIs dynamically rather than using static hardcoded IDs.

36. **How do you rename a resource block without recreating the actual cloud resource?**
    - *Answer*: Use the `moved` block in HCL to declare the rename:
      ```hcl
      moved {
        from = aws_instance.old_name
        to   = aws_instance.new_name
      }
      ```

37. **Your team needs to share state files, but two developers run apply concurrently. What happens?**
    - *Answer*: The second developer receives a conditional lock error and execution is aborted until the first developer finishes.

38. **An apply failed midway because of a network outage. How do you repair?**
    - *Answer*: Terraform updates the state file up to the last successful API call. Run `terraform plan` to reconcile.

39. **How do you configure a resource to be created only if a specific condition is met?**
    - *Answer*: Configure the `count` attribute using conditional logic:
      `count = var.create_resource ? 1 : 0`

40. **How do you force Terraform to recreate a specific resource without altering HCL configs?**
    - *Answer*: Run: `terraform apply -replace="aws_instance.web"`.

### Real Production Questions (41-50)

41. **How do you format all Terraform HCL files recursively in a directory?**
    - *Answer*: Run: `terraform fmt -recursive`.

42. **What is the purpose of `terraform validate`?**
    - *Answer*: Verifies the syntax, structure, and type consistency of HCL files before planning.

43. **How do you output variables in JSON format?**
    - *Answer*: Run: `terraform output -json`.

44. **What is the difference between local values and variables?**
   - *Answer*: Variables are inputs passed to the module. Locals are private, internal constants used to perform computations and simplify HCL code.

45. **How do you reference an attribute from another resource in HCL?**
    - *Answer*: Use interpolation syntax: `<resource_type>.<name>.<attribute>` (e.g. `aws_vpc.main.id`).

46. **What is the default concurrency limit of Terraform?**
    - *Answer*: 10 resource creations in parallel.

47. **How do you change the local provider caching directory?**
    - *Answer*: Configure the environment variable: `TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"`.

48. **What does the lifecycle parameter `create_before_destroy` do?**
    - *Answer*: Instructs Terraform to provision a new resource before destroying the old one during updates (useful for zero-downtime upgrades).

49. **How do you verify if provider plugins match checksums?**
    - *Answer*: Terraform generates a `.terraform.lock.hcl` file containing hashes of all installed provider plugins.

50. **How do you write output variables to a file?**
    - *Answer*: Run: `terraform output > output.txt`.

---

## 10. Real-World Scenarios

### Playbook: Reconciling Console Drift
1. Run `terraform plan`.
2. Inspect resources flagged with modifications.
3. Review changes with the team.
4. Run `terraform apply` to overwrite console drift.

---

## 11. Mini Projects

### Project: Production Multi-Tier AWS Network IaC
Provision a secure dual-tier network VPC on AWS using Terraform.

Save as `main.tf`:
```hcl
provider "aws" {
  region = "us-east-1"
}

resource "aws_vpc" "prod" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  tags                 = { Name = "production-vpc" }
}

resource "aws_subnet" "public_a" {
  vpc_id            = aws_vpc.prod.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = "us-east-1a"
  tags                 = { Name = "pub-sub-a" }
}

resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.prod.id
  cidr_block        = "10.0.10.0/24"
  availability_zone = "us-east-1a"
  tags                 = { Name = "priv-sub-a" }
}
```

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `terraform fmt`: Format HCL code.
* `terraform force-unlock <id>`: Force unlock state file.

---

## 13. Documentation & Resources
* [Terraform Registry Portal](https://registry.terraform.io/)
* Recommended Book: *Terraform Up & Running* by Yevgeniy Brikman.

---

## 14. Interviewer Mindset
* **Red Flags**: Committing state files, hardcoding AWS credentials in HCL, ignoring `.terraform.lock.hcl`, or not understanding remote locking backends.

---

## 15. Resume Perspective
* **ATS Keywords**: Terraform, IaC, HCL, tfstate, State Locking, S3 Backend, DynamoDB, Terraform Modules, Workspaces.
* **Resume Bullet Points**:
  - *"Provisioned high-availability VPC networks and database structures using Terraform HCL, standardizing remote state locks and preventing environment drifts."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic provider usage, resource creation, and local-exec scripting.
* **Junior DevOps (1 Year)**: Building reusable modules, configuring remote S3 backends with DynamoDB locking, and importing existing resource states.

---

## 17. Final Assessment

### 25 MCQs
1. **Which command downloads provider plugins?**
   - A) terraform plan
   - B) terraform init
   - C) terraform apply
   - D) terraform validate
   - *Answer*: B (terraform init)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a modular Terraform configuration that provisions a secure S3 bucket with versioning enabled, an IAM role with read-only permissions to the bucket, and configures an S3 remote backend with DynamoDB locking for the state file.
