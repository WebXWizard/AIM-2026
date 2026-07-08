# 🏗️ Chapter 11: Terraform Infrastructure as Code (IaC)

Welcome to Chapter 11 of the **DevOps Master Handbook**. This chapter introduces Infrastructure as Code (IaC), Terraform declarative execution engines, state files management, providers, and resource dependency mapping.

---

## 1. Introduction

**Terraform** is an open-source Infrastructure as Code (IaC) tool created by HashiCorp. It allows developers and SREs to define, provision, and version cloud infrastructure (VPCs, virtual machines, DNS records, databases) using a human-readable, declarative configuration language called **HashiCorp Configuration Language (HCL)**.

---

## 2. Why do we need this?

In modern cloud engineering:
1. **Infrastructure as Code**: Manage infrastructure using the same software practices as application code (version control, peer review, pull requests, automated testing).
2. **Multi-Cloud Provisioning**: Use a single tool to provision resources across AWS, GCP, Azure, Kubernetes, and on-premises platforms.
3. **Declarative Management**: Define the desired end-state of your infrastructure (e.g. "I want 3 EC2 instances and 1 load balancer"), and let Terraform calculate the execution steps.
4. **State Management**: Maintain a record of mapped physical resources in a state file, enabling incremental configuration updates.

---

## 3. Problem it solves

Before Infrastructure as Code and Terraform:
* **Manual Setup Errors**: Provisioning servers required clicking buttons in cloud web consoles. Administrators missed security configurations, leading to drifts and security leaks.
* **Lack of Visibility**: It was impossible to audit what infrastructure resources existed in an account or who created them without manual inspection.
* **Replication Bottlenecks**: Duplicating a production environment for testing took days or weeks of manual rebuilding.

Terraform solved this by making infrastructure definition **declarative and repeatable**. A single command compiles your HCL code and replicates exact environments globally in minutes.

---

## 4. Real-World Analogy

Think of Terraform as the **Blueprint and Construction Foreman for a Building**:
* **The HCL Code** is the **Architectural Blueprint**: It defines the final structure (e.g., "3 bedrooms, 2 bathrooms, 1 kitchen"). It does not specify the sequence of nailing boards.
* **The Terraform CLI** is the **Construction Foreman**:
  * He reads the blueprint.
  * He checks the current site status (**State File**).
  * If the site is empty, he calculates which walls to build first (**Dependency Graph**).
  * If you update the blueprint to add a window, he does not tear down the house; he only cuts out the new window (**Incremental Updates**).
* **Providers** are the **Subcontractors**: (e.g., the AWS plumber, the Google electrician, the DNS painter) who speak the specific cloud APIs.

---

## 5. Terraform Architecture & Flow Diagrams

### Core Engine and Providers Topology
The Terraform Core engine reads your HCL configurations, merges them with the active State file, creates a resource dependency graph, and commands Cloud Providers via RPC plugins.

```text
 +-------------------------------------------------------------------------+
 |                              Terraform Core                             |
 |  - Parses HCL Configs (*.tf)                                            |
 |  - Evaluates State database (terraform.tfstate)                         |
 |  - Builds Resource Dependency Graph                                     |
 +--------------------+--------------------------------+--------------------+
                      │ RPC API Plugins                │ RPC API Plugins
                      ▼                                ▼
 +--------------------+------------+      +------------+--------------------+
 |           AWS Provider          |      |        Kubernetes Provider     |
 |  - Translates requests to AWS   |      |  - Translates requests to K8s  |
 |    REST API calls               |      |    API manifest requests       |
 +---------------------------------+      +---------------------------------+
```

### Flow Diagram: Lifecycle of a Terraform Apply Run
```mermaid
sequenceDiagram
    autonumber
    Developer->>Terraform CLI: Run terraform apply
    Terraform CLI->>Provider Plugin: Initialize client session API
    Terraform CLI->>State File / Backend: Lock state database & refresh state metadata
    State File / Backend-->>Terraform CLI: Return active state JSON
    Terraform CLI->>Cloud API (AWS): Query resource states (Verify drift)
    Cloud API (AWS)-->>Terraform CLI: Return active cloud properties
    Terraform CLI->>Terraform CLI: Compile Execution Plan (Dry Run Diff)
    Terraform CLI-->>Developer: Display Plan: X to Add, Y to Change, Z to Destroy. Prompts: Yes/No
    Developer->>Terraform CLI: Type 'yes'
    Terraform CLI->>Provider Plugin: Send creation payloads
    Provider Plugin->>Cloud API (AWS): Send HTTP REST requests to create resources
    Cloud API (AWS)-->>Provider Plugin: Return created resources metadata
    Provider Plugin-->>Terraform CLI: Return success payload
    Terraform CLI->>State File / Backend: Update state file JSON & release lock
    Terraform CLI-->>Developer: Output: Apply complete!
```

---

## 6. Internal Working

1. **State Tracking**: Terraform saves metadata about your infrastructure (IP addresses, resource IDs, dependencies) in a JSON file (`terraform.tfstate`). When run, Terraform refreshes this state by querying the cloud provider APIs directly, detecting manual changes ("drift").
2. **Dependency Graphing**: Terraform reads configurations and compiles a Directed Acyclic Graph (DAG) of resource dependencies. This allows it to provision independent resources concurrently while ensuring dependent resources (e.g. an EC2 instance requiring a subnet ID) wait for upstream resources to create first.
3. **Plan & Apply Phases**: During the `plan` phase, Terraform compares your configuration code with the state file and details the changes it will apply. The `apply` phase executes the API calls.

---

## 7. Core Components & Concepts

1. **Providers**: Plugins that communicate with target APIs (e.g., `aws`, `google`, `kubernetes`).
2. **Resources**: The physical or virtual objects to be provisioned (e.g., `aws_instance`, `aws_vpc`).
3. **Data Sources**: Read-only queries to fetch data from cloud APIs (e.g., querying active AMI lists).
4. **State File**: The database mapping code definitions to physical resources.
5. **Variables (Inputs)**: Custom values to parameterize templates.
6. **Outputs**: System values exported after provisioning (e.g., database connection IPs).

---

## 8. Installation & Setup: Terraform Bootstrap

Bootstrap Terraform on your workstation or controller node:

1. **Import HashiCorp GPG Keys**:
   ```bash
   sudo apt-get update && sudo apt-get install -y gnupg software-properties-common curl
   wget -O- https://apt.releases.hashicorp.com/gpg | \
     gpg --dearmor | \
     sudo tee /usr/share/keyrings/hashicorp-archive-keyring.gpg > /dev/null
   ```
2. **Add HashiCorp Repository**:
   ```bash
   echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] \
     https://apt.releases.hashicorp.com/ $(lsb_release -cs) main" | \
     sudo tee /etc/apt/sources.list.d/hashicorp.list
   ```
3. **Install Terraform CLI**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y terraform
   ```
4. **Verify Installation**:
   ```bash
   terraform -version
   # Returns active CLI version information
   ```
