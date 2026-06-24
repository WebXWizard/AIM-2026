# DevOps Interview Prep: GitOps & ArgoCD

This module covers GitOps core principles, declarative deployments, push vs. pull deployment mechanisms, ArgoCD architecture, self-healing, and configuration drift.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is GitOps?
- **Answer**: GitOps is an operational framework that takes DevOps best practices used for application source code (like version control, collaboration, CI/CD) and applies them to infrastructure automation. It uses Git repositories as the single source of truth for the desired state of your infrastructure.

### Q2: What is the core difference between Push-based and Pull-based CD?
- **Answer**:
  - **Push-based CD**: A pipeline runner (like GitHub Actions or Jenkins) executes a script to actively log into target servers (or Kubernetes API) and push commands to run the deploy. (Requires target API keys/credentials stored in the pipeline).
  - **Pull-based CD**: A lightweight agent runs *inside* the target cluster (like ArgoCD) and continually checks the Git repository. If it finds a modification, it pulls the changes and applies them internally. (More secure; no target credentials exposed to external pipelines).

### Q3: What is ArgoCD?
- **Answer**: ArgoCD is a declarative, GitOps continuous delivery tool built natively for Kubernetes. It runs inside the cluster and automates the deployment of resources by keeping running workloads in sync with configurations saved in Git.

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q4: Explain the terms "Sync Status" and "OutofSync" in ArgoCD.
- **Answer**:
  - **Synced**: The live state of resources running in the Kubernetes cluster matches the declarative configuration files saved in the Git repository.
  - **OutOfSync**: There is a mismatch. For example, a developer updated a deployment replica count to `5` in Git, but the cluster is still running `3` replicas.

### Q5: What is Configuration Drift, and how does ArgoCD handle it?
- **Answer**: Configuration Drift occurs when someone makes manual changes directly in the live cluster (e.g. running `kubectl scale --replicas=10`) without updating the code in Git.
- **Handling**: ArgoCD detects the drift and marks the application `OutOfSync`. If **Self-Healing** is enabled, ArgoCD automatically overwrites the manual changes, scaling the deployment back to match the target state defined in Git.

### Q6: What are the benefits of GitOps for disaster recovery?
- **Answer**: Because Git contains the entire state of your applications and infrastructure, if a cluster is completely destroyed, you do not need to reconstruct resources manually. You simply spin up a new empty Kubernetes cluster, point ArgoCD to your Git repository, and it will automatically recreate the entire stack in minutes.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A developer makes a commit in Git, but ArgoCD does not deploy the changes immediately. How do you troubleshoot this sync delay?
- **Answer**:
  - By default, ArgoCD polls the target Git repository every **180 seconds (3 minutes)**.
  - **Troubleshooting & Fixes**:
    1. Check if the ArgoCD application controller has network access to the Git provider.
    2. Review controller logs for API rate-limiting blocks.
    3. **Eliminate poll lag**: Configure a **GitHub Webhook** pointing to your ArgoCD API server endpoint. Every time a push occurs, GitHub notifies ArgoCD instantly, triggering a sync within seconds instead of waiting for the 3-minute poll cycle.

### Scenario 2: You enabled automated self-healing, but a pod is stuck in a crash loop and ArgoCD is repeatedly trying to sync it, causing high CPU load. How do you resolve this?
- **Answer**:
  - **Immediate Action**: Temporarily disable the `selfHeal` option in the ArgoCD application sync policy:
    ```yaml
    syncPolicy:
      automated:
        prune: true
        selfHeal: false  # Disable to stop loops
    ```
  - **Investigation**: Fix the underlying container crash (missing environment variables, database unreachable) in your codebase, commit the fix, and then re-enable self-healing once the application runs stably.
