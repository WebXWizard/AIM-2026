# Module 8: Kubernetes - 01: K8s Architecture

This module covers Kubernetes cluster orchestration, control plane coordination, worker node processes, and internal component communications.

---

## STEP 1: THEORY

### 1. What is Kubernetes?
Kubernetes (often abbreviated as **K8s** because there are 8 letters between 'K' and 's') is an open-source container orchestration engine designed to automate containerized application deployment, scaling, management, and health checks.

### 2. Why Was It Created?
Google was running billions of containers weekly using its internal container scheduler (Borg). When Docker popularized containers, developers quickly realized managing hundreds of container IPs, volumes, scaling demands, and network linkages manually was impossible. Google open-sourced Kubernetes in 2014 to serve as the industry standard scheduler.

### 3. What Problem Does It Solve?
If a container hosting your application crashes at 3 AM, Kubernetes detects the failure and starts a new one automatically (Self-healing). If traffic increases, K8s spins up more copies of your application (Horizontal scaling). It handles internal DNS, load balancing, and rolling zero-downtime updates out of the box.

### 4. Real-World Example
Zomato or Uber runs hundreds of microservices. Instead of manually restarting failed containers or resizing VMs, their operations teams deploy application specs to a Kubernetes cluster, allowing the cluster to coordinate memory and traffic.

### 5. Interview Explanation
> *"Kubernetes is a declarative container orchestrator divided into Control Plane components and Worker Node agents. The Control Plane acts as the brain, scheduling workloads and storing state. The Worker Nodes act as the muscle, running Kubelet daemons that receive instructions to spawn and monitor containers inside Pods."*

---

## STEP 2: ARCHITECTURE

Here is the internal architecture of a Kubernetes Cluster showing the Control Plane coordinating with Worker Nodes:

```text
  +-----------------------------------------------------------------------+
  |                             CONTROL PLANE                             |
  |                                                                       |
  |      +------------------+                    +-------------------+    |
  |      |   Kube-Scheduler | <────────────────> |  Kube-Controller  |    |
  |      |  * Decides node  |                    |      Manager      |    |
  |      +--------┬---------+                    +---------┬---------+    |
  |               │                                        │              |
  |               ▼                                        ▼              |
  |      +───────────────────────────────────────────────────────────+    |
  |      |                   Kube-APIServer (Gateway)                |    |
  |      +──────────────────────────────┬────────────────────────────+    |
  |                                     │                                 |
  |                                     ▼                                 |
  |                              +-------------+                          |
  |                              |    etcd     |                          |
  |                              |  * Database |                          |
  |                              +-------------+                          |
  +-------------------------------------┬---------------------------------+
                                        │
                         ┌──────────────┴──────────────┐
                         ▼ (Control Channel)           ▼ (Control Channel)
  +-------------------------------------+ +-------------------------------------+
  |             WORKER NODE 1           | |             WORKER NODE 2           |
  |                                     | |                                     |
  |  +-------------------------------+  | |  +-------------------------------+  |
  |  |            Kubelet            |  | |  |            Kubelet            |  |
  |  |  * Coordinates container state|  | |  |  * Coordinates container state|  |
  |  +-------------------------------+  | |  +-------------------------------+  |
  |  |          Kube-Proxy           |  | |  |          Kube-Proxy           |  |
  |  |  * Routes internal IP traffic |  | |  |  * Routes internal IP traffic |  |
  |  +-------------------------------+  | |  +-------------------------------+  |
  |  | Container Runtime (CRI)       |  | |  | Container Runtime (CRI)       |  |
  |  |  * Runs Pods (runc/containerd)|  | |  |  * Runs Pods (runc/containerd)|  |
  |  +-------------------------------+  | |  +-------------------------------+  |
  +-------------------------------------+ +-------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Setup Minikube & Inspect Cluster State

To simulate a Kubernetes cluster locally on your development machine, we use **Minikube** (creates a single-node VM/Container cluster).

#### Initialize Minikube:
```bash
minikube start --driver=docker
```
* **minikube**: Kubernetes local playground tool.
* **start**: Boots up the virtual cluster nodes.
* **--driver=docker**: Run Kubernetes nodes inside a local Docker container helper.

#### Verify cluster state:
```bash
kubectl cluster-info
kubectl get nodes
```
* **kubectl**: The Kubernetes CLI command executor.
* **cluster-info**: View master control plane network IP addresses.
* **get nodes**: List status and version details of all joined cluster hosts.
* *Expected Output*: Prints node details like `minikube   Ready   control-plane,master   v1.28.3`.

#### Run a test pod:
```bash
kubectl run test-pod --image=nginx:alpine
kubectl get pods
```
* **run**: Create and launch a single Pod.
* **test-pod**: Name of the pod.
* **--image**: Container image.
* **get pods**: List status of running pods.
* *Expected Output*: Shows `test-pod   1/1   Running`.

---

## STEP 4: DEEP DIVE

### 1. Control Plane Components
- **APIServer**: The gateway of the cluster. Every command (from kubectl, nodes, or pipelines) must go through the APIServer. It validates and saves configuration data to `etcd`.
- **etcd**: A distributed, consistent key-value store database that holds the complete status of the cluster. If `etcd` is deleted, your cluster state is destroyed.
- **Kube-Scheduler**: Watches for newly created Pods that have no assigned node. It evaluates resource availability and assigns the Pod to a matching Worker Node.
- **Controller Manager**: Background loops regulating cluster states (Node Controller, Job Controller, Endpoint Controller). It compares the actual state to the desired state.

### 2. Worker Node Components
- **Kubelet**: An agent that runs on every node in the cluster. It watches for pod specifications sent by the APIServer and instructs the Container Runtime to download and execute the container images.
- **Kube-Proxy**: Runs on every node, maintaining network rules on host interfaces to route traffic to pods.

---

## STEP 5: TROUBLESHOOTING

### 1. kubectl Connection Refused
- **Error**: `The connection to the server localhost:8080 was refused - did you specify the right host or port?`
- **Cause**: `kubectl` is looking for a local port config because the cluster credentials and kubeconfig file are missing or the API server is stopped.
- **Fix**: Verify minikube is active: `minikube status`. Export/save credentials configuration: `mkdir -p ~/.kube && cp /etc/kubernetes/admin.conf ~/.kube/config`.

### 2. APIServer Unreachable (etcd disk full)
- **Error**: API requests return `500 Internal Server Error` or time out.
- **Cause**: The `etcd` database storage has exceeded its quota limits (typically 2GB), forcing it into a read-only lock state.
- **Fix**: Compact and defragment `etcd` memory tables using `etcdctl defrag` tool settings, or allocate a larger storage volume.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is a Pod in Kubernetes?
  - **A**: A Pod is the smallest deployable unit in Kubernetes, representing a wrapper containing one or more tightly coupled containers sharing network and storage.
- **Q**: What database stores all cluster configuration states?
  - **A**: `etcd`.

### 2. Intermediate Questions
- **Q**: Explain the role of the Kubelet.
  - **A**: The Kubelet is the node agent that communicates with the APIServer. It receives Pod specs and ensures the containers declared in those specs are running and healthy on the host node.
- **Q**: How does Kube-Proxy handle traffic distribution?
  - **A**: It maintains network rules (using IPVS or iptables) on worker nodes, allowing connections to abstract Service IPs to load balance to individual pod IPs.

### 3. Advanced Questions
- **Q**: Describe the consensus algorithm used by the `etcd` database.
  - **A**: `etcd` uses the **Raft consensus algorithm**. It ensures consistency across a cluster of database instances by electing a single leader, writing transaction logs to a quorum (majority) of nodes before committing.
- **Q**: What happens when a Worker Node loses contact with the Control Plane?
  - **A**: The Controller Manager detects the node has missed its heartbeat threshold (typically 40 seconds). If it remains unreachable for 5 minutes, K8s marks it as offline and schedules all pods that were running on it to other healthy nodes in the cluster.

### 4. Scenario-Based Questions
- **Q**: *"We ran a deployment, but all new pods are stuck in Pending. How do you troubleshoot this?"*
  - **A**: Run `kubectl describe pod <pod_name>` and inspect the "Events" section at the bottom. Typical reasons are: Kube-scheduler cannot find nodes with sufficient CPU/Memory resources, or no nodes match the declared taints/tolerations or node affinity rules.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Airbnb (Automated Infrastructure Operations)
Airbnb transitioned thousands of virtual servers to Kubernetes. By defining application workloads as declarative K8s manifests, they consolidate resources on EC2 hosts and automate scaling, reducing server costs by over 40%.

---

## STEP 8: PROJECT

Let's write a shell script to verify the health of all Control Plane components in a cluster:

```bash
#!/bin/bash
# check_k8s_health.sh - Diagnose cluster state

echo "=== KUBERNETES MASTER HEALTH CHECK ==="
kubectl get --raw='/readyz?verbose'
echo "=== ACTIVE NODE STATUS ==="
kubectl get nodes -o wide
echo "=== FAILING PODS IN ALL NAMESPACES ==="
kubectl get pods -A --field-selector status.phase!=Running
echo "======================================"
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Initialize a Minikube cluster and check the active Kubernetes API version.
2. View the system namespaces configured in the cluster.
3. List the containers running inside the control plane using `docker ps` on the minikube host.
4. Retrieve the logs of the `kube-scheduler` pod.
5. Create a pod using a YAML manifest structure.

### Debugging Tasks (5)
1. **Scenario**: Running a kubectl command gives `kubectl: command not found`. *Fix*: Download the `kubectl` binary, place it in `/usr/local/bin/`, and grant executable permissions.
2. **Scenario**: Pod is stuck in `ImagePullBackOff`. *Fix*: The image name or tag is misspelled, or it is located in a private registry and registry secrets are missing.
3. **Scenario**: A node state shows `NotReady`. *Fix*: Log in to the node and restart the `kubelet` service: `sudo systemctl restart kubelet`.
4. **Scenario**: `kubectl get nodes` returns empty. *Fix*: Ensure the cluster has finished bootstrapping or check virtual machine gateway routes.
5. **Scenario**: A pod crashes immediately with `CrashLoopBackOff`. *Fix*: Run `kubectl logs <pod_name>` to inspect application logs and fix runtime syntax or config issues.

---

## STEP 10: REVISION NOTES

### Core Kubectl Commands
- `kubectl cluster-info`: View cluster network routes.
- `kubectl get nodes`: List host states.
- `kubectl get pods`: List pod states.
- `kubectl describe <resource> <name>`: Show resource metadata details.
- `kubectl logs <pod_name>`: Print container output stdout.
- `kubectl delete pod <name>`: Delete a pod.
- `kubectl exec -it <pod_name> -- sh`: Open shell terminal inside pod.
