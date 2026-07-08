# ☸️ Phase 10: Kubernetes Orchestration (Days 35–39)

This phase covers Kubernetes cluster architecture, Control Plane vs Worker Node services, Pod lifecycle management, Services, Ingress controllers, Helm charts, and Role-Based Access Control (RBAC).

---

## 🏗️ Kubernetes Cluster Architecture

Kubernetes is a production-grade container orchestration engine designed to manage containerized workloads across a cluster of compute nodes.

```mermaid
graph TD
    subgraph ControlPlane ["Control Plane (Master Node)"]
        API["API Server (kube-apiserver)"]
        etcd["etcd (Key-Value State Store)"]
        Scheduler["Scheduler (kube-scheduler)"]
        CM["Controller Manager (kube-controller-manager)"]
        
        API <--> etcd
        Scheduler <--> API
        CM <--> API
    end

    subgraph WorkerNode ["Worker Node"]
        Kubelet["Kubelet (Node Agent)"]
        Proxy["Kube-proxy (Network Proxy)"]
        Runtime["Container Runtime (containerd)"]
        
        Kubelet <--> API
        Proxy <--> API
        Kubelet --> Runtime
    end
    
    style ControlPlane fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style WorkerNode fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
```

### Control Plane Components
* **API Server (`kube-apiserver`)**: The entry point for the cluster. All communication (internal and external) happens through the API Server.
* **`etcd`**: A highly available, distributed key-value store that houses the authoritative cluster state database.
* **Scheduler (`kube-scheduler`)**: Monitors newly created Pods that have no assigned node and selects the best node for them to run on.
* **Controller Manager (`kube-controller-manager`)**: Runs daemon controllers (e.g. node controller, replication controller) that maintain the desired state of the cluster.

### Worker Node Components
* **Kubelet**: An agent running on each node that ensures containers are running in a Pod according to the PodSpecs received from the API Server.
* **Kube-proxy**: A network proxy running on each node that maintains network rules, enabling communication to Pods from inside or outside the cluster.

---

## 🚦 Ingress Traffic Routing Flow

Ingress manages external HTTP/S routing to services within the cluster, acting as a smart layer 7 reverse proxy.

```mermaid
graph TD
    Client["Client Request (https://app.example.com)"] --> Ingress["Ingress Controller (Nginx / ALB)"]
    Ingress -->|Route based on Host/Path| Service["K8s Service (ClusterIP)"]
    Service -->|Endpoint Load Balancing| Pod1["App Pod 1"]
    Service -->|Endpoint Load Balancing| Pod2["App Pod 2"]
    
    style Ingress fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
    style Service fill:#aec7e8,stroke:#333,stroke-width:2px
    style Pod1 fill:#ffbb78,stroke:#333,stroke-width:1px
    style Pod2 fill:#ffbb78,stroke:#333,stroke-width:1px
```

---

## 🎛️ Kubernetes Services Table

Services provide a stable, virtual network IP address mapping to dynamic, ephemeral Pods.

| Service Type | Primary Purpose | Scope |
| :--- | :--- | :--- |
| **ClusterIP (Default)** | Exposes the Service on a cluster-internal IP. | Internal cluster traffic only. |
| **NodePort** | Exposes the Service on each Node's IP at a static port (range `30000-32767`). | Accessible outside the cluster using `<NodeIP>:<NodePort>`. |
| **LoadBalancer** | Provisions an external load balancer in the hosting cloud provider (e.g. AWS ELB). | Direct public access over the internet. |
| **ExternalName** | Maps the Service to a DNS name alias (CNAME record). | Integrates external third-party services. |

---

## 📦 Helm: The Kubernetes Package Manager

Helm groups YAML configuration templates (Deployments, Services, ConfigMaps) into version-controlled packages called **Charts**.

### Typical Chart Layout
```text
my-chart/
├── Chart.yaml          <─── Metadata (name, description, chart version)
├── values.yaml         <─── Default configuration parameters (variables)
└── templates/          <─── HCL/YAML manifests compiled with values
    ├── deployment.yaml
    └── service.yaml
```

---

## 🐞 Kubernetes Troubleshooting Runbook

### 1. Pod is stuck in `ImagePullBackOff` or `ErrImagePull`
**Symptom**: Pod fails to start, displaying pulling errors.
```bash
# 1. Fetch detailed events for the failing Pod:
kubectl describe pod <pod-name>

# Common Root Causes:
# - Image tag does not exist.
# - Private registry credentials are missing (ImagePullSecrets config is required).
```

### 2. Pod is stuck in `CrashLoopBackOff`
**Symptom**: Pod starts but immediately exits and restarts in a loop.
```bash
# 1. Retrieve the container's standard output logs:
kubectl logs <pod-name>

# 2. If the container restarted recently, view the previous run logs:
kubectl logs <pod-name> --previous

# Common Root Causes:
# - Application configuration error (missing database connection variable).
# - Container health check probe is failing.
```

### 3. Service routing fails
**Symptom**: Request to service IP times out or returns error.
```bash
# 1. Verify that the Service has active endpoints (representing healthy Pods):
kubectl get endpoints <service-name>

# Fix: If endpoints are <none>, check that the Service selector labels match the Pod labels.
```
