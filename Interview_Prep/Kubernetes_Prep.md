# DevOps Interview Prep: Kubernetes

This module covers Kubernetes cluster architecture (Control Plane, Nodes), workloads, scheduling logic, configurations, storage volumes, and ingress routing.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is Kubernetes (K8s), and why do we use it?
- **Answer**: Kubernetes is an open-source container orchestration platform designed to automate deploying, scaling, and managing containerized applications. We use it to coordinate container replication, handle load balancing, and recover containers automatically if nodes fail in production.

### Q2: Explain the relationship between a Pod, a ReplicaSet, and a Deployment.
- **Answer**:
  - **Pod**: The smallest deployable unit in Kubernetes, hosting one or more containers sharing storage and network.
  - **ReplicaSet**: Monitors and maintains a specified number of running Pod replicas.
  - **Deployment**: A higher-level controller that manages declarative updates to Pods and ReplicaSets, enabling rolling updates and rollbacks.

### Q3: What is the purpose of a Kubernetes Service?
- **Answer**: Since Pods are ephemeral and get new IP addresses when recreated, a Service provides a stable, permanent IP address and DNS name to route traffic to a group of dynamic Pods.

### Q4: How do you list all running pods and view logs of a specific pod?
- **Answer**:
```bash
# List all pods in the default namespace
kubectl get pods

# View logs of a specific pod
kubectl logs <pod-name>
```

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q5: Explain the components of the Kubernetes Control Plane (Master Node).
- **Answer**:
  - **kube-apiserver**: The entrypoint gateway; exposes the Kubernetes API and validates requests.
  - **etcd**: Consistent, highly available key-value store containing all cluster configuration data.
  - **kube-scheduler**: Watches for unassigned pods and schedules them on worker nodes based on resource constraints.
  - **kube-controller-manager**: Runs controllers that regulate the state of the cluster (Node controller, Job controller, Endpoint controller).

### Q6: What are the components running on a Kubernetes Worker Node?
- **Answer**:
  - **kubelet**: An agent running on each worker node ensuring that containers are running in a pod according to the PodSpec.
  - **kube-proxy**: A network proxy running on each node that maintains network rules and load balances connections to Services.
  - **Container Runtime**: Software that runs containers (e.g. containerd or CRI-O).

### Q7: Explain the difference between ConfigMaps and Secrets.
- **Answer**:
  - **ConfigMaps**: Store non-sensitive configuration values (like port numbers or environment flags) as key-value pairs.
  - **Secrets**: Store sensitive credentials (like passwords, OAuth tokens, or SSL keys) in base64-encoded strings, protected by RBAC rules.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A Pod status is stuck in `ImagePullBackOff`. How do you troubleshoot this?
- **Answer**:
  - `ImagePullBackOff` means the container runtime attempted to pull the image and failed, and is now backing off and retrying.
  - **Troubleshooting Steps**:
    1. Run `kubectl describe pod <pod-name>` to read the exact error events at the bottom.
    2. Check the image name and tag (e.g., spelling errors like `my-app:lates` instead of `latest`).
    3. Check if the image repository is private. If it is, ensure you have configured an **imagePullSecrets** block referencing the Docker registry credentials.
    4. Ensure worker nodes have network routing to download images from public registries.

### Scenario 2: You deployed an application update, and all pods are crashing immediately on boot. How do you roll back to the previous version?
- **Answer**:
  - Check the rollout history of the deployment:
    ```bash
    kubectl rollout history deployment/my-web-app
    ```
  - Rollback immediately to the last successful revision:
    ```bash
    kubectl rollout undo deployment/my-web-app
    ```
  - If you need to restore a specific historical revision (e.g. revision 3):
    ```bash
    kubectl rollout undo deployment/my-web-app --to-revision=3
    ```
