# 📋 Terraform Cheat Sheet (One-Page Reference)

A handy cheat sheet for essential Terraform command line interface execution and configurations.

---

## 💻 Core Command Lifecycle

* **`terraform init`** - Initializes a new or existing Terraform working directory by downloading providers.
* **`terraform plan`** - Generates and displays an execution plan showing actions to match config files.
* **`terraform apply`** - Executes plan actions to deploy infrastructure configurations.
* **`terraform apply -auto-approve`** - Applies changes without prompting for manual confirmation.
* **`terraform destroy`** - Destroys all managed infrastructure resources.
* **`terraform destroy -target=aws_instance.web`** - Destroys only a specific resource.

---

## 🔍 Validation & State Utilities

* **`terraform validate`** - Validates the configuration files in a directory for syntax errors.
* **`terraform fmt`** - Rewrites configuration files to follow canonical formatting guidelines.
* **`terraform show`** - Displays a human-readable representation of the active state file.
* **`terraform state list`** - Lists all resources tracked in the current state file.
* **`terraform state rm <resource>`** - Removes a resource from the state file (stops tracking it, does not delete it).
* **`terraform import <resource> <id>`** - Imports existing real-world resources into the Terraform state file.
* **`terraform refresh`** - Updates the state file to match the current real-world status of resources.
* **`terraform force-unlock <lock-id>`** - Manually releases a stuck state lock.

---

## 🗂️ Workspaces (Multi-Environment)

* **`terraform workspace list`** - Lists all available workspaces in the directory.
* **`terraform workspace new <name>`** - Creates a new workspace.
* **`terraform workspace select <name>`** - Switches to a target workspace.
* **`terraform workspace show`** - Displays the active workspace name.

---

## 📁 HCL Variable Blocks Reference

### Input Variable:
```hcl
variable "instance_count" {
  type        = number
  default     = 2
  description = "Number of instances to boot"
}
```

### Output Value:
```hcl
output "alb_dns_name" {
  value       = aws_lb.external.dns_name
  description = "Public ALB address"
}
```
