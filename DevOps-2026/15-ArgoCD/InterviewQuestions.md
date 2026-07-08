# ❓ Chapter 15 Interview Questions: ArgoCD & GitOps

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is GitOps, and how does it differ from traditional CI/CD pipelines?
**Answer**:
* **Traditional CI/CD**: A push-based model (e.g. using Jenkins or GitHub Actions). The runner is triggered by code commits, builds artifacts, and connects to the cluster using credentials to push changes.
* **GitOps**: A pull-based model. Git is the single source of truth. An agent (like ArgoCD) runs inside the cluster, polling Git for changes and pulling them to apply. It also detects manual cluster modifications and reverts them.

#### Q2. Explain the purpose of the Application CRD in ArgoCD.
**Answer**: The Application Custom Resource Definition (CRD) is the primary configuration resource in ArgoCD. It defines the mapping between a source Git repository (URL, branch, folder path) and a target Kubernetes destination cluster API endpoint and namespace.

---

### B. Intermediate Level

#### Q3. Explain the difference between Auto-Sync, Prune, and Self-Heal in ArgoCD.
**Answer**:
* **Auto-Sync**: Automatically triggers synchronization when a new commit is detected in Git, aligning the cluster with the repository.
* **Prune**: Removes resources in the cluster that are deleted from the Git repository (disabled by default to prevent accidental data loss).
* **Self-Heal**: Automatically reverts manual changes made directly inside the cluster, reconciling the state back to the configuration declared in Git.

#### Q4. What is the difference between an Application and an App-of-Apps pattern in ArgoCD?
**Answer**:
* **Application**: Manages a single application stack mapped to a single Git folder path.
* **App-of-Apps Pattern**: A design pattern where a master ArgoCD Application resource points to a Git folder containing *other* ArgoCD Application manifests. This allows SREs to deploy and bootstrap dozens of separate services across clusters with a single master application.

---

### C. Advanced Level

#### Q5. How does ArgoCD handle secrets securely, since committing plain text secrets to Git is banned?
**Answer**: In GitOps, plain text secrets are never committed to Git. Instead, companies use secure secrets management integrations:
1. **Sealed Secrets**: Encrypts secrets locally using a public key. The encrypted secret (`SealedSecret`) can be committed to Git. A controller inside the cluster decrypts it using a private key.
2. **External Secrets Operator (ESO)**: Connects to cloud secret stores (like AWS Secrets Manager or HashiCorp Vault) to fetch secrets dynamically at runtime, creating local Kubernetes Secrets inside the namespace.
3. **ArgoCD Vault Plugin**: Resolves vault placeholders in templates before applying manifests to the API.

#### Q6. What are Sync Waves and Sync Hooks in ArgoCD?
**Answer**:
* **Sync Waves**: Allow ordering resource creation during synchronization. By adding annotations (e.g. `argocd.argoproj.io/sync-wave: "1"`), we can ensure database resources are created and healthy before starting application containers (which might run in wave 2 or 3).
* **Sync Hooks**: Trigger scripts or tasks at specific lifecycle stages of a sync (e.g., running database migrations `PreSync` or sending Slack alerts `PostSync`).

---

### D. HR & Scenario Level

#### Q7. You push a change to Git, but ArgoCD does not sync, showing status "OutOfSync" with a warning "Sync failed: cluster is locked". How do you troubleshoot?
**Answer**: I follow a structured debugging path:
1. **Analyze Application Logs**: Click the application in the ArgoCD Web UI and inspect the warning details, or run:
   ```bash
   argocd app get web-app-prod
   ```
2. **Check API Connectivity**: Verify if the target cluster is reachable and check for API permission issues.
3. **Terminate Locked Syncs**: If a previous sync hung, terminate the sync operation using the CLI:
   ```bash
   argocd app terminate-op web-app-prod
   ```
4. **Force Sync**: Manually click sync with `--force` flags enabled if resources require manual replacement.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which command authenticates the ArgoCD CLI to the API server?
   * A) `kubectl login`
   * B) `argocd auth`
   * C) `argocd login` (Correct)
   * D) `helm login`
2. What sync feature deletes resources in the cluster if they are removed from Git?
   * A) Auto-Sync
   * B) Prune (Correct)
   * C) Self-Heal
   * D) Rollback
3. What is the default polling interval for ArgoCD to check Git for updates?
   * A) 30 seconds
   * B) 3 minutes (Correct)
   * C) 10 minutes
   * D) 1 hour
4. Which sync feature automatically reverts manual changes made directly in the cluster?
   * A) Auto-Sync
   * B) Prune
   * C) Self-Heal (Correct)
   * D) Eviction
5. What design pattern manages multiple ArgoCD applications from a single parent application?
   * A) Master-Slave
   * B) App-of-Apps (Correct)
   * C) Multi-Tenant
   * D) Sidecar
6. Which tool encrypts secrets locally using public keys before committing them to Git?
   * A) Sealed Secrets (Correct)
   * B) HashiCorp Vault
   * C) AWS KMS
   * D) Ansible Vault
7. What annotation orders the creation sequence of resources in ArgoCD?
   * A) `sync-order`
   * B) `sync-wave` (Correct)
   * C) `sync-hook`
   * D) `sync-priority`
8. In what namespace does ArgoCD typically run by default?
   * A) kube-system
   * B) default
   * C) argocd (Correct)
   * D) monitoring
9. Which component in ArgoCD compiles manifests and processes templates?
   * A) argocd-server
   * B) argocd-repo-server (Correct)
   * C) argocd-application-controller
   * D) argocd-redis
10. What command terminates a stuck sync operation from the CLI?
    * A) `argocd app stop`
    * B) `argocd app terminate-op` (Correct)
    * C) `argocd app cancel`
    * D) `argocd app force-sync`

### B. 10 Theory Questions
1. Describe the difference between push-based and pull-based CI/CD pipelines.
2. Explain the role of the argocd-application-controller.
3. What is configuration drift and how does GitOps prevent it?
4. How do Sync Waves control resource dependencies during deployment?
5. Explain the App-of-Apps design pattern.
6. How does ArgoCD integrate with Helm repositories?
7. What is a Git Webhook and how does it optimize ArgoCD sync times?
8. Describe how Sealed Secrets secures credentials committed to Git.
9. Explain what the `argocd app diff` command does.
10. What are Sync Hooks and when are they used?

### C. 10 Practical Terminal Tasks
1. Create the `argocd` namespace in a cluster.
2. Apply the default ArgoCD installation manifests stack.
3. Decrypt the initial admin password secret.
4. Log in to the ArgoCD Server using the CLI.
5. Create an ArgoCD application named `guestbook` mapping to a public Git repo.
6. Verify application sync status from the CLI.
7. Trigger a manual sync on a registered application.
8. Enable automated sync, pruning, and self-healing.
9. Terminate a stuck sync operation.
10. Delete an ArgoCD application using CLI commands.

### D. 5 Scenario Questions
1. **Scenario**: An engineer manually scales a Deployment to 5 replicas in the cluster, but the Git repo has replicas set to 2. With self-healing enabled, what does ArgoCD do?
2. **Scenario**: You want to deploy database migrations before the application pods start. How do you configure this sequence?
3. **Scenario**: You manage a Kubernetes cluster and want to prevent ArgoCD from deploying resources outside a specific target namespace. How do you configure this restriction?
4. **Scenario**: A developer wants to deploy a test branch `feature-abc` instead of `main` to a staging namespace. What parameter do you modify in the Application spec?
5. **Scenario**: The ArgoCD UI shows your application status as `OutOfSync`, pointing to an unknown ConfigMap field. How do you check the exact diff using the CLI?
