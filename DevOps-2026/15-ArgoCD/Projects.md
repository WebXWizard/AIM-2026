# 💻 Chapter 15 Projects: App-of-Apps & Sync Wave Ordering

This document details a mini project (Implementing the App-of-Apps Bootstrap Pattern) and an assignment (Ordering Deployments using Sync Waves).

---

## 🚀 Mini Project: App-of-Apps Bootstrap Pattern

### Objective
Configure a master "bootstrap" ArgoCD Application that deploys multiple sub-applications (a database application and a frontend application) from a single Git directory mapping.

### Project Manifests

#### 1. Setup local project workspace
```bash
mkdir -p /tmp/app-of-apps/templates
cd /tmp/app-of-apps
```

#### 2. Create the Database Sub-Application Manifest
Create `/tmp/app-of-apps/templates/db-app.yaml`:
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: database-stack
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: 'https://github.com/argoproj/argocd-example-apps.git'
    targetRevision: HEAD
    path: guestbook
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: database
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

#### 3. Create the Web Sub-Application Manifest
Create `/tmp/app-of-apps/templates/web-app.yaml`:
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: frontend-stack
  namespace: argocd
spec:
  project: default
  source:
    repoURL: 'https://github.com/argoproj/argocd-example-apps.git'
    targetRevision: HEAD
    path: guestbook
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: default
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

#### 4. Create the Master Bootstrap Application Manifest
Create the master controller manifest `/tmp/app-of-apps/root-bootstrap.yaml`:
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root-bootstrap
  namespace: argocd
spec:
  project: default
  source:
    repoURL: 'https://github.com/my-org/my-app-of-apps-repo.git' # In production, points to your git repo
    targetRevision: HEAD
    path: argocd-apps
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: argocd
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

### Execution steps
1. Committing `db-app.yaml` and `web-app.yaml` to the `argocd-apps` folder inside your GitOps repository.
2. Applying the master `root-bootstrap.yaml` manifest:
   ```bash
   kubectl apply -f root-bootstrap.yaml
   ```
3. ArgoCD Server will read the root bootstrap application, parse the templates directory, and automatically instantiate both sub-applications (`database-stack` and `frontend-stack`) in the cluster.

---

## 📝 Assignment: Ordering Deployments using Sync Waves

### Task Description
Configure a deployment sequence where a MongoDB database service must be initialized and fully running before an application web container is provisioned:

1.  Write a database Deployment manifest containing the Sync Wave annotation set to `1`:
    ```yaml
    metadata:
      annotations:
        argocd.argoproj.io/sync-wave: "1"
    ```
2.  Write a frontend API Server Deployment manifest containing the Sync Wave annotation set to `5`:
    ```yaml
    metadata:
      annotations:
        argocd.argoproj.io/sync-wave: "5"
    ```
3.  Deploy the applications via ArgoCD and verify in the Sync dashboard that the database resources are fully completed and validated before the frontend pods transition to creation status.

### Submission Guidelines
Submit your two Deployment YAML annotation blocks, and paste a screenshot or text description showing the sync wave progress.
```
