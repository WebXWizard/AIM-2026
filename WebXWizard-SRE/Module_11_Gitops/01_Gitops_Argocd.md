# Module 11: GitOps - 01: ArgoCD & GitOps Workflows

This module covers GitOps principles, declarative continuous deployment, ArgoCD synchronization loop mechanics, application state management, and cluster auto-healing.

---

## STEP 1: THEORY

### 1. What is GitOps & ArgoCD?
- **GitOps**: An operational framework that takes DevOps best practices (version control, collaboration, compliance, CI/CD) and applies them to infrastructure automation and Kubernetes application deployment. The core rule is: **Git is the single source of truth for your desired system state.**
- **ArgoCD**: A declarative, GitOps continuous delivery tool built specifically for Kubernetes. It runs inside the cluster and monitors a Git repository for manifest changes, syncing them automatically to the cluster.

### 2. Why Was It Created?
Before GitOps, CD pipelines pushed changes to Kubernetes using commands like `kubectl apply` triggered inside Jenkins or GitHub Actions. This was a **push model**. If a developer manually modified a cluster resource using the CLI, the cluster drifted from the repository state. The push pipeline had no way of knowing this manual modification occurred, creating security and drift risks.

### 3. What Problem Does It Solve?
GitOps uses a **pull model**. ArgoCD continuously runs a synchronization loop comparing the Git desired state to the cluster's actual running state. If they differ, ArgoCD:
1. Alerts engineers of "OutOfSync" state.
2. Automatically overwrites manual cluster overrides (Auto-Heal) to restore the state declared in Git.

### 4. Real-World Example
An engineer accidentally deletes a critical Kubernetes Service manifest via CLI. Within 5 seconds, ArgoCD detects that the cluster state has deviated from Git, automatically redeploys the Service manifest from the repository, and restores traffic flow with no manual intervention.

### 5. Interview Explanation
> *"GitOps establishes Git as the single source of truth for infrastructure and application declarations. We use ArgoCD as a pull-based controller running inside Kubernetes. It continuously reconciles the running cluster state against our Git repository manifests. If it detects drift or manual edits, it automatically triggers a sync to align the cluster back to the version declared in Git."*

---

## STEP 2: ARCHITECTURE

Here is the GitOps Pull-Based Reconciliation Loop managed by ArgoCD:

```text
  [ Developer Push ]
         │
         ▼
  [ Git Repository (GitHub) ] <──────────────────────────────────────┐
                                                                      │
                                                                      │ (1. Monitors Git)
  [ Kubernetes Cluster ]                                               │
  +----------------------------------------------------------------+  │
  |                                                                |  │
  |  +----------------------------------------------------------+  |  │
  |  |                    ArgoCD Controller                     | ──┘
  |  |                                                          |  
  |  |  * Compares Git Desired State to Cluster Running State   |  
  |  |  * Reconciles configuration drift dynamically            |  
  |  +---------------------------┬------------------------------+  
  |                              │                                 
  |                              │ (2. Syncs/Deploys state)        
  |                              ▼                                 
  |  +----------------------------------------------------------+  
  |  |              Deployed Kubernetes Resources               |  
  |  |        (Pods, Services, ConfigMaps, Ingress)             |  
  |  +----------------------------------------------------------+  
  +----------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Install ArgoCD and Deploy a Git-Tracked App

Assuming Minikube is running:

#### 1. Create ArgoCD Namespace:
```bash
kubectl create namespace argocd
```

#### 2. Install ArgoCD Manifests:
```bash
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```
* **apply -n argocd**: Downloads and installs all core ArgoCD controllers, CRDs (Custom Resource Definitions), and service endpoints into the `argocd` namespace.

#### 3. Verify ArgoCD Pods are Running:
```bash
kubectl get pods -n argocd
```
* *Expected Output*: Displays list showing `argocd-server`, `argocd-repo-server`, and controllers in `Running` state.

#### 4. Define an ArgoCD Application:
Create a file named `argo-app.yaml` declaring your target app deployment path:
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: my-gitops-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: 'https://github.com/WebXWizard/AIM-2026.git' # Your learning repo
    targetRevision: HEAD
    path: automated-mern-build-workflow/k8s # Path to manifests in repo
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: default
  syncPolicy:
    automated:
      prune: true # Delete resource in cluster if deleted in Git
      selfHeal: true # Overwrite manual changes in cluster
```

#### 5. Apply the ArgoCD App:
```bash
kubectl apply -f argo-app.yaml
```
* *Verification*: Run `kubectl get applications -n argocd`. ArgoCD pulls your repository, compares configurations, and deploys all application manifests inside the `automated-mern-build-workflow/k8s` folder.

---

## STEP 4: DEEP DIVE

### 1. Auto-Pruning and Self-Healing
- **Auto-Pruning (`prune: true`)**: If you delete a manifest file (like `service.yaml`) from your Git repository, ArgoCD automatically identifies that the resource is no longer declared in the source of truth and deletes it from the cluster.
- **Self-Healing (`selfHeal: true`)**: If an administrator edits a replica count manually in the cluster via `kubectl scale`, the ArgoCD reconciliation loop detects the drift, marks it as `OutOfSync`, and overrides the scale back to the value declared in the Git commit history.

---

## STEP 5: TROUBLESHOOTING

### 1. Application Stuck in OutOfSync Loop
- **Problem**: ArgoCD keeps trying to sync the application but always returns `OutOfSync`.
- **Cause**: A resource property is being dynamically modified by the Kubernetes cluster control plane (like a service controller assigning a nodePort or an external load balancer IP), creating a mismatch with your static Git declaration.
- **Fix**: Configure `ignoreDifferences` in your ArgoCD Application spec to instruct the sync controller to ignore dynamic parameters (like status fields or webhooks).

### 2. Repo Connection Timeout
- **Error**: `repository not found` or connection times out.
- **Cause**: Private Git repository access tokens are missing or expired.
- **Fix**: Configure Git Credentials inside ArgoCD settings using SSH private keys or HTTPS Personal Access Tokens (PAT).

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the single source of truth in GitOps?
  - **A**: The **Git Repository** containing declarative configurations.
- **Q**: What namespace does ArgoCD run in by default?
  - **A**: The `argocd` namespace.

### 2. Intermediate Questions
- **Q**: What is the difference between a Push and a Pull CD model?
  - **A**: In the push model, external tools (like Jenkins) log in to the cluster and push changes via CLI. In the pull model, an internal agent (like ArgoCD) continuously monitors the Git repository and pulls configurations, enhancing security by keeping cluster access credentials internal.

### 3. Advanced Questions
- **Q**: Explain the synchronization hook phases in ArgoCD.
  - **A**: PreSync, Sync, and PostSync hooks allow you to run tasks (like database migrations or notifications) before or after manifests are applied to the cluster.

### 4. Scenario-Based Questions
- **Q**: *"We enabled self-healing in ArgoCD, but a developer needs to make a temporary manual change to scale up replicas for emergency load testing. How do you handle this?"*
  - **A**: Temporarily disable Auto-Sync or Self-Healing in the ArgoCD Application UI/CLI, perform the test, and re-enable it afterward. The recommended approach is to modify the replica value directly in a Git test branch and merge it.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Swiggy & Zomato (Scale-Out GitOps Deployments)
These delivery giants manage hundreds of microservice releases daily. They use GitOps to ensure staging and production cluster configurations match exactly, utilizing automated rollouts to prevent human deployment errors.

---

## STEP 8: PROJECT

Let's write a shell script to automate application sync status checks:

```bash
#!/bin/bash
# check_gitops.sh - Check ArgoCD sync status

echo "=== ARGOCD APPLICATION STATES ==="
kubectl get applications -n argocd -o custom-columns=NAME:.metadata.name,STATUS:.status.sync.status,HEALTH:.status.health.status
echo "=================================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Install ArgoCD using kubectl.
2. Define a GitOps Application tracking a public repository.
3. Manually modify a pod label in the cluster and verify that ArgoCD detects the drift.
4. Enable `selfHeal` on your application configuration.
5. Retrieve the admin password for your ArgoCD dashboard from Kubernetes secrets.

### Debugging Tasks (5)
1. **Scenario**: ArgoCD shows `ComparisonError: connection refused`. *Fix*: Verify the ArgoCD repo-server pod is running and healthy.
2. **Scenario**: Deleting a file in Git does not remove it from the cluster. *Fix*: Ensure `prune` is set to `true` in the `syncPolicy`.
3. **Scenario**: You get `Unknown API Version` during sync. *Fix*: The target cluster Kubernetes version does not support the API group declared in your manifest. Update the manifest API version.
4. **Scenario**: Login to ArgoCD CLI fails. *Fix*: Port-forward the argocd-server service to localhost:8080 before executing login.
5. **Scenario**: A sync hook job hangs. *Fix*: Check the pod logs of the hook job; it likely lacks permissions or service connections.

---

## STEP 10: REVISION NOTES

### Core GitOps Commands
- `kubectl get apps -n argocd`: List all applications tracked by ArgoCD.
- `argocd app sync <app_name>`: Force manual synchronization.
- `argocd app get <app_name>`: Query detailed sync metadata.
