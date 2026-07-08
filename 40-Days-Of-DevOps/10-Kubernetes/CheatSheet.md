# 📋 Kubernetes Cheat Sheet (One-Page Reference)

A collection of essential `kubectl` CLI commands for day-to-day cluster operations, debugging, and resource management.

---

## 🔍 Diagnostics & Cluster State
* **`kubectl cluster-info`** - Displays status of active Control Plane components and services.
* **`kubectl get nodes`** - Lists all worker nodes attached to the cluster.
* **`kubectl get pods -A`** - Lists all active Pods across all namespaces.
* **`kubectl get pods -o wide`** - Lists Pods with assigned IPs and hosting node details.
* **`kubectl get svc`** - Lists services configured in the active namespace.
* **`kubectl get ingress`** - Lists Ingress routing entries.

---

## 🛠️ Deploying & Modifying Resources
* **`kubectl apply -f manifest.yaml`** - Deploys or updates resources defined in a YAML file.
* **`kubectl delete -f manifest.yaml`** - Deletes resources defined in the YAML file.
* **`kubectl delete pod <pod-name>`** - Deletes a Pod (causes the deployment to recreate it).
* **`kubectl scale deployment/web-app --replicas=5`** - Scales deployment instances immediately to 5.
* **`kubectl rollout restart deployment/web-app`** - Triggers a rolling restart of all Pods under a deployment.
* **`kubectl rollout status deployment/web-app`** - Monitors the status of rolling updates.

---

## 🐞 Troubleshooting & Logs
* **`kubectl logs <pod-name>`** - Fetches output logs of a container.
* **`kubectl logs -f <pod-name> -c <container>`** - Streams logs of a specific container inside a multi-container Pod.
* **`kubectl logs <pod-name> --previous`** - Fetches logs of a crashed container's previous execution loop.
* **`kubectl describe pod <pod-name>`** - Returns low-level event logs and configurations of a Pod (critical for diagnosing creation errors).
* **`kubectl exec -it <pod-name> -- sh`** - Opens an interactive shell inside a running container.

---

## 📦 Helm CLI Operations
* **`helm search repo <keyword>`** - Searches repositories for charts.
* **`helm install <release-name> <chart-path>`** - Deploys a Helm chart.
* **`helm upgrade <release-name> <chart-path>`** - Applies updates to a deployed release.
* **`helm list`** - Lists all deployed releases in the namespace.
* **`helm uninstall <release-name>`** - Deletes a release and all its associated Kubernetes resources.
* **`helm rollback <release-name> <revision-number>`** - Reverts a release back to a specific version history.
