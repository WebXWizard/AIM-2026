# 📋 GitHub Actions Revision Notes & Cheat Sheet

A concise quick-reference resource containing YAML structures, contexts variables, and GitHub CLI operations.

---

## 1. Quick Revision Notes

* **Workflow Paths**: All workflow files must be named `.yml` or `.yaml` and placed under the `.github/workflows/` directory.
* **Concurrency Gates**: Use `concurrency` blocks to cancel pending or running builds on new pushes to the same branch.
* **Artifact Sharing**: Pass build outputs between jobs using `actions/upload-artifact` and `actions/download-artifact`.
* **Token Permissions**: Scope the automatic `GITHUB_TOKEN` credentials inside the workflow file using the `permissions:` block.
* **OIDC Integration**: Configure OpenID Connect (OIDC) to federate authentication with cloud platforms, removing the need to store AWS/GCP access keys as secrets.

---

## 2. YAML Workflow Cheat Sheet

```yaml
name: Workflow Template

on:
  push:
    branches: [ main ]
  pull_request:
    types: [ opened, synchronized ]

jobs:
  run-tasks:
    runs-on: ubuntu-latest
    
    # Conditional logic
    if: github.actor != 'dependabot[bot]'
    
    steps:
      - name: Fetch repository
        uses: actions/checkout@v4
        
      - name: Cache dependencies
        uses: actions/cache@v4
        with:
          path: ~/.npm
          key: ${{ runner.os }}-node-${{ hashFiles('**/package-lock.json') }}
          
      - name: Run test script
        run: npm run test
```

---

## 3. GitHub CLI Command Guide

* **List Runs**:
  ```bash
  gh run list -w "Publish Container"
  ```
* **View Logs**:
  ```bash
  gh run view <run-id> --failed
  ```
* **Trigger Run**:
  ```bash
  gh workflow run deploy.yml -r dev-branch
  ```
* **Set Secrets**:
  ```bash
  gh secret set MY_SECRET -b "secret-value"
  ```

---

## 4. Summary

GitHub Actions is a powerful, event-driven CI/CD platform integrated directly into the GitHub repository ecosystem. Its yaml-defined workflows, hosted runner VMs, and extensive marketplace extensions make it the standard choice for modern cloud-native software automation.
```
