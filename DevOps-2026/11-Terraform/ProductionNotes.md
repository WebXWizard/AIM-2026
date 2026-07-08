# 🏭 Production Operations & Best Practices: Terraform

This document details how companies manage Terraform at scale in production, design multi-account state hierarchies, secure access tokens, and avoid common IaC design mistakes.

---

## 1. Production Example: Centralized GitOps Infrastructure Pipelines

In mature SRE teams, developers do not run `terraform apply` from their laptops. Instead, they use a **GitOps workflow** managed by automation platforms (like Atlantis, Terraform Cloud, or GitHub Actions):

```text
 [Developer PR] ──> [Atlantis Runs plan] ──> [PR Comments Plan Output] ──> [Lead Approves PR] ──> [Atlantis runs apply & merges code]
```

* **Atlantis Flow**: When a developer opens a Pull Request modifying HCL code, Atlantis catches the webhook, runs `terraform plan`, and pastes the plan output directly as a comment in the PR.
* **Review Gate**: Peer review is performed directly inside the PR.
* **Execution**: Once approved, typing `/apply` in the PR triggers Atlantis to execute the apply run and merge the code to `main`. This maintains a complete audit trail of infrastructure changes in git.

---

## 2. Real DevOps Scenario: Recovering from Destroy Disasters

### Problem
An engineer wanted to modify a subnet range and ran a playbook. Because Nginx instances depended on the subnet, Terraform compiled a plan that would destroy the subnet and all running VM web instances. The engineer auto-approved the plan without checking, resulting in a production outage.

### Preventative Resolution
We implemented safety gates in the code and pipeline to prevent accidental resource deletion:

1. **`prevent_destroy` Lifecycle block**: Configured lifecycle protections on production databases and VPC resources:
   ```hcl
   resource "aws_db_instance" "prod_db" {
     # ...
     lifecycle {
       prevent_destroy = true
     }
   }
   ```
   *If a plan attempts to destroy a resource with prevent_destroy active, the plan fails immediately.*
2. **`create_before_destroy` Lifecycle block**: Ensures Terraform provisions new replacement resources before destroying the old ones, minimizing downtime during upgrades:
   ```hcl
   lifecycle {
     create_before_destroy = true
   }
   ```
3. **Restricted Auto-Approve**: Banned `-auto-approve` flags in production deployment pipelines, forcing manual plan validation.

---

## 3. Security Best Practices

1. **Lock State Bucket Access**: The `terraform.tfstate` file stores all resource metadata in plain text, including database passwords and private keys. Lock S3 state bucket permissions to prevent unauthorized access.
2. **Use Vault for Variables**: Never hardcode database passwords in `variables.tf` or `terraform.tfvars`. Retrieve them at runtime using Data Sources (e.g. AWS Secrets Manager data source).
3. **Configure State File Encryption**: Ensure S3 server-side encryption is enabled on S3 state buckets (`encrypt = true`).

---

## 4. Performance Optimization

1. **Scale State Files (Micro-states)**: Do not store your entire company's infrastructure in a single state file. Split resources into separate directories (e.g. `network`, `database`, `compute`) with independent state files, reducing plan speeds and blast radii.
2. **Limit Refresh Queries**: In large state files, plans are slow because Terraform queries all cloud resources. Use target flags to refresh only specific resources during debugging:
   ```bash
   terraform plan -target=aws_instance.web
   ```
3. **Use `-parallelism` limits**: Restrict or increase parallel API query counts (default is 10) depending on cloud rate limit thresholds.

---

## 5. Common IaC Design Mistakes

* **Committing the `.terraform/` directory**: Committing downloaded provider binary plugins and local settings to Git. Add `.terraform/` to `.gitignore`.
* **Not version-pinning Providers**: Leaving providers unpinned. If an upstream provider updates, your code may fail to compile during the next pipeline run.
* **Hardcoding Environment Variables**: Hardcoding region or account IDs instead of using input variables.
* **Modifying State Manually**: Directly editing the `terraform.tfstate` JSON file using text editors, corrupting metadata signatures. Always use `terraform state` CLI commands.
```
