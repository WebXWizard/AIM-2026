# 🏭 Production Operations & Best Practices: Helm

This document details how companies manage enterprise-scale Helm packages, configure private chart registries, optimize template rendering, and avoid common package administration mistakes.

---

## 1. Production Example: Centralized Chart Repositories & Artifact Hubs

In enterprise environments, SRE teams do not share charts using local directory files. Instead, they package and publish compiled charts to centralized repositories (like ChartMuseum, Harbor, or AWS ECR OCI registries):

```text
 [Developer Git Push] ──> [CI/CD Pipeline] ──> [Helm Package] ──> [Push to Harbor Registry] ──> [SRE runs: helm install from registry]
```

* **OCI Registries Integration**: Helm v3 supports pushing charts directly to OCI-compliant container registries:
   ```bash
   helm package ./my-app-chart
   helm push my-app-chart-1.2.0.tgz oci://harbor.internal.com/charts
   ```
* **GitOps Alignment**: This allows SREs to version infrastructure packages identical to application code images, pulling tested charts from secure corporate registries.

---

## 2. Real DevOps Scenario: Handling Failed Upgrades with Graceful Rollbacks

### Problem
An update was deployed to a production API service. A developer changed an environment variable name, causing the application containers to crash loop immediately. Because the deployment pipeline did not check for health, the broken containers replaced all healthy instances, resulting in a production outage.

### Resolution
We updated the deployment pipeline configurations to enforce health checks, timeouts, and atomic rollbacks:

1. **Enforce Atomic Upgrades**: Modified the CI/CD pipeline command to use `--atomic` and `--cleanup-on-fail`:
   ```bash
   helm upgrade prod-web ./my-app-chart \
     --install \
     --atomic \
     --cleanup-on-fail \
     --timeout 5m0s
   ```
   * **`--atomic`**: Directs Helm to wait for all resources to reach a healthy state. If any pod crashes or fails readiness probes within 5 minutes, the upgrade is aborted and rolled back to the previous healthy revision automatically.
   * **`--cleanup-on-fail`**: Ensures any newly created services or resources that failed are deleted.
2. **Result**: Upgrades now fail safely without causing user downtime.

---

## 3. Security Best Practices

1. **Never Store Secrets in values.yaml**: Avoid hardcoding database passwords or API keys. Use placeholders and populate them at runtime using values injection, or integrate external secrets operators (like SealedSecrets or HashiCorp Vault).
2. **Restrict Namespace Privileges**: Do not run Helm with cluster-admin scopes. Configure limited RBAC roles matching the specific deployment namespace.
3. **Verify Chart Signatures**: Enable digital signatures verification during installation to prevent loading compromised packages:
   ```bash
   helm install --verify --keyring secring.gpg my-release ./my-chart
   ```

---

## 4. Performance Optimization

1. **Leverage `.helmignore`**: Add build logs, testing folders, and local git histories to `.helmignore`. This prevents Helm from uploading unnecessary files to the Kubernetes API, reducing execution times.
2. **Use Named Templates for common labels**: Standardize labels across resources using helper templates to prevent compilation anomalies.
3. **Control History limits**: By default, Helm retains all historical revisions. Limit this to 10 versions to prevent secret metadata bloat:
   ```bash
   helm upgrade my-release ./my-chart --history-max 10
   ```

---

## 5. Common Configuration Mistakes

* **Mismatched Indentation in templates**: Using spaces incorrectly when parsing lists (e.g. configuring `indent` instead of `nindent`), producing invalid YAML.
* **Not using dry-run tests**: Triggering upgrades directly on production nodes without executing `helm template` or `--dry-run` to preview the generated manifests.
* **Forgetting dependency updates**: Committing charts with references to sub-charts without running `helm dependency update` to download packages locally.
* **Hardcoding Host/IP values**: Hardcoding cluster domains or IP addresses inside templates, preventing the chart from being reused across dev and staging.
