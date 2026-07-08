# 💻 ArgoCD Commands & Manifest Configurations

This document details ArgoCD Application Custom Resource Definition (CRD) specifications, explains configurations line-by-line, and covers cluster management using the `argocd` CLI.

---

## 1. Directory Structure: GitOps Configuration Repository Layout

In GitOps workflows, application configurations reside in a version-controlled repository structured as follows:

```text
my-gitops-repo/
├── argocd-apps/
│   └── guestbook-app.yaml  -> ArgoCD Application resource defining source-destination maps
├── environments/
│   ├── dev/
│   │   ├── deployment.yaml -> Dev environment manifests
│   │   └── service.yaml
│   └── prod/
│       ├── deployment.yaml -> Production overrides environment manifests
│       └── service.yaml
```

---

## 2. Configuration Files Explained: ArgoCD Application Manifest (`application.yaml`)

This YAML configuration defines an ArgoCD Application resource that binds a Git repository directory to a target cluster namespace.

```yaml
apiVersion: argoproj.io/v1alpha1
# Line Explanation: Specifies the API group version for ArgoCD Custom Resource Definitions.

kind: Application
# Line Explanation: Declares that the resource type is an Application, which manages Git-to-cluster synchronization.

metadata:
  name: web-app-prod
  namespace: argocd
# Line Explanation: Sets the application name and places it in the namespace where the ArgoCD controller runs.

spec:
  project: default
  # Line Explanation: Assigns the application to an ArgoCD Project (used for access control and resource restrictions).

  source:
    repoURL: 'https://github.com/my-org/my-gitops-repo.git'
    targetRevision: HEAD
    path: environments/prod
  # Line Explanation: Defines the source code repository, branch (HEAD/main), and path holding the target manifests.

  destination:
    server: 'https://kubernetes.default.svc'
    namespace: production
  # Line Explanation: Defines the destination Kubernetes cluster API endpoint and target namespace to deploy to.

  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
  # Line Explanation: Configures automated syncing. "prune" deletes resources removed from Git; "selfHeal" reverts manual cluster edits.
```

---

## 3. Command Reference Guide: ArgoCD CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Authentication & Cluster Settings

#### 1. `argocd login` (Authenticate CLI)
* **Syntax**: `argocd login <server_ip_or_domain> [options]`
* **Common Options**:
  * `--username`: Admin login username.
  * `--password`: Decrypted login password.
  * `--insecure`: Skip SSL certificate verification checks (useful for self-signed setups).
* **Command Example**:
  ```bash
  argocd login localhost:30080 --username admin --password initial_password --insecure
  ```
* **Production Use Case**: Initializing administrator CLI access to run sync commands.

---

### B. Application Management

#### 2. `argocd app create` (Register GitOps Application)
* **Syntax**: `argocd app create <app_name> [options]`
* **Common Options**:
  * `--repo`: Git repository URL.
  * `--path`: Folder path containing manifests.
  * `--dest-server`: Target Kubernetes API server URL.
  * `--dest-namespace`: Target namespace in the cluster.
  * `--sync-policy`: Sync policies (e.g. `none`, `automated`).
* **Command Example**:
  ```bash
  argocd app create guestbook \
    --repo https://github.com/argoproj/argocd-example-apps.git \
    --path guestbook \
    --dest-server https://kubernetes.default.svc \
    --dest-namespace default \
    --sync-policy automated
  ```
* **Production Use Case**: Registering a new application for GitOps reconciliation from the CLI.

#### 3. `argocd app sync` (Manual State Synchronization)
* **Syntax**: `argocd app sync <app_name>`
* **Command Example**:
  ```bash
  argocd app sync guestbook
  ```
* **Production Use Case**: Forcing an immediate pull reconciliation when automated sync is disabled, useful for verified staging runs.

#### 4. `argocd app get` (View Status and Drift details)
* **Syntax**: `argocd app get <app_name>`
* **Command Example**:
  ```bash
  argocd app get guestbook
  ```
* **Output**:
  ```text
  Name:               argocd/guestbook
  Project:            default
  Server:             https://kubernetes.default.svc
  Namespace:          default
  URL:                https://localhost:30080/applications/guestbook
  Repo:               https://github.com/argoproj/argocd-example-apps.git
  Target:             HEAD
  Path:               guestbook
  Sync Window:        Sync Allowed
  Sync Policy:        Automated
  Sync Status:        Synced to HEAD (c1b2c3d)
  Health Status:      Healthy
  ```
* **Production Use Case**: Verifying deployment health and auditing synchronization drift logs.
```
