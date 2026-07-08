# ❓ Phase 9 Interview Questions: Terraform (50+ Questions)

This compilation contains 50+ Terraform and Infrastructure as Code (IaC) interview questions and answers, covering resource lifecycles, states, and modules.

---

## 📂 Section 1: Core Mechanics & Lifecycles (1–25)

#### 1. What is Infrastructure as Code (IaC)?
A practice where infrastructure is defined, provisioned, and managed using machine-readable configuration files (code) rather than manual interactive configurations in cloud portals.

#### 2. What is Terraform and how does it work?
An open-source, declarative Infrastructure as Code tool created by HashiCorp. It uses HashiCorp Configuration Language (HCL) to describe the desired state of infrastructure. The Terraform engine resolves dependencies, compares the desired state to the real-world state using a state file, and generates plans to provision resources.

#### 3. Explain the difference between Declarative and Imperative IaC tools.
* **Declarative** (Terraform, CloudFormation): You define *what* the final target infrastructure should look like, and the tool figures out how to provision it.
* **Imperative** (Ansible, Chef): You define the exact step-by-step commands and scripts on *how* to achieve the configuration state.

#### 4. What is the default language used by Terraform?
HashiCorp Configuration Language (HCL).

#### 5. What are the four main commands in the core Terraform workflow?
1. `terraform init` (initializes directories and downloads provider plugins)
2. `terraform plan` (generates execution previews)
3. `terraform apply` (deploys configurations)
4. `terraform destroy` (removes provisioned infrastructure)

#### 6. What does `terraform init` do?
It initializes the working directory by parsing the configurations, downloading the required provider plugins (such as `aws` or `google` providers) from the HashiCorp Registry, and configuring the backend.

#### 7. What is a Provider in Terraform?
A plugin that acts as a translator between Terraform's core engine and the APIs of target cloud or SaaS platforms (e.g. AWS, Azure, GitHub, Docker).

#### 8. What is the Terraform State file and why is it critical?
A file (`terraform.tfstate`) that maps your configuration resources to real-world cloud resources, tracking metadata and dependencies. It is the single source of truth for Terraform to identify what changes to apply during a run.

#### 9. What is a Remote Backend?
A configuration that stores the Terraform state file in a remote location (e.g. Amazon S3, HashiCorp Consul, Terraform Cloud) rather than on the local workstation disk, enabling team collaboration and security.

#### 10. Explain what State Locking is and why it is necessary.
A mechanism that prevents concurrent execution of write operations on the same state file. If two engineers run `terraform apply` at the same time, it could corrupt the state file. Locking (e.g., via DynamoDB table) ensures only one write operation runs at a time.

#### 11. How do you recover from a "locked state" error if a run crashed?
Locate the lock ID from the error message and run `terraform force-unlock <lock-id>` to manually release the lock.

#### 12. What is a Resource Block in Terraform?
A block that defines a physical or logical infrastructure object to be created in the target cloud (e.g. an EC2 instance, a route table, a database):
```hcl
resource "aws_instance" "web" {
  ami           = "ami-xxx"
  instance_type = "t2.micro"
}
```

#### 13. What is a Data Source Block?
A block that allows Terraform to query and fetch information from APIs outside of the active workspace configuration (e.g. fetching the latest Ubuntu AMI ID from AWS):
```hcl
data "aws_ami" "ubuntu" {
  most_recent = true
  # filter rules...
}
```

#### 14. What are Input Variables?
Parameters that act as function arguments for your Terraform configurations, allowing customization without modifying the core HCL code.

#### 15. What are Output Values?
Information returned by Terraform after a successful deployment, useful for displaying details like public IP addresses or resource IDs to the console.

#### 16. What is a Local Variable (locals)?
A variable defined within a configuration block to store calculated values or avoid repeating expressions, acts like a local constant within modules.

#### 17. What is a Terraform Module?
A reusable collection of Terraform configuration files grouped in a directory, acting as a blueprint for provisioning sets of resources (e.g. standard VPC module).

#### 18. What is the difference between Root Module and Child Module?
* **Root Module**: The main directory containing the HCL configurations you execute (`terraform apply` is run here).
* **Child Module**: A module called from within the root module configuration to provision specific resources.

#### 19. What is the purpose of the `.terraform` folder?
A local cache directory created during `terraform init`. It contains the downloaded provider plugins, modules references, and backend configurations. It should be excluded from Git version control.

#### 20. What is a lockfile (`.terraform.lock.hcl`)?
A file introduced in Terraform 0.14 that records the exact versions and checksums of the provider plugins used in the workspace, ensuring consistent provider versions across all team workstations.

#### 21. Explain what `terraform refresh` does.
Queries the cloud provider APIs to update the local `terraform.tfstate` file with the current real-world status of resources, without modifying active configurations or cloud objects.

#### 22. What does `terraform validate` do?
Validates the syntax and internal consistency of configurations in the working directory (e.g. checking for missing arguments or undeclared variables) without calling cloud APIs.

#### 23. What does `terraform fmt` do?
Automatically rewrites all Terraform configuration files in the directory to follow standard formatting and indentation rules, ensuring clean code.

#### 24. What is a Resource Dependency in Terraform?
A relationship where one resource depends on another to be created first (e.g., an EC2 instance depends on a Security Group).

#### 25. Explain the difference between Implicit Dependency and Explicit Dependency.
* **Implicit Dependency**: Terraform detects relationships automatically when you reference another resource's attributes (e.g., `security_groups = [aws_security_group.web.id]`).
* **Explicit Dependency**: You define relationships manually using the `depends_on` meta-argument when Terraform cannot deduce the order automatically.

---

## 🛠️ Section 2: Advanced State & Module Logic (26–50+)

#### 26. What does `terraform state rm` do?
Removes a resource from the Terraform state file. The physical resource in the cloud is **not** deleted; Terraform simply stops tracking it.

#### 27. What does `terraform import` do?
Imports existing cloud resources (created manually or by other tools) into the Terraform state file, allowing Terraform to manage them. You must write matching HCL code for the resource manually.

#### 28. What is a Terraform Workspace?
A feature that allows you to manage multiple distinct state files from the same configuration directory, useful for separating environments (e.g. dev, qa, prod) using the same code.

#### 29. What is the difference between `count` and `for_each`?
* `count` creates a specified number of resources using an index. It is simple but can cause issues if items are deleted from the middle of a list, causing resource renaming.
* `for_each` loops over a map or set of strings, binding resources to keys. It is more robust for managing lists dynamically.

#### 30. How do you handle sensitive data (like passwords) in Terraform?
Use the `sensitive = true` attribute on variables to mask their values in console outputs and logs. However, note that these values will still be written in plain text inside the `terraform.tfstate` file, so secure the state file backend.

#### 31. Explain what a Null Resource (`null_resource`) is.
A resource that does not provision any real cloud objects. It is used to run local-exec or remote-exec provisioners, or to orchestrate workflows based on triggers.

#### 32. What is a Provisioner in Terraform?
A feature used to execute scripts locally (on the machine running Terraform) or remotely (on the created VM) after resource creation (e.g. `local-exec` or `remote-exec`). It is considered a last resort.

#### 33. Why are Provisioners considered a last resort in Terraform?
They do not follow declarative state management. If a provisioner fails, Terraform doesn't automatically track the partial script execution, making states non-reproducible. Configuration management tools (like Ansible) are preferred.

#### 34. What is configuration drift and how does Terraform detect it?
Configuration drift occurs when real-world cloud resources are modified manually outside of Terraform. Terraform detects it during `terraform plan` by comparing the state file (updated during refresh) with the code configurations.

#### 35. Explain the dynamic block in Terraform.
A feature that allows you to generate nested configuration blocks (like multiple `ingress` rules in a security group) dynamically using a loop.

#### 36. What is the Terraform Registry?
A centralized directory of public providers and modules shared by HashiCorp, cloud providers, and the community.

#### 37. What happens if a resource creation fails during `terraform apply`?
Terraform marks the resource as "tainted" in the state file. On the next apply run, Terraform will destroy the tainted resource and attempt to recreate it.

#### 38. How do you manually mark a resource to be recreated on the next run?
Run `terraform taint <resource-address>` (or in newer versions, use the `-replace` flag during apply: `terraform apply -replace="aws_instance.web"`).

#### 39. What is Sentinel in HashiCorp Terraform?
An embedded Policy-as-Code framework used in Terraform Enterprise and Cloud to enforce compliance guardrails (e.g. blocking deployment of non-t2 instances).

#### 40. Explain the role of `terraform.tfvars` file.
A file used to define values for input variables automatically, allowing you to separate variable definitions from target values.

#### 41. How do you pass variables to Terraform via the command line?
Use the `-var` flag:
```bash
terraform apply -var="instance_type=t2.micro"
```

#### 42. Explain what lifecycle blocks do in HCL.
A block used to customize resource creation behaviors, such as `create_before_destroy` (creates new resource before deleting old one) or `prevent_destroy` (blocks accidental deletion).

#### 43. What does `prevent_destroy = true` do?
A lifecycle flag that blocks Terraform from running a destroy operation on that specific resource, protecting critical databases or networks from accidental deletion.

#### 44. What is the difference between Terraform OSS and Terraform Enterprise?
* OSS: Open-source CLI tool managed locally.
* Enterprise: Paid, self-hosted platform providing team UI, role-based access control, remote runs, and policy guardrails.

#### 45. Explain how to manage multiple AWS accounts using provider aliases.
Define multiple provider blocks with unique aliases, and pass the target provider to specific resource blocks:
```hcl
provider "aws" {
  alias  = "west"
  region = "us-west-2"
}
resource "aws_instance" "app" {
  provider = aws.west
}
```

#### 46. What is the difference between local-exec and remote-exec?
* `local-exec` runs a script locally on the machine executing Terraform.
* `remote-exec` connects to the created VM (via SSH/WinRM) to run scripts inside it.

#### 47. Explain what a target option does in plan/apply.
Limits the plan or apply run to a specific resource block: `terraform apply -target=aws_instance.web`. Use with caution.

#### 48. What is the purpose of `terraform output` command?
Queries and prints the values of defined outputs from the active state file to the terminal.

#### 49. How does Terraform handle circular dependencies?
Terraform will fail and output a dependency cycle error. You must refactor the configurations to break the circular dependency.

#### 50. How do you configure Terraform to show verbose debug logs?
Set the `TF_LOG` environment variable:
```bash
export TF_LOG=DEBUG
```
