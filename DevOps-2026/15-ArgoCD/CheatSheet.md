# 📋 ArgoCD Revision Notes & Cheat Sheet

A concise quick-reference resource containing annotations, CLI parameters, and sync states.

---

## 1. Quick Revision Notes

* **GitOps Continuous Delivery**: Pull-based deployment model where Git is the single source of truth for cluster state configurations.
* **Reconciliation Loop**: The core worker process that constantly evaluates drift between active cluster resources and the Git repository.
* **Self-Heal**: Automatically reverts manual changes made directly inside the cluster back to the Git target configuration.
* **Prune**: Automatically deletes Kubernetes resources from the cluster if they are removed from the Git repository.
* **Sync Waves**: Allows ordering deployment steps. Resources with lower wave values (e.g. -1, 1) deploy before higher values (e.g. 5).

---

## 2. Sync Annotations Reference

### Sync Wave Ordering
```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "5"
```

### Sync Hooks Lifecycle
```yaml
metadata:
  annotations:
    argocd.argoproj.io/hook: PreSync # Runs before sync changes are applied
    # Alternate hooks: Sync, PostSync, SyncFail
```

### Delete Policy on Success
```yaml
metadata:
  annotations:
    argocd.argoproj.io/hook-delete-policy: HookSucceeded # Deletes task pod after success
```

---

## 3. CLI Commands Reference

* **Register CLI session**:
  ```bash
  argocd login <server-ip> --username admin --password <pass> --insecure
  ```
* **Update password credentials**:
  ```bash
  argocd account update-password
  ```
* **List registered applications**:
  ```bash
  argocd app list
  ```
* **Sync application state**:
  ```bash
  argocd app sync <app-name>
  ```
* **Verify drift diffs**:
  ```bash
  argocd app diff <app-name>
  ```
* **Terminate stuck sync**:
  ```bash
  argocd app terminate-op <app-name>
  ```
* **Delete application from control**:
  ```bash
  argocd app delete <app-name>
  ```

---

## 4. Summary

ArgoCD is the premier GitOps deployment engine for Kubernetes. By continuously reconciling running clusters against version-controlled Git configurations, enforcing drift corrections, and providing granular rollout pipelines, it eliminates manual operations, providing secure, traceable container deliveries.
```
