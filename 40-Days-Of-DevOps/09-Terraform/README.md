# 🏗️ Phase 9: Infrastructure as Code with Terraform (Days 32–34)

This phase covers Terraform fundamentals, HashiCorp Configuration Language (HCL), providers, resource blocks, state tracking, modules, and secure remote backend locks.

---

## 🏗️ Infrastructure as Code & Workflow Lifecycle

Terraform is a declarative Infrastructure as Code (IaC) tool that allows you to provision and manage cloud infrastructure using simple configuration files.

### Terraform Core Workflow
```mermaid
graph TD
    Write["Write: Define resources in HCL (.tf files)"] --> Init["Init: Download providers & plugins (terraform init)"]
    Init --> Plan["Plan: Preview changes to apply (terraform plan)"]
    Plan --> Apply["Apply: Deploy infrastructure (terraform apply)"]
    Apply --> Destroy["Destroy: Tear down resources (terraform destroy)"]
    
    style Write fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Init fill:#aec7e8,stroke:#333,stroke-width:2px
    style Plan fill:#ffbb78,stroke:#333,stroke-width:2px
    style Apply fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
    style Destroy fill:#d62728,stroke:#333,stroke-width:2px,color:#fff
```

* **`terraform init`**: Initializes the working directory containing configuration files. It downloads the required provider plugins (e.g. AWS, GCP providers).
* **`terraform plan`**: Creates an execution plan. It queries the cloud APIs to determine what changes are needed to transition the current state to the desired configuration state.
* **`terraform apply`**: Executes the actions proposed in the execution plan to create, update, or destroy target infrastructure resources.

---

## 💾 State Management & Remote Lockouts

Terraform tracks the configuration mapping of your real-world cloud resources inside a state file named `terraform.tfstate`.

### Local vs. Remote State
* **Local State**: State file is stored on your local disk. It prevents team collaboration and exposes secrets in plain text.
* **Remote State**: State file is stored in a secure remote backend (e.g. AWS S3 bucket). This supports team collaboration, encryption at rest, and centralized state tracking.

### State Locking
When running changes, multiple users might execute `terraform apply` simultaneously, which can corrupt the state file. Terraform uses a locking mechanism (e.g. DynamoDB on AWS) to lock the state during modifications.

```mermaid
sequenceDiagram
    autonumber
    Engineer1->>Terraform: Execute terraform apply
    Terraform->>DynamoDB Table: Check/Create Lock Key
    DynamoDB Table-->>Terraform: Lock Acquired
    Terraform->>AWS Cloud: Provision Resource (EC2)
    AWS Cloud-->>Terraform: Resource Created Successfully
    Terraform->>S3 Backend: Update terraform.tfstate File
    Terraform->>DynamoDB Table: Delete Lock Key (Release Lock)
    Note over Engineer2: If Engineer 2 runs apply concurrently,<br/>DynamoDB returns: "State Locked"
```

---

## 📦 Terraform Modules

Modules are self-contained packages of Terraform configurations that manage a specific group of resources. They allow you to write reusable, dry infrastructure blocks.

### Directory Layout
```text
project-root/
├── main.tf                 <─── Call child modules (root config)
├── variables.tf            <─── Input parameters for root
├── outputs.tf              <─── Output values to print
└── modules/
    └── vpc/                <─── Child Module
        ├── main.tf         <─── Create subnets, route tables
        ├── variables.tf    <─── Inputs (e.g. vpc_cidr)
        └── outputs.tf      <─── Outputs (e.g. vpc_id)
```

---

## 🐞 Troubleshooting Guide

### 1. Locked State Errors
**Symptom**: `Error: Error acquiring the state lock`
```text
Reason: Another team member is running apply, or a previous run was force-killed, leaving the lock active in DynamoDB.
Fix Steps:
1. Identify the Lock Info ID from the error output.
2. If verified that no other process is active, force-release the lock:
   terraform force-unlock <LOCK-ID>
```

### 2. Configuration Drift Issues
**Symptom**: Resources were modified manually in the AWS Console, and the local configuration file is out of sync.
```bash
# 1. Update the state file to reflect the real-world cloud state:
terraform refresh

# 2. View configuration differences:
terraform plan
# Terraform will propose modifying or replacing resources to match the TF code.
```
