# 📘 DevOps Interview Bible - Volume 9: Kubernetes (Part 1: Q1 to Q75)

> **Domain:** Kubernetes Architecture, Control Plane, Pods, Workloads, Services, Storage & RBAC  
> **Target Audience:** Junior to Lead DevOps / K8s Engineers / SREs  
> **Contents:** Questions 1 - 75

---

## 📑 Table of Contents (Part 1)
- [Section 1: Kubernetes Core Architecture (Q1 - Q15)](#section-1-kubernetes-core-architecture-q1---q15)
- [Section 2: Pods & Container Lifecycle (Q16 - Q30)](#section-2-pods--container-lifecycle-q16---q30)
- [Section 3: Workload Controllers (Deployments, StatefulSets, DaemonSets) (Q31 - Q45)](#section-3-workload-controllers-deployments-statefulsets-daemonsets-q31---q45)
- [Section 4: Networking & Service Discovery (Services, Ingress) (Q46 - Q60)](#section-4-networking--service-discovery-services-ingress-q46---q60)
- [Section 5: ConfigMaps, Secrets, Volumes & RBAC (Q61 - Q75)](#section-5-configmaps-secrets-volumes--rbac-q61---q75)

---

## Section 1: Kubernetes Core Architecture (Q1 - Q10)

### Q1: What is Kubernetes (K8s) and why is it the industry standard container orchestrator?
**Answer:**
Kubernetes is an open-source container orchestration platform that automates deployment, scaling, load balancing, self-healing, and management of containerized applications across clusters of host nodes.

---

### Q2: Explain the Master Node (Control Plane) Architecture components.
**Answer:**

```text
+---------------------------------------------------------------------------------+
|                          KUBERNETES CONTROL PLANE                               |
|                                                                                 |
|  [ API Server (kube-apiserver) ] <====> [ etcd Distributed Key-Value Store ]   |
|                 ^                                                               |
|                 |                                                               |
|  [ Controller Manager ]                    [ Scheduler (kube-scheduler) ]        |
+---------------------------------------------------------------------------------+
```

1. **`kube-apiserver`:** The central REST API gateway and communications hub for all cluster operations. Validates and processes YAML requests.
2. **`etcd`:** Consistent, highly available distributed key-value store holding the complete state and configuration database of the cluster.
3. **`kube-scheduler`:** Assigns newly created Pods to optimal worker nodes based on resource requirements, affinity rules, and taints.
4. **`kube-controller-manager`:** Runs core controller loops (DeploymentController, NodeController, ReplicaSetController) to maintain desired cluster state.
5. **`cloud-controller-manager`:** Integrates with underlying cloud providers (AWS, Azure, GCP) to manage cloud load balancers and storage volumes.

---

### Q3: Explain the Worker Node Architecture components.
**Answer:**

```text
+---------------------------------------------------------------------------------+
|                             WORKER NODE                                         |
|                                                                                 |
|  [ kubelet ] <========(HTTPS)=========> [ Control Plane API Server ]            |
|       |                                                                         |
|       v                                                                         |
|  [ Container Runtime (containerd) ] <===> [ Pod 1 ] [ Pod 2 ] [ Pod 3 ]         |
|                                                ^                                |
|  [ Network Proxy (kube-proxy) ] ---------------| (iptables / IPVS routing)       |
+---------------------------------------------------------------------------------+
```

1. **`kubelet`:** The primary node agent that watches PodSpecs from API server and ensures designated containers are running and healthy.
2. **`kube-proxy`:** Network proxy running on each node managing virtual IP routing (via `iptables` or IPVS) for Kubernetes Services.
3. **Container Runtime (`containerd` / CRI-O):** Low-level software executing actual container processes.

---

### Q4: Why is `etcd` critical? How do you back up `etcd`?
**Answer:**
`etcd` stores the entire state of the Kubernetes cluster. If `etcd` is destroyed without a backup, the cluster state is permanently lost!

**Backup Command:**
```bash
ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /tmp/etcd-backup.db
```

---

### Q5: What happens when a user runs `kubectl apply -f deployment.yaml` under the hood?
**Answer:**
1. `kubectl` validates YAML and converts request to HTTP POST payload sent to `kube-apiserver`.
2. `kube-apiserver` authenticates/authorizes request via RBAC and passes it through Admission Controllers.
3. `kube-apiserver` writes Deployment object into `etcd`.
4. **Deployment Controller** detects new Deployment, creates a **ReplicaSet** object.
5. **ReplicaSet Controller** detects new ReplicaSet, creates designated number of **Pod** objects in `Pending` state.
6. **`kube-scheduler`** assigns pending pods to healthy worker nodes based on resource capacity and writes node assignments to `etcd`.
7. **`kubelet`** on target node detects pod assigned to it, instructs `containerd` to pull images and start containers.
8. `kubelet` reports Pod status `Running` back to `kube-apiserver`.

---

### Q6: What is Container Runtime Interface (CRI)?
**Answer:**
A plugin interface enabling `kubelet` to use different OCI-compliant container runtimes (`containerd`, `CRI-O`) without recompiling Kubernetes.

---

### Q7: What is Container Network Interface (CNI)?
**Answer:**
A standardized interface allowing third-party network plugins (Calico, Flannel, AWS VPC CNI, Cilium) to configure pod networking and IP assignment.

---

### Q8: What is Container Storage Interface (CSI)?
**Answer:**
A standardized plugin interface allowing storage vendors (AWS EBS, NetApp, Ceph) to expose block and file storage to Kubernetes containers.

---

### Q9: What is Declarative Management in Kubernetes?
**Answer:**
You define the **desired state** in YAML files (`kubectl apply`). Controllers continuously compare desired state against actual state and make adjustments to achieve reconciliation.

---

### Q10: What is Declarative Reconciliation Loop?
**Answer:**
$$\text{Reconcile Loop} = \text{Observe Actual State} \longrightarrow \text{Compare with Desired State} \longrightarrow \text{Apply Fixes}$$
(Runs continuously inside Controller Manager).

---

## Section 2: Pods & Container Lifecycle (Q11 - Q30)

### Q11: What is a Pod in Kubernetes?
**Answer:**
A Pod is the smallest, most basic deployable execution unit in Kubernetes. A Pod encapsulates **one or more containers** that share the same network namespace (IP address and port space) and storage volumes.

---

### Q12: Why can containers inside the same Pod talk to each other via `localhost`?
**Answer:**
All containers in a single Pod share the same **Network Namespace** (created by the initial `pause` container). Therefore, they share the same IP address and can communicate over `localhost:port`.

---

### Q13: What is a Multi-Container Pod Pattern (Sidecar, Adapter, Ambassador)?
**Answer:**
* **Sidecar Pattern:** Auxiliary container running alongside main app container to enhance functionality (e.g. Istio proxy, log shipper like Fluentbit).
* **Adapter Pattern:** Container that standardizes and translates output formats of main container (e.g., metric adapter).
* **Ambassador Pattern:** Container acting as a proxy connecting main container to external services (e.g. database proxy).

---

### Q14: What is an Init Container?
**Answer:**
Specialized containers that run to completion **BEFORE** app containers start. Used for pre-flight setup (e.g., waiting for database to become reachable).

```yaml
spec:
  initContainers:
  - name: wait-for-db
    image: busybox
    command: ['sh', '-c', 'until nc -z db-service 5432; do sleep 2; done;']
```

---

### Q15: Explain Liveness, Readiness, and Startup Probes.
**Answer:**

```text
Startup Probe   ---> Checks if app has booted (Pauses Liveness/Readiness during boot)
Readiness Probe ---> Checks if app can handle user traffic (If fails: Removes Pod from Service Endpoints)
Liveness Probe  ---> Checks if app is alive (If fails: Kubelet KILLS and restarts container)
```

---

### Q16: Write a complete Pod definition with Probes and Resource Requests/Limits.
**Answer:**

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-app
  labels:
    app: web
spec:
  containers:
  - name: main-app
    image: nginx:1.24-alpine
    resources:
      requests:
        memory: "128Mi"
        cpu: "250m"
      limits:
        memory: "512Mi"
        cpu: "500m"
    ports:
    - containerPort: 80
    readinessProbe:
      httpGet:
        path: /healthz
        port: 80
      initialDelaySeconds: 5
      periodSeconds: 10
    livenessProbe:
      httpGet:
        path: /healthz
        port: 80
      initialDelaySeconds: 15
      periodSeconds: 20
```

---

### Q17: What is the difference between Resource Requests vs Resource Limits?
**Answer:**
* **Requests:** Minimum guaranteed CPU/Memory reserved for the pod. **Used by `kube-scheduler`** to select an eligible node with free capacity.
* **Limits:** Hard maximum ceiling enforced at runtime by Linux cgroups.

---

### Q18: What happens when a Pod exceeds its Memory Limit vs CPU Limit?
**Answer:**
* **Memory Limit Exceeded:** Linux kernel OOM Killer terminates the pod instantly with **Exit Code 137 (OOMKilled)**.
* **CPU Limit Exceeded:** Container is NOT killed; CPU usage is **throttled** (slowed down).

---

### Q19: What is `cpu: 250m` or `cpu: 0.25`?
**Answer:**
`1000m` (millicores) equals **1 vCPU / 1 CPU Core**.
`250m` equals **0.25 vCPU (25% of 1 CPU core)**.

---

### Q20: What are Quality of Service (QoS) classes in Kubernetes?
**Answer:**
Kubernetes assigns 3 QoS classes to pods to determine eviction priority during node memory pressure:
1. **Guaranteed:** Requests equal Limits for ALL containers in Pod (Last to be evicted).
2. **Burstable:** Requests are specified but lower than Limits (Evicted after BestEffort).
3. **BestEffort:** NO Requests or Limits defined (First to be evicted when node runs low on RAM!).

---

### Q21: What is a Pause Container (`infra container`)?
**Answer:**
A tiny, invisible container launched first in every Pod. It holds the IPC and Network namespaces open so other app containers in the pod can share them.

---

### Q22: Explain Pod Lifecycle States (`Pending`, `Running`, `Succeeded`, `Failed`, `Unknown`).
**Answer:**
* `Pending`: Pod accepted by cluster, but images downloading or waiting to be scheduled on node.
* `Running`: Pod bound to node; all containers created and at least one is executing.
* `Succeeded`: All containers terminated successfully (exit 0).
* `Failed`: All containers terminated; at least one failed (non-zero exit).

---

### Q23: What is ImagePullPolicy (`Always`, `IfNotPresent`, `Never`)?
**Answer:**
* `IfNotPresent` (Default for tagged images): Pulls image from remote registry ONLY if missing on node.
* `Always` (Default for `:latest` tag): Queries registry every time to check image hash.
* `Never`: Forces node to use only local images.

---

### Q24: What is Taint and Toleration?
**Answer:**
* **Taint (Set on Node):** Repels pods from running on the node unless the pod has a matching toleration.
* **Toleration (Set on Pod):** Allows (tolerates) the pod to be scheduled on a tainted node.

```bash
# Taint node to reserve for GPU jobs
kubectl taint nodes node1 gpu=true:NoSchedule
```

---

### Q25: What is Node Affinity vs NodeSelector?
**Answer:**
* **`nodeSelector`:** Simple key-value label matching to pin pods to nodes (`disktype: ssd`).
* **Node Affinity:** Expressive language using logical operators (`In`, `NotIn`, `Exists`) supporting **Hard rules** (`requiredDuringSchedulingIgnoredDuringExecution`) and **Soft rules** (`preferredDuringSchedulingIgnoredDuringExecution`).

---

### Q26: What is Pod Topology Spread Constraints?
**Answer:**
Controls how Pods are distributed across failure-domains (AZs, regions, nodes) to achieve true high availability.

---

### Q27: How do you gracefully shut down a Pod?
**Answer:**
1. `kubectl delete pod` sets `deletionTimestamp`.
2. Kubelet sends `SIGTERM` signal to containers.
3. Kubelet waits up to `terminationGracePeriodSeconds` (default 30s) for containers to clean up.
4. If containers are still running after grace period, Kubelet sends `SIGKILL`.

---

### Q28: What is `preStop` hook?
**Answer:**
A lifecycle script/command executed inside the container BEFORE the `SIGTERM` signal is sent. Used to trigger graceful connection draining.

---

### Q29: What is Static Pod?
**Answer:**
A Pod managed directly by `kubelet` on a specific node without control plane API server oversight (defined in `/etc/kubernetes/manifests/`). Used to run control plane components (`kube-apiserver`, `etcd`).

---

### Q30: How do you debug a crashing Pod?
**Answer:**
```bash
# 1. View detailed events and status
kubectl describe pod <pod_name>

# 2. View container logs
kubectl logs <pod_name> -c <container_name>

# 3. View logs of PREVIOUS crashed container instance
kubectl logs <pod_name> --previous
```

---

## Section 3: Workload Controllers (Deployments, StatefulSets, DaemonSets) (Q31 - Q45)

### Q31: What is a Kubernetes Deployment?
**Answer:**
A declarative workload controller that manages stateless pod replicas via **ReplicaSets**, enabling rolling updates, rollbacks, and scaling.

---

### Q32: What is a ReplicaSet?
**Answer:**
A controller ensuring a specified number of identical pod replicas are running at any given time using a label selector. (Deployments manage ReplicaSets automatically).

---

### Q33: How does a Deployment perform Rolling Updates?
**Answer:**

```text
v1 ReplicaSet [Pod1] [Pod2] [Pod3]
                      |
        (Deployment Rolling Update starts)
                      v
v1 ReplicaSet [Pod1] [Pod2]           <--- Scaled Down
v2 ReplicaSet [NewPod1] [NewPod2]     <--- Scaled Up
```
Deployments create a new ReplicaSet for the new version, gradually scaling UP the new ReplicaSet while scaling DOWN the old ReplicaSet.

---

### Q34: Explain Deployment Strategies: RollingUpdate vs Recreate.
**Answer:**
* **`RollingUpdate` (Default):** Zero downtime update. Gradually replaces old pods with new pods matching `maxSurge` and `maxUnavailable` settings.
* **`Recreate`:** Kills ALL old pods first BEFORE launching new pods. Causes downtime, but prevents multi-version data schema conflicts.

---

### Q35: What is `maxSurge` and `maxUnavailable` in Rolling Updates?
**Answer:**
* **`maxSurge`:** Maximum number of Pods created *above* desired replica count during update (e.g. `25%`).
* **`maxUnavailable`:** Maximum number of Pods that can be offline during update (e.g. `25%`).

---

### Q36: How do you rollback a failed Deployment?
**Answer:**
```bash
# View revision history
kubectl rollout history deployment/web-app

# Rollback to immediately previous revision
kubectl rollout undo deployment/web-app

# Rollback to specific revision 2
kubectl rollout undo deployment/web-app --to-revision=2
```

---

### Q37: What is a StatefulSet and how does it differ from a Deployment?
**Answer:**
StatefulSet manages stateful applications (Databases, Kafka, Cassandra) requiring unique network identities and persistent storage.

| Feature | Deployment (Stateless) | StatefulSet (Stateful) |
| :--- | :--- | :--- |
| **Pod Identity** | Random hashes (`web-7d4f9-x8z2`) | Ordered, sticky index (`db-0`, `db-1`) |
| **Storage** | Shared / Ephemeral | Unique PVC per Pod (`data-db-0`) |
| **Scaling** | Random parallel startup/shutdown | Strict sequential startup/shutdown |
| **Network** | Shared ClusterIP Service | Headless Service (Direct DNS per Pod) |

---

### Q38: What is a Headless Service in StatefulSets?
**Answer:**
A Service with `clusterIP: None`. It returns individual Pod A-records directly (`db-0.db-service.default.svc.cluster.local`), allowing DB replicas to locate master node for clustering.

---

### Q39: What is a DaemonSet?
**Answer:**
Ensures that **ALL (or selected) worker nodes run exactly 1 copy of a Pod**.
* **Use Cases:** Log collectors (Fluentbit), Monitoring agents (Datadog), Network plugins (Calico, `kube-proxy`).

---

### Q40: What is a Kubernetes Job vs CronJob?
**Answer:**
* **Job:** Runs short-lived batch tasks to completion (Exit 0) and stops.
* **CronJob:** Runs Jobs automatically on a time-based schedule using cron syntax.

---

### Q41: What happens if a CronJob takes longer to finish than the cron interval?
**Answer:**
Controlled by `concurrencyPolicy`:
* `Allow` (Default): Allows concurrent execution of overlapping jobs.
* `Forbid`: Skips launching new job if previous run is still active.
* `Replace`: Cancels currently running job and launches new one.

---

### Q42: How do you pause and resume a Deployment?
**Answer:**
```bash
kubectl rollout pause deployment/web-app
# (Make multiple configuration edits...)
kubectl rollout resume deployment/web-app
```

---

### Q43: How do you scale a Deployment using CLI?
**Answer:**
```bash
kubectl scale deployment/web-app --replicas=10
```

---

### Q44: What is `revisionHistoryLimit` in a Deployment?
**Answer:**
Specifies how many old ReplicaSets are retained to allow rollbacks (Default = 10).

---

### Q45: What is `podManagementPolicy: Parallel` in StatefulSets?
**Answer:**
Overrides default ordered sequential pod creation, launching or terminating all StatefulSet pods simultaneously in parallel.

---

## Section 4: Networking & Service Discovery (Services, Ingress) (Q46 - Q60)

### Q46: What is a Kubernetes Service?
**Answer:**
An abstract abstraction establishing a stable virtual IP (ClusterIP) and DNS entry pointing to a dynamic set of Pods matching a label selector.

---

### Q47: Explain the 4 Kubernetes Service Types.
**Answer:**

```text
1. ClusterIP (Default): Internal virtual IP accessible ONLY inside cluster.
2. NodePort: Exposes service on fixed static port (30000-32767) on EVERY worker node IP.
3. LoadBalancer: Provisions cloud load balancer (AWS ALB/NLB) pointing to NodePort.
4. ExternalName: Maps service to external CNAME DNS record (e.g. external DB).
```

---

### Q48: What is `kube-proxy` and how does it route Service traffic?
**Answer:**
`kube-proxy` watches the API Server for Service and Endpoint changes.
* **`iptables` Mode (Default):** Inserts random load-balancing NAT rules into node kernel `iptables`.
* **IPVS Mode (High Scale):** Uses Netfilter IPVS hash tables for $O(1)$ scaling performance.

---

### Q49: What is an Endpoints / EndpointSlice object?
**Answer:**
An automatically created object tracking the live private IP addresses and ports of healthy Pods matching a Service's label selector.

---

### Q50: What is Kubernetes Ingress?
**Answer:**
An API object managing external HTTP/HTTPS access to cluster services, providing URL routing, SSL termination, and virtual hosting (Layer 7 Load Balancer).

---

### Q51: What is an Ingress Controller?
**Answer:**
The actual reverse proxy daemon (e.g. **Nginx Ingress Controller**, **AWS Load Balancer Controller**, Traefik) that implements rules defined in Ingress manifests.

---

### Q52: Write a complete Ingress manifest with TLS termination.
**Answer:**

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: main-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - app.example.com
    secretName: app-tls-secret
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: api-service
            port:
              number: 5000
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-service
            port:
              number: 80
```

---

### Q53: Explain Kubernetes Internal DNS Naming Format.
**Answer:**
$$\text{Fully Qualified Domain Name (FQDN)} = \text{service-name}.\text{namespace}.\text{svc}.\text{cluster}.\text{local}$$

*Example:* `postgres-service.production.svc.cluster.local`

---

### Q54: What is CoreDNS in Kubernetes?
**Answer:**
A modular, flexible DNS server running as a cluster add-on pod that handles internal service discovery for all pods.

---

### Q55: What is Gateway API in Kubernetes?
**Answer:**
The next-generation evolutionary successor to Ingress. Provides advanced role-oriented, expressive traffic management (header routing, traffic splitting, gRPC support).

---

### Q56: What is Container Network Interface (CNI) Plugin?
**Answer:**
Software providing pod-to-pod networking across worker nodes.
* **Calico / Flannel:** Virtual overlay networks (VXLAN).
* **AWS VPC CNI:** Assigns real AWS VPC private IPs directly to Pods.

---

### Q57: Can Pods communicate across different Namespaces by default?
**Answer:**
Yes! Namespaces provide logical resource isolation, NOT network security isolation. Network Policies are required to block inter-namespace traffic.

---

### Q58: What is NodePort port range?
**Answer:**
Default range is **`30000 - 32767`**.

---

### Q59: What is `sessionAffinity: ClientIP` on a Service?
**Answer:**
Routes client connections originating from the same IP address to the exact same Pod instance (Sticky Sessions).

---

### Q60: What happens if a Pod fails its Readiness Probe?
**Answer:**
The Service controller **removes the failing Pod's IP from the Endpoints list**, stopping all new user traffic routing to that pod until it becomes ready again.

---

## Section 5: ConfigMaps, Secrets, Volumes & RBAC (Q61 - Q75)

### Q61: What is a ConfigMap?
**Answer:**
An API object used to store non-confidential configuration key-value pairs, decoupling configuration artifacts from container image code.

---

### Q62: What is a Kubernetes Secret?
**Answer:**
An API object used to store sensitive data (passwords, TLS certs, API keys).
* *Crucial Warning:* Secrets are stored **base64-encoded in plaintext** inside `etcd` by default! They must be encrypted at rest using KMS.

---

### Q63: How do you inject ConfigMaps/Secrets into Pods?
**Answer:**
1. As **Environment Variables** (`envFrom` or `valueFrom`).
2. As **Mounted Files** inside a volume path.

```yaml
volumeMounts:
- name: config-vol
  mountPath: /etc/config
volumes:
- name: config-vol
  configMap:
    name: app-config
```

---

### Q64: What happens when an updated ConfigMap is mounted as a Volume vs Environment Variable?
**Answer:**
* **Mounted Volume:** Updates **automatically propagate** to the file inside the container within seconds without restarting the Pod.
* **Environment Variable:** Does NOT update automatically. Pod **must be restarted** to read new variable values.

---

### Q65: What is PersistentVolume (PV) vs PersistentVolumeClaim (PVC)?
**Answer:**
* **PV (PersistentVolume):** Physical storage resource in the cluster provisioned by admin or storage driver (e.g. 50GB AWS EBS volume).
* **PVC (PersistentVolumeClaim):** A request for storage by a user/pod (e.g. *"Give me 10GB ReadWriteOnce storage"*). PVC binds to a matching PV.

---

### Q66: What is a StorageClass and Dynamic Provisioning?
**Answer:**
`StorageClass` defines the type/provisioner of storage (e.g. AWS `gp3`). When a PVC requests storage, `StorageClass` automatically provisions the underlying physical cloud disk dynamically!

---

### Q67: Explain Access Modes for Volumes (`RWO`, `ROX`, `RWX`).
**Answer:**
* **`ReadWriteOnce` (RWO):** Volume mounted read-write by a **single worker node**.
* **`ReadOnlyMany` (ROX):** Volume mounted read-only by **many nodes**.
* **`ReadWriteMany` (RWX):** Volume mounted read-write simultaneously by **many nodes** (e.g., EFS / NFS).

---

### Q68: What is Volume Reclaim Policy (`Retain`, `Delete`)?
**Answer:**
Defines what happens to the underlying PV disk when its bound PVC is deleted:
* `Retain`: Disk persists; manual cleanup required (Data safe).
* `Delete`: Dynamically provisioned storage volume is automatically erased.

---

### Q69: Explain Kubernetes RBAC (Role, ClusterRole, RoleBinding, ClusterRoleBinding).
**Answer:**

```text
Role / RoleBinding: Applied ONLY within a single specific Namespace.
ClusterRole / ClusterRoleBinding: Applied Cluster-Wide across ALL Namespaces.
```

* **Role / ClusterRole:** Defines WHAT actions (`get`, `list`, `create`) can be performed on WHICH API resources (`pods`, `services`).
* **RoleBinding / ClusterRoleBinding:** Binds a Role to a User, Group, or ServiceAccount.

---

### Q70: What is a ServiceAccount?
**Answer:**
An identity created inside Kubernetes to grant API access permissions to Pod processes (e.g., granting a CI/CD pod rights to deploy resources).

---

### Q71: Write a Role granting read access to Pods in `dev` namespace.
**Answer:**

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  namespace: dev
  name: pod-reader
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "watch", "list"]
```

---

### Q72: What is `emptyDir` volume?
**Answer:**
A temporary empty volume created when a Pod is assigned to a node. Wiped permanently when the Pod is deleted.

---

### Q73: What is `hostPath` volume?
**Answer:**
Mounts a file or directory directly from the host worker node filesystem into the pod (Used by node monitoring agents).

---

### Q74: How do you integrate HashiCorp Vault or AWS Secrets Manager with Kubernetes?
**Answer:**
Use **External Secrets Operator (ESO)** or **Secrets Store CSI Driver** to sync cloud secrets into native Kubernetes Secrets dynamically.

---

### Q75: How do you test if a ServiceAccount has permission to perform an action?
**Answer:**
```bash
kubectl auth can-i create deployments --as=system:serviceaccount:default:my-sa
```
