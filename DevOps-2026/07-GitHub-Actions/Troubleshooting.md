# 🐞 GitHub Actions Troubleshooting Runbook

This document describes common GitHub Actions errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. GITHUB_TOKEN Permission Denied ("Resource not accessible by integration")

### Why the error occurs
A workflow step (like pushing an image to GHCR or creating a release tag) tried to execute an write operation, but the automatic `GITHUB_TOKEN` is configured with default read-only permissions in the repository Settings.

### How to identify it
The step fails during execution, displaying logs:
```text
Error: Resource not accessible by integration
Process completed with exit code 403.
```

### How to resolve it
1. You can configure global settings: Go to repository Settings -> **Actions** -> **General** -> Under **Workflow permissions**, select **Read and write permissions**.
2. **Preferred Way**: Declare fine-grained permissions explicitly in the YAML file at the workflow or job level:
   ```yaml
   permissions:
     contents: read
     packages: write
     releases: write
   ```

---

## 2. Secrets Masked or Unresolved Empty Variables

### Why the error occurs
A step evaluates a secret (like `${{ secrets.DOCKER_PASS }}`), but the output is empty or the connection fails because the secret is not declared in the repository or is misspelled.

### How to identify it
The deployment fails during authentication with errors like `password parameter is empty` or `login failed`.
If you print the variable `echo "Pass: ${{ secrets.DOCKER_PASS }}"`, the console output shows:
```text
Pass: 
# If empty, the secret is unresolved. If populated, it prints as 'Pass: ***'
```

### How to resolve it
1. Verify the secret is declared in the repository under **Settings** -> **Secrets and variables** -> **Actions**.
2. Verify the variable spelling matches exactly (e.g. `secrets.DOCKER_PASS` vs `secrets.Docker_Pass`).
3. Note: Secrets are not accessible in workflows triggered by forks/pull requests from external contributors for security reasons.

---

## 3. Runner Offline or Connection Drops

### Why the error occurs
A workflow scheduled to run on `self-hosted` sits in a queued state forever. The self-hosted runner service has crashed or cannot reach GitHub's server due to firewall constraints.

### How to identify it
The workflow run dashboard displays:
```text
Waiting for a runner to pick up this job...
```
Navigate to **Settings** -> **Actions** -> **Runners** and verify the status of the target runner is red ("Offline").

### How to resolve it
1. SSH into the runner server and check the service status:
   ```bash
   sudo ./svc.sh status
   ```
2. If stopped, restart the service:
   ```bash
   sudo ./svc.sh start
   ```
3. Check outbound port rules: The runner must have outbound internet access via port 443 (HTTPS) to connect back to GitHub.
```
