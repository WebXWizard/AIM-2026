# 🐞 Terraform Troubleshooting Runbook

This document describes common Terraform errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. State File Locked ("Error acquiring the state lock")

### Why the error occurs
You are running `terraform apply` or `plan`, but another developer, CI/CD pipeline, or background process has locked the state file (e.g. active DynamoDB lock). If a previous run aborted or crashed before releasing the lock, the lock remains active.

### How to identify it
The CLI prints locking errors:
```text
Error: Error acquiring the state lock
Error info:
  ID:          a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d
  Path:        prod-terraform-state-bucket/global/s3/terraform.tfstate
  Who:         username@workstation
```

### How to resolve it
1. If another developer is executing a change, wait for them to finish.
2. If the lock is orphaned due to a crashed pipeline, release the lock manually using the Lock ID printed in the error:
   ```bash
   terraform force-unlock a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d
   ```
3. Confirm with the team before running force-unlock to ensure you do not corrupt the state.

---

## 2. Resource Cycle Dependency ("Error: Cycle")

### Why the error occurs
You configured two resources that depend on each other (e.g., Resource A references Resource B's ID, and Resource B references Resource A's ID), creating a dependency loop that Terraform cannot resolve.

### How to identify it
Running `terraform plan` returns cycle errors:
```text
Error: Cycle: aws_security_group.sg_a, aws_security_group.sg_b
```

### How to resolve it
1. Inspect the HCL references between the conflicting resources.
2. Break the cycle by extracting parameters into independent resources (e.g., instead of defining circular rules *inside* two security groups, use the independent `aws_security_group_rule` resource).
3. Re-run `terraform validate` to check the updated graph.

---

## 3. "No valid AWS credentials found"

### Why the error occurs
The AWS provider plugin cannot authenticate because environment variables (`AWS_ACCESS_KEY_ID`), local credential files (`~/.aws/credentials`), or IAM instance roles are missing or expired.

### How to identify it
Running plans returns credentials errors:
```text
Error: error configuring Terraform AWS Provider: no valid credential sources for Terraform AWS Provider found.
```

### How to resolve it
1. Run `aws sts get-caller-identity` to check if your CLI credentials are active.
2. If keys are missing, run `aws configure` to re-enter them.
3. If executing inside a CI/CD runner VM, ensure the runner is granted the appropriate IAM Role profile permissions.
```
