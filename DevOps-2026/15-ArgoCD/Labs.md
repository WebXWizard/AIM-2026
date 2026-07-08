# 🧪 Chapter 15 Labs: GitOps Deployments & Self-Healing

Hands-on exercises to deploy GitOps applications, configure automated synchronization, simulate configuration drift, and verify auto-healing.

---

## 🛠️ Lab 1: Deploying a GitOps Application in ArgoCD

### Goal
Log in to the ArgoCD dashboard, register a Git repository containing an application blueprint, configure synchronization, and verify deployment health.

---

### Step-by-Step Instructions

#### Step 1: Initialize your cluster and start ArgoCD
Verify that ArgoCD is running inside your namespace:
```bash
kubectl get pods -n argocd
```

#### Step 2: Retrieve admin password and log in
1. Get the admin password:
   ```bash
   kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
   ```
2. Log in using the CLI:
   ```bash
   argocd login localhost:30080 --username admin --password <PASSWORD> --insecure
   ```

#### Step 3: Create the Application manifest
Create a file named `app-manifest.yaml`:
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: lab-guestbook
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

#### Step 4: Apply the Application manifest
```bash
kubectl apply -f app-manifest.yaml
```

#### Step 5: Verify synchronization status in the dashboard
1. Access the Web Console UI at `http://<MINIKUBE_IP>:<NODE_PORT>`.
2. Locate the `lab-guestbook` application card.
3. Verify the status updates to **Synced** and the health status displays **Healthy**.
4. Check running pods in your default namespace:
   ```bash
   kubectl get pods
   # Confirm guestbook-ui pods are active
   ```

---

## 🛠️ Lab 2: Simulating Drift and Verifying Auto-Heal

### Goal
Demonstrate how ArgoCD automatically detects manual changes in the cluster and reconciles the state back to the Git configuration.

---

### Step-by-Step Instructions

#### Step 1: Identify the Deployment managed by ArgoCD
```bash
kubectl get deployment
# Output shows: guestbook-ui (managed by ArgoCD, defaults to 1 replica)
```

#### Step 2: Simulate Drift (manually scale the deployment)
Scale the deployment to 3 replicas manually via kubectl:
```bash
kubectl scale deployment/guestbook-ui --replicas=3
```

#### Step 3: Check active pod counts immediately
```bash
kubectl get pods -w
```
*Observe that although K8s initializes the new pods, the ArgoCD controller immediately detects the mismatch (Git specifies 1 replica, cluster has 3).*
*Since `selfHeal: true` is enabled, ArgoCD calls the API server and scales the deployment back down to 1 replica.*
*The extra pods are terminated automatically within seconds.*

#### Step 4: Verify status in the dashboard
Open the application console in the Web UI. Check the **Sync History** logs to verify that a self-heal operation was triggered automatically to remediate the drift.
```
