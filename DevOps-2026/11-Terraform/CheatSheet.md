# 📋 Terraform Revision Notes & Cheat Sheet

A concise quick-reference resource containing HCL variables, output parameters, lifecycle rules, and CLI arguments.

---

## 1. Quick Revision Notes

* **HCL Syntax**: HashiCorp Configuration Language. Declarative syntax defining desired end-states.
* **Remote Backend**: Storing state files in cloud object storage (S3) instead of local workstations to allow team collaboration.
* **State Locking**: Locking active state edits using DynamoDB tables to prevent concurrent deployment runs.
* **DAG Engine**: Directed Acyclic Graph compiled by Terraform Core to resolve dependencies and build resources concurrently.
* **import**: Command or HCL block used to bring manually provisioned cloud objects under Terraform state management.

---

## 2. Dynamic Resource Loops Syntax

### Using `count` (Basic loops)
```hcl
resource "aws_subnet" "subnets" {
  count      = 3
  vpc_id     = aws_vpc.main.id
  cidr_block = "10.0.${count.index}.0/24"
}
```

### Using `for_each` (Map-based loops)
```hcl
resource "aws_instance" "servers" {
  for_each      = toset(["web", "api", "worker"])
  ami           = "ami-012345"
  instance_type = "t3.micro"
  
  tags = {
    Name = each.key
  }
}
```

---

## 3. CLI Commands Reference

* **Initialize Working Dir**:
  ```bash
  terraform init
  ```
* **Verify Configuration Syntax**:
  ```bash
  terraform validate
  ```
* **Compile Dry-Run Plan**:
  ```bash
  terraform plan -out=tfplan
  ```
* **Execute Modifications**:
  ```bash
  terraform apply tfplan
  ```
* **Prune infrastructure**:
  ```bash
  terraform destroy -auto-approve
  ```
* **Auto-Format files**:
  ```bash
  terraform fmt -recursive
  ```
* **List State contents**:
  ```bash
  terraform state list
  ```

---

## 4. Summary

Terraform is HashiCorp's cloud-agnostic Infrastructure as Code engine. By compiling declarative HCL blueprints into Directed Acyclic Graphs and tracking resource metadata in remote state databases, it enables DevOps teams to automate cloud provisioning safely and reliably.
```
