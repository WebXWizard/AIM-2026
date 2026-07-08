# 🏭 Production Operations & Best Practices: ArgoCD & GitOps

This document details how companies manage enterprise-scale GitOps pipelines, configure secure multi-tenant project policies, optimize reconciliation intervals, and avoid common synchronization mistakes.

---

## 1. Production Example: Multi-Cluster GitOps Architecture

In enterprise deployments, SRE teams manage multiple Kubernetes clusters (e.g. dev, staging, production) from a single control cluster:

```text
 [Central Management Cluster] (Runs ArgoCD Server)
  ├── Registers Destination Cluster: staging-eks-us-east-1
  ├── Registers Destination Cluster: production-eks-us-east-1
  └── Projects:
       ├── Dev-Project (RBAC to staging cluster namespaces only)
       └── Prod-Project (RBAC to production cluster namespaces only)
```

By centralizing the controller, we limit the cluster-admin credential exposure to a single control cluster. ArgoCD communicates with destination clusters using standard service account tokens configured in destination namespaces.

---

## 2. Real DevOps Scenario: Rebuilding a Cluster from Disaster in Minutes

### Problem
Due to a misconfigured cloud script, a production EKS cluster was deleted. The company had no active backups of the running cluster state.

### Resolution
Because they used a GitOps workflow with ArgoCD, recovery was completed within minutes of bootstrapping the new cluster infrastructure:

1. **Provisioned base cluster**: Bootstrapped a new, clean EKS cluster using Terraform.
2. **Bootstrapped ArgoCD**: Installed the ArgoCD controller stack in the new cluster.
3. **Applied Root Bootstrap**: Applied the master "App-of-Apps" manifest mapping to the GitOps configuration repository:
   ```bash
   kubectl apply -f root-bootstrap.yaml -n argocd
   ```
4. **Result**: ArgoCD pulled the configuration repository and automatically recreated all namespaces, deployments, services, ingress routing rules, and configuration parameters in the new cluster, restoring full service with zero manual reconstruction.

---

## 3. Security Best Practices

1. **Configure Projects (AppProjects)**: Avoid using the `default` project in production. Create custom project configurations that restrict:
   * Permitted destination clusters and namespaces.
   * Permitted target resources kinds (e.g., block apps in the backend project from creating cluster-wide ClusterRoles or custom CRDs).
2. **Restrict admin login**: Disable the default `admin` user account once SSO integration is complete.
3. **Use Webhook Token Signatures**: Ensure incoming payloads from Git repositories are validated using secret tokens to prevent spoofing.

---

## 4. Performance Optimization

1. **Configure Git Webhooks**: By default, ArgoCD polls Git every 3 minutes. For instant updates, configure Git webhooks (GitHub, GitLab) to push notifications to ArgoCD endpoints (`/api/webhook`), triggering immediate reconciliation.
2. **Enable Redis Caching**: Scale the internal Redis cache size to handle large numbers of target manifests, reducing processing times in `argocd-repo-server`.
3. **Fine-tune manifest generation limits**: Increase resource limit limits on the repo-server to prevent memory eviction crashes when compiling heavy Helm configurations.

---

## 5. Common Configuration Mistakes

* **Enabling Auto-Sync with Prune globally**: Enabling auto-pruning without restrictions. If a developer accidentally deletes a directory in Git, ArgoCD will immediately delete those resources in the cluster, potentially causing data loss.
* **Committing secrets in plain text**: Storing secrets directly in Git repositories. Use integrations like Sealed Secrets or Vault.
* **Manually editing cluster resources**: Editing active resources via kubectl. If self-healing is active, ArgoCD will revert the change, causing conflicts. If disabled, configuration drift occurs.
* **Exposing the Server API publicly without SSL**: Accessing the API server over plain HTTP, exposing credentials to traffic sniffers. Always enforce HTTPS.
```
