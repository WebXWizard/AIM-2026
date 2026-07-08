# 🐞 Helm Troubleshooting Runbook

This document describes common Helm errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Upgrade Blocked ("another operation is in progress")

### Why the error occurs
A previous deployment run (install or upgrade) failed or timed out midway. Helm keeps the release lock active in the revision secrets database, blocking subsequent upgrades.

### How to identify it
Upgrading returns the error message:
```text
Error: UPGRADE FAILED: another operation (install/upgrade/rollback) is in progress
```

### How to resolve it
1. List all releases in the namespace (including failed ones):
   ```bash
   helm list -a -n production
   ```
2. Roll back the release to the last healthy revision (e.g. revision 3):
   ```bash
   helm rollback prod-web 3 -n production
   ```
3. If the rollback fails, locate the secret for the pending/failed revision and delete it manually:
   ```bash
   kubectl get secrets -n production | grep sh.helm
   # Locate the secret for the failed run (e.g., sh.helm.release.v1.prod-web.v4)
   kubectl delete secret sh.helm.release.v1.prod-web.v4 -n production
   ```
4. Retry the upgrade.

---

## 2. Template Compilation Errors ("YAML parse error")

### Why the error occurs
Your templates contain invalid Go template formatting, mismatched double braces, or spacing/indentation mismatches that result in corrupted Kubernetes YAML.

### How to identify it
Installing or templating returns syntax errors:
```text
Error: YAML parse error on custom-web/templates/deployment.yaml: error converting YAML to JSON: yaml: line 15: mapping values are not allowed in this context
```

### How to resolve it
1. Run local compilation to output the raw generated YAML and inspect the line numbers:
   ```bash
   helm template test-run ./custom-web
   ```
2. Look at the lines around the error. Check for spacing alignment:
   * Standard Kubernetes properties must align exactly.
   * If using `nindent`, ensure you specify the correct count of spaces (e.g. `{{ .Values.config | nindent 8 }}`).
3. Verify that all template variables are spelled correctly matching `values.yaml` fields.

---

## 3. "Kubernetes cluster unreachable" CLI Error

### Why the error occurs
The Helm CLI cannot connect to the Kubernetes API Server. Helm v3 relies on the local user configuration (`~/.kube/config`).

### How to identify it
Running commands returns connection errors:
```text
Error: Kubernetes cluster unreachable: Get "https://127.0.0.1:6443/version": dial tcp 127.0.0.1:6443: connect: connection refused
```

### How to resolve it
1. Verify `kubectl` can connect to the cluster:
   ```bash
   kubectl cluster-info
   ```
2. If using Minikube, check if the cluster VM is running:
   ```bash
   minikube status
   ```
   Start if stopped: `minikube start`.
3. Check the `KUBECONFIG` environment variable path matches your config file.
```
