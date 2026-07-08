# ☸️ Chapter 12: Kubernetes Cluster Architecture & Orchestration

Welcome to Chapter 12 of the **DevOps Master Handbook**. This chapter introduces Kubernetes (K8s), detailing its distributed control-plane architecture, node execution components, storage volumes, container network model (CNI), and cluster administration bootstrap steps.

---

## 1. Introduction

**Kubernetes (K8s)** is an open-source container orchestration platform originally designed by Google in 2014. It automates container deployment, scaling, load balancing, health monitoring, and lifecycle management across distributed virtual machine clusters.

---

## 2. Why do we need this?

At enterprise scales, managing hundreds of raw containers manually across separate hosts is impossible. We need Kubernetes to:
1. **Automate Orchestration**: Schedule container processes automatically onto healthy cluster nodes based on resource availability.
2. **Self-Healing Capabilities**: Detect container crashes or node failures, automatically restarting containers or rescheduling them onto healthy nodes.
3. **Automate Service Discovery & Load Balancing**: Expose containers to the network using virtual DNS names, automatically load balancing traffic across container replicas.
4. **Declarative State Management**: Define the desired state of the system in YAML manifests, and let K8s continuously reconcile changes.

---

## 3. Problem it solves

Before container orchestrators like Kubernetes:
* **Manual Host Placements**: SREs had to manually choose which server to run a container on, leading to unbalanced resource utilization.
* **Severe Downtime Failures**: If a host VM crashed in the middle of the night, all containers running on it remained offline until administrators manually rescheduled them.
* **Complex Port Mappings**: Running multiple replicas of the same container on a single host required complex host port mapping scripts to prevent collisions.

Kubernetes solved this by virtualizing a fleet of separate servers into a **single, unified computing pool**, abstracting host configurations completely away from developers.

---

## 4. Real-World Analogy

Think of Kubernetes as a **Global Cruise Ship Cruise Fleet**:
* **The Control Plane (Master Node)** is the **Ship's Bridge**:
  * **API Server** is the **First Officer**: Accepts requests and directs the crew.
  * **Etcd** is the **Ship's Logbook**: Records passenger cabin allocations and cargo locations.
  * **Scheduler** is the **Cabin Booking Coordinator**: Assigns passengers to empty cabins based on key preferences.
  * **Controller Manager** is the **Safety Director**: Constantly checks if the ship matches safety requirements.
* **The Worker Nodes** are the **Passenger Decks**:
  * They house the actual passenger cabins (**Pods**).
  * **Kubelet** is the **Cabin Steward**: Ensures passengers are safe inside their cabins and reports status to the bridge.
  * **Kube-Proxy** is the **Elevator & Corridor Signage System**: Directs passengers to the correct dining halls.
* **The Pod** is a **Cabin**: It is the smallest unit. A cabin can hold a single passenger (a container) or a passenger and their luggage (a sidecar container) sharing the same space.

---

## 5. Kubernetes Architecture Diagrams

### Control Plane and Worker Nodes Topology
```text
 +-------------------------------------------------------------------------+
 |                              Control Plane                              |
 |                                                                         |
 |   +----------+     +------------------+     +-----------------------+   |
 |   |   etcd   |<--->|  kube-apiserver  |<--->| kube-controller-mgr   |   |
 |   | (State)  |     |  (Gateway API)   |     | (State Controllers)   |   |
 |   +----------+     +--------+---------+     +-----------------------+   |
 |                             ^                                           |
 |                             | Query / Deploy                            |
 |                             v                                           |
 |                    +--------+---------+                                 |
 |                    |  kube-scheduler  |                                 |
 |                    +------------------+                                 |
 +-----------------------------+-------------------------------------------+
                               │ Node Registration & Tasks
                               ▼
 +-----------------------------+-------------------------------------------+
 |                            Worker Nodes                                 |
 |                                                                         |
 |    [ Worker Node 01 ]                       [ Worker Node 02 ]          |
 |    ├── kubelet (Agent)                      ├── kubelet (Agent)         |
 |    ├── kube-proxy (Networking)              ├── kube-proxy (Networking) |
 |    └── Pods (Running Containers)            └── Pods (Running Containers) |
 +-------------------------------------------------------------------------+
```

### Flow Diagram: Continuous State Reconciliation Loop
```mermaid
graph TD
    User["Developer: kubectl apply -f deployment.yaml"] --> API["kube-apiserver"]
    API --> WriteEtcd["Write state to etcd"]
    API --> Scheduler["Scheduler: Node allocation selection"]
    Scheduler --> BindNode["Bind Pod to Node 02"]
    BindNode --> Kubelet["Node 02 Kubelet: Detect binding"]
    Kubelet --> ContainerRuntime["Docker/containerd: Create containers"]
    ContainerRuntime --> Loop["Reconciliation Loop: Controller Manager checks state"]
    Loop -->|State matches| Sleep["Sleep & wait for event"]
    Loop -->|State Drift or Crash| Repair["Controller schedules recovery"] --> API
```

---

## 6. Internal Working

1. **Declarative Reconciliation Loop**: The Control Plane runs loops that constantly compare the actual cluster state (queried from kubelets) with the desired state (stored in etcd). If a pod crashes, the Controller Manager detects the mismatch and commands the API server to spin up a replacement.
2. **Scheduling Algorithm**: When a pod is created without a designated node, the Scheduler filters nodes based on constraints (e.g. resource requests, taints, tolerations) and assigns a score to each healthy node. The pod is scheduled on the highest-scoring node.
3. **Pod Network Model (CNI)**: Every pod in Kubernetes gets its own unique IP address. Pods can communicate directly with all other pods across the cluster without needing port mappings, routed via Container Network Interface (CNI) plugins (like Calico or Flannel).

---

## 7. Core Components & Subsystems

1. **kube-apiserver**: The REST API entry point for all cluster operations.
2. **etcd**: Consistent, highly available key-value database storing all cluster state metadata.
3. **kube-scheduler**: Assigns unscheduled pods to nodes based on resource availability.
4. **kube-controller-manager**: Runs controllers that monitor node health, replication loops, and account tokens.
5. **kubelet**: Agent running on each worker node, ensuring containers inside pods are running.
6. **kube-proxy**: Manages network routing rules on worker nodes, allowing service load balancing.

---

## 8. Installation & Setup: Kubernetes CLI & Minikube Bootstrap

Bootstrap a local development cluster using **Minikube** and the Kubernetes CLI (`kubectl`):

1. **Install `kubectl`**:
   ```bash
   sudo apt-get update && sudo apt-get install -y apt-transport-https ca-certificates curl
   curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.29/deb/Release.key | \
     sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
   echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.29/deb/ /' | \
     sudo tee /etc/apt/sources.list.d/kubernetes.list
   sudo apt-get update
   sudo apt-get install -y kubectl
   ```
2. **Install Minikube**:
   Minikube runs a single-node cluster inside Docker or a VM locally:
   ```bash
   curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
   sudo install minikube-linux-amd64 /usr/local/bin/minikube
   ```
3. **Start the local Cluster**:
   ```bash
   minikube start --driver=docker
   ```
4. **Verify connection**:
   ```bash
   kubectl cluster-info
   # Confirm output displays Kubernetes master and CoreDNS endpoints
   ```
5. **Check active cluster nodes**:
   ```bash
   kubectl get nodes
   # Returns status: minikube Ready control-plane,worker
   ```
