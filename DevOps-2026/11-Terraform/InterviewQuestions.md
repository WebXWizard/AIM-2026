# ❓ Chapter 11 Interview Questions: Terraform

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the purpose of the Terraform state file (`terraform.tfstate`)?
**Answer**: The state file is a JSON database that maps the resources defined in your HCL code to the actual physical resources provisioned in the cloud provider.
It is critical for:
* **Tracking Metadata**: Recording resource properties (like host IDs or private IPs) needed by downstream resources.
* **Detecting Drift**: Comparing the code with the active cloud state at runtime to identify manual resource updates.
* **Optimizing Performance**: Caching resource properties to speed up execution planning.

#### Q2. Explain the difference between `terraform plan` and `terraform apply`.
**Answer**:
* **`terraform plan`**: A dry-run validation step. It reads configuration files, queries the cloud API, matches the state file, and creates an execution plan listing what resources will be created, changed, or destroyed. It does not modify infrastructure.
* **`terraform apply`**: Executes the changes detailed in the plan. It sends API requests to cloud providers to provision the resources and updates the state file upon completion.

---

### B. Intermediate Level

#### Q3. Why is state locking important and how do you configure it?
**Answer**:
* **Importance**: If two developers or pipelines run `terraform apply` concurrently on the same state file, they can overwrite each other's changes or corrupt the state. State locking prevents this by locking the state during a run, blocking other executions.
* **Configuration**: We configure remote state locking by specifying an S3 bucket (for storage) and a DynamoDB table (for lock management) inside the backend block:
  ```hcl
  backend "s3" {
    bucket         = "my-state-bucket"
    dynamodb_table = "terraform-locks"
  }
  ```

#### Q4. What is the difference between Resources and Data Sources in HCL?
**Answer**:
* **Resource (`resource`)**: A declaration to **create and manage** an infrastructure object (e.g. `aws_instance`). Terraform creates, updates, and deletes this object based on the lifecycle.
* **Data Source (`data`)**: A read-only query to **fetch** information from cloud provider APIs (e.g., fetching a list of active VPCs or an AMI ID). It does not create new infrastructure objects.

---

### C. Advanced Level

#### Q5. Explain the difference between a Module and a Provider in Terraform.
**Answer**:
* **Provider**: A plugin compiled by HashiCorp or the community (e.g. AWS or Kubernetes provider). It acts as the translation layer, converting HCL resource requests into specific API calls.
* **Module**: A container folder containing a collection of `.tf` files. It acts as a template, packaging groups of resources (like a standard VPC role or an application cluster) to encourage reuse.

#### Q6. A resource was created manually in the AWS Console. How do you bring it under Terraform management?
**Answer**: We import manual resources using the **`terraform import`** command or the modern `import` block:
1. Declare a matching resource placeholder in your code:
   ```hcl
   resource "aws_instance" "manual_server" {
     # Leave empty or add basic configs
   }
   ```
2. Run the import command mapping the code address to the physical resource ID:
   ```bash
   terraform import aws_instance.manual_server i-0123456789abcdef0
   ```
3. Run `terraform plan` and adjust the HCL code attributes until the plan outputs 0 changes, aligning the code with the imported state.

---

### E. HR & Scenario Level

#### Q7. A database state file got corrupted during an apply run, and the pipeline failed. How do you recover?
**Answer**:
1. **Restore Backup**: Remote backends like S3 store history versions of the state. I go to S3 versioning and restore the last healthy state file version (`terraform.tfstate`).
2. **Re-sync State**: Run `terraform refresh` or `terraform plan` to verify the state matches active cloud resources.
3. **Targeted State Manipulation**: If a specific resource is corrupted, use `terraform state rm` or `terraform state mv` to edit the metadata state securely.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which command downloads provider plugins and configures remote backends?
   * A) `terraform plan`
   * B) `terraform init` (Correct)
   * C) `terraform apply`
   * D) `terraform validate`
2. What format is the local state file saved in?
   * A) YAML
   * B) XML
   * C) JSON (Correct)
   * D) HCL
3. Which AWS service is commonly used to lock Terraform state files?
   * A) S3
   * B) DynamoDB (Correct)
   * C) IAM
   * D) RDS
4. What is the declarative language used to write Terraform files called?
   * A) JSON
   * B) HCL (Correct)
   * C) YAML
   * D) Python
5. What directive fetches read-only information from cloud providers?
   * A) `resource`
   * B) `data` (Correct)
   * C) `variable`
   * D) `output`
6. Which command validates syntax and code consistency without querying cloud APIs?
   * A) `terraform plan`
   * B) `terraform validate` (Correct)
   * C) `terraform refresh`
   * D) `terraform show`
7. What command removes physical cloud resources managed by Terraform?
   * A) `terraform delete`
   * B) `terraform destroy` (Correct)
   * C) `terraform state rm`
   * D) `terraform clean`
8. How do you reference an output variable `db_ip` from a module named `database`?
   * A) `var.db_ip`
   * B) `module.database.db_ip` (Correct)
   * C) `database.db_ip`
   * D) `output.database.db_ip`
9. What file automatically loads default values for input variables?
   * A) `terraform.tfstate`
   * B) `terraform.tfvars` (Correct)
   * C) `variables.tf`
   * D) `main.tf`
10. Which command formats HCL files to standard spacing guidelines?
    * A) `terraform validate`
    * B) `terraform fmt` (Correct)
    * C) `terraform clean`
    * D) `terraform verify`

### B. 10 Theory Questions
1. Describe the difference between declarative and imperative programming.
2. Explain the purpose of remote backends and why storing state files locally is bad in production.
3. How does Terraform handle resource dependency graphing (DAG)?
4. What is the role of variables in HCL configurations?
5. Explain how the `lifecycle` block blocks accidental resource destruction.
6. What is a workspace in Terraform and how do you use it?
7. Explain what provisioners do and why they should be avoided.
8. Describe how local-exec differs from remote-exec provisioners.
9. Explain what drift detection is and how Terraform resolves it.
10. How does the `terraform import` command bring untracked resources under control?

### C. 10 Practical Terminal Tasks
1. Install Terraform on a Linux machine.
2. Initialize a directory with a newly added AWS provider block.
3. Validate HCL syntax inside a directory.
4. Auto-format all HCL files recursively in a directory.
5. Create an execution plan saving the output as `tfplan`.
6. Apply a compiled execution plan `tfplan`.
7. List all active resources tracked in the state file.
8. Destroy a single resource using target flags without deleting the entire stack.
9. Verify the version of Terraform CLI installed.
10. Retrieve details of a tracked resource named `aws_instance.web` from state.

### D. 5 Scenario Questions
1. **Scenario**: You run `terraform apply` but it crashes with `State Locked`. Another developer's pipeline aborted midway, leaving the DynamoDB lock active. How do you force unlock the state?
2. **Scenario**: You want to deploy staging and production environments using the same HCL code, but keeping their state files isolated. How do you configure this?
3. **Scenario**: You need to create an EC2 instance only if a variable `deploy_server` is set to true. How do you write this conditional resource?
4. **Scenario**: You have 10 identical subnets to create. How do you avoid copy-pasting the resource block 10 times?
5. **Scenario**: You want to display the public IP of an EC2 instance after the apply run finishes. How do you configure this output?
