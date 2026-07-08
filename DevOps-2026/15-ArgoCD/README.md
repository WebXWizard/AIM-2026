# 🐙 Chapter 15: ArgoCD & GitOps Continuous Delivery

Welcome to Chapter 15 of the **DevOps Master Handbook**. This chapter introduces ArgoCD, detailing GitOps principles, declarative application deployment workflows, pull-based reconciliation controllers, and synchronization state management.

---

## 1. Introduction

**ArgoCD** is a declarative, GitOps continuous delivery tool for Kubernetes. It monitors a target Git repository containing Kubernetes manifests (or Helm charts) and automatically synchronizes those configurations with active resources in Kubernetes clusters.

---

## 2. Why do we need this?

In modern cloud-native deployment pipelines:
1. **Single Source of Truth**: Git is the single source of truth for the entire cluster state. Infrastructure changes are applied via Git pull requests, never manual CLI hacks.
2. **Pull-Based Reconciliation**: Unlike push-based CI tools (like Jenkins or GitHub Actions) which require cluster admin keys, ArgoCD runs *inside* the cluster and pulls changes, enhancing security.
3. **Drift Detection & Auto-Heal**: Automatically detects configuration changes made manually in the cluster and reverts (heals) them back to the state declared in Git.
4. **Multi-Cluster Orchestration**: Deploy and manage applications consistently across multiple separate staging and production clusters from a single control panel.

---

## 3. Problem it solves

Before GitOps and ArgoCD:
* **Security Risks in CI/CD**: CI runners (like Jenkins or GitLab) required admin access keys (`kubeconfig`) to target clusters. If the CI runner was compromised, attackers gained control of the cluster.
* **Configuration Drift**: Engineers manually edited active cluster resources (e.g. changing replicas or updating environment variables) without updating code repos, leaving the environment impossible to replicate.
* **No Deployment Audits**: It was difficult to audit who deployed what or when a configuration changed without manually digging through API logs.

ArgoCD solved this by introducing **Pull-Based GitOps CD** and continuous **reconciliation loops**, ensuring the cluster always matches the declared Git configuration.

---

## 4. Real-World Analogy

Think of ArgoCD as a **High-Security Building Thermostat**:
* **The Git Repository** is the **Thermostat Setting** (e.g., set temperature to 21°C). This is the desired state.
* **The Kubernetes Cluster** is the **Room Temperature**: This is the actual state.
* **ArgoCD** is the **Thermostat Controller**:
  * It continuously reads the setting in Git (**Desired State**).
  * It checks the active temperature of the room (**Actual State**).
  * If the room cools down to 18°C (drift), the thermostat automatically turns on the heater (**Sync / Reconciliation**).
  * If a guest manually opens a window (manual hotfix), the thermostat detects the change and corrects the temperature back to 21°C (**Auto-Heal**).

---

## 5. ArgoCD Architecture & Flow Diagrams

### GitOps Pull-Based Reconciliation Topology
ArgoCD runs inside Kubernetes, polling the Git repo and applying manifests directly to the cluster API using local service account tokens.

```text
 +---------------------+                  +--------------------------------+
 |   Git Repository    |                  |       Kubernetes Cluster       |
 |                     |                  |                                |
 |  Holds manifests:   |                  |  +--------------------------+  |
 |  - deployment.yaml  |                  |  |    ArgoCD Controller     |  |
 |  - service.yaml     |                  |  |  - Polls Git (Every 3m)  |  |
 +----------+----------+                  |  |  - Evaluates Drift       |  |
            ^                             |  +------------+-------------+  |
            │ Read Manifests              |               │                |
            └─────────────────────────────┼───────────────┼ Apply Sync     |
                                          |               v                |
                                          |  +------------+-------------+  |
                                          |  |      kube-apiserver      |  |
                                          |  +------------+-------------+  |
                                          |               │ Deploy         |
                                          |               v                |
                                          |  +------------+-------------+  |
                                          |  |   Workload Application   |  |
                                          |  +--------------------------+  |
 +----------------------------------------+--------------------------------+
```

### Flow Diagram: Auto-Sync and Auto-Heal Reconciliation Lifecycle
```mermaid
sequenceDiagram
    autonumber
    Developer->>Git Repository: Push code change (git push)
    ArgoCD Controller->>Git Repository: Poll Git repo (Detect new commit Hash)
    ArgoCD Controller->>kube-apiserver: Fetch active resource state in cluster
    ArgoCD Controller->>ArgoCD Controller: Compare Git state vs Cluster state
    Note over ArgoCD Controller: Status: OutOfSync
    alt Auto-Sync Enabled
        ArgoCD Controller->>kube-apiserver: Apply YAML manifest diffs
        kube-apiserver->>kube-apiserver: Update running Pods and Services
        Note over ArgoCD Controller: Status: Synced
    else Manual Sync Only
        Note over ArgoCD Controller: Wait for developer to click 'Sync' in UI
    end
```

---

## 6. Internal Working

1. **Continuous Reconciliation Loop**: The ArgoCD application controller polls the target Git repository every 3 minutes (or instantly via Git Webhooks). It compares the manifests in Git with the active live state in the cluster.
2. **State Classification**:
   * **Synced**: The cluster state matches the Git repository.
   * **OutOfSync**: The configurations differ (e.g. a change was pushed to Git or applied manually in the cluster).
3. **Sync Action**: When syncing (manual or automatic), ArgoCD computes the configuration diff and applies the changes using the Kubernetes API Server.

---

## 7. Core Components & Subsystems

1. **argocd-server**: The API server exposing the Web UI, CLI, and gRPC endpoints.
2. **argocd-repo-server**: Internal service that clones Git repositories and compiles manifests (rendering Helm or Kustomize templates).
3. **argocd-application-controller**: The core worker daemon that runs the reconciliation loop, evaluates state, and triggers updates.
4. **Application CRD (Custom Resource Definition)**: The Kubernetes resource used to declare Git-to-Cluster mappings.

---

## 8. Installation & Setup: ArgoCD Controller Bootstrap

Bootstrap ArgoCD inside your Kubernetes cluster:

1. **Create the Namespace**:
   ```bash
   kubectl create namespace argocd
   ```
2. **Apply the official manifest stack**:
   Install all controller components, services, and CRDs:
   ```bash
   kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
   ```
3. **Verify running pods**:
   ```bash
   kubectl get pods -n argocd
   # Confirm api server, repo server, and controller pods are Running
   ```
4. **Expose the Web Console service**:
   Change the service type to NodePort (or use Port-Forwarding):
   ```bash
   kubectl patch svc argocd-server -n argocd -p '{"spec": {"type": "NodePort"}}'
   ```
5. **Retrieve the Administrator Password**:
   ArgoCD generates a default admin password stored in a Kubernetes secret:
   ```bash
   kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
   # Returns decrypted password string (e.g. xYzaB123)
   ```
   *Open `http://<MINIKUBE_IP>:<NODE_PORT>` to access the ArgoCD Web UI (Login: admin / <retrieved_password>).*
