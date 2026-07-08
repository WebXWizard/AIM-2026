# ❓ Chapter 12 Interview Questions: Kubernetes

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is a Pod in Kubernetes?
**Answer**: A Pod is the smallest, most basic deployable unit in Kubernetes. It represents a single instance of a running process in your cluster. A Pod houses one or more containers (tightly coupled) that share the same network namespace (same IP address and ports space), loopback interface, IPC channels, and storage volumes.

#### Q2. Explain the purpose of a Service resource in Kubernetes.
**Answer**: Pods are ephemeral; they can be terminated or rescheduled at any time, changing their IP addresses. A Service is an abstraction layer that defines a logical set of Pods and a policy to access them. It assigns a single, stable IP address and DNS name, routing and load balancing incoming traffic across all matching Pods.

---

### B. Intermediate Level

#### Q3. Explain the difference between Resource Requests and Resource Limits.
**Answer**:
* **Resource Requests**: The minimum amount of CPU and Memory the container requires to run. The Scheduler uses this value to determine which node has enough unallocated capacity to host the Pod.
* **Resource Limits**: The maximum amount of CPU and Memory the container is allowed to consume at runtime. If a container exceeds its memory limit, the kernel terminates it (OOMKilled - Exit Code 137). If it exceeds CPU limits, the kernel throttles its execution speed.

#### Q4. What is the difference between a Deployment and a StatefulSet?
**Answer**:
* **Deployment**: Used for stateless applications (like web servers). Replicas are identical, interchangeable, and share the same storage volume. If a Pod restarts, it gets a random name and new IP address.
* **StatefulSet**: Used for stateful applications (like databases). Replicas are not interchangeable. Each Pod gets a persistent, ordinal identifier (e.g. `db-0`, `db-1`) that remains identical after restarts. Each Pod is associated with its own dedicated storage volume.

---

### C. Advanced Level

#### Q5. Describe the Kubernetes API Server request workflow (Authentication to Admission Control).
**Answer**: When a request hits `kube-apiserver` (e.g. `kubectl apply`):
1. **Authentication**: The server validates the caller's identity (using client certificates, tokens, or OIDC).
2. **Authorization**: Checks permissions using Role-Based Access Control (RBAC). Verifies if the authenticated user has permissions to perform the action (e.g., creating a Pod).
3. **Admission Control**: Passes the request through admission webhooks:
   * **Mutating Webhooks**: Can modify the resource manifest (e.g., injecting sidecar proxies).
   * **Validating Webhooks**: Audit constraints (e.g. verifying memory requests are set). If validation fails, the request is rejected.
4. **Write to etcd**: The validated resource state is committed to the etcd database.

#### Q6. What is a Headless Service and why do we use it in database clustering?
**Answer**: A Headless Service is configured by setting `clusterIP: None` in the service manifest.
* **Why**: Instead of routing traffic to a single virtual cluster IP, a Headless Service returns the exact list of IP addresses of all backing pods directly during DNS queries.
* **Use Case**: Used in database stateful sets (like MongoDB or Cassandra) where nodes must identify and connect directly to each other to establish replication topologies, rather than routing through load balancers.

---

### D. HR & Scenario Level

#### Q7. A developer tells you "My Pod is stuck in Pending status". How do you troubleshoot?
**Answer**: I follow a structured diagnostic process:
1. **Describe the Pod**: Run `kubectl describe pod <name>` and check the "Events" section at the bottom.
2. **Analyze Events**: Look for scheduling warnings:
   * **Insufficient CPU/Memory**: The cluster nodes lack available CPU or RAM capacity matching the resource requests.
   * **Taints and Tolerations**: The Pod does not tolerate the taints configured on the nodes.
   * **Unattached Volumes**: The Pod is waiting for a Persistent Volume to be provisioned.
3. **Resolution**: Adjust pod resource request parameters, clean up idle pods, or scale the node cluster pool.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which Control Plane component stores all cluster state metadata?
   * A) kube-apiserver
   * B) etcd (Correct)
   * C) kube-scheduler
   * D) kubelet
2. Which agent runs on each worker node, ensuring containers inside pods are running?
   * A) kubelet (Correct)
   * B) kube-proxy
   * C) containerd
   * D) API Server
3. What is the smallest deployable execution unit in Kubernetes?
   * A) Container
   * B) Pod (Correct)
   * C) Service
   * D) Namespace
4. Which exit code indicates a container was terminated due to an Out-of-Memory (OOM) error?
   * A) 1
   * B) 137 (Correct)
   * C) 255
   * D) 0
5. What resource type allocates a stable, virtual IP address to load balance traffic across pods?
   * A) Deployment
   * B) Service (Correct)
   * C) ConfigMap
   * D) Secret
6. Which service type exposes the service externally using a cloud provider's load balancer?
   * A) ClusterIP
   * B) NodePort
   * C) LoadBalancer (Correct)
   * D) ExternalName
7. What command displays real-time resource usage statistics for cluster nodes?
   * A) `kubectl get nodes`
   * B) `kubectl top nodes` (Correct)
   * C) `kubectl describe nodes`
   * D) `kubectl stats`
8. Which directory contains static Pod manifests on worker nodes?
   * A) `/etc/kubernetes/manifests` (Correct)
   * B) `/var/lib/kubelet`
   * C) `/etc/kubernetes/pki`
   * D) `/etc/docker`
9. What setting creates a Headless Service in a service manifest?
   * A) `type: Headless`
   * B) `clusterIP: None` (Correct)
   * C) `targetPort: 0`
   * D) `selector: null`
10. Which controller ensures that exactly one replica of a Pod runs on every node in the cluster?
    * A) ReplicaSet
    * B) Deployment
    * C) DaemonSet (Correct)
    * D) StatefulSet

### B. 10 Theory Questions
1. Describe the difference between the Control Plane and Worker Nodes.
2. Explain the purpose of the kube-scheduler's filtering and scoring phases.
3. How does the Container Network Interface (CNI) enable pod-to-pod communication?
4. What is the role of etcd in a multi-master high-availability cluster?
5. Explain the difference between ClusterIP, NodePort, and LoadBalancer service types.
6. What is a Sidecar container and when is it used?
7. Explain how taints and tolerations control pod scheduling.
8. What is a Persistent Volume (PV) and how does it differ from a Persistent Volume Claim (PVC)?
9. Describe the rolling update rollout strategy in deployments.
10. What is an Ingress Controller and how does it manage Layer 7 routing?

### C. 10 Practical Terminal Tasks
1. Install `kubectl` on a Linux host.
2. Initialize a local single-node cluster using Minikube.
3. Apply a Deployment manifest `web.yaml`.
4. Stream console output logs for a pod in real-time.
5. Create a secure tunnel forwarding local port 8080 to service port 80.
6. List all namespaces active in your cluster.
7. Scale a deployment to 5 replicas using CLI commands.
8. Inspect the detailed status events of a failed pod.
9. Delete a pod, verifying the deployment creates a replacement automatically.
10. View the cluster configuration settings file.

### D. 5 Scenario Questions
1. **Scenario**: A pod's state displays `CrashLoopBackOff`. How do you identify the root cause and resolve the issue?
2. **Scenario**: You configure a StatefulSet database. When a pod restarts, it receives a new IP. How do you configure network resolution to ensure other nodes can connect to it?
3. **Scenario**: You want to update an application from version `v1` to `v2` without causing downtime. How do you configure a rolling update?
4. **Scenario**: A pod requires access to database passwords. Storing passwords in a plain text config file is insecure. How do you configure and mount Secrets?
5. **Scenario**: You want to restrict traffic so that only pods inside the `frontend` namespace can connect to database pods in the `backend` namespace. How do you configure this?
