# ❓ Phase 10 Interview Questions: Kubernetes Orchestration (100+ Questions)

This compilation contains 100+ Kubernetes interview questions and answers, covering Control Plane components, scheduling, networking, storage, Helm, and security.

---

## ☸️ Section 1: Cluster Architecture & Control Plane (1–25)

#### 1. What is Kubernetes (K8s)?
An open-source container orchestration platform designed to automate the deployment, scaling, and management of containerized applications.

#### 2. What is the Control Plane in Kubernetes?
The collection of services that manage the overall state of the cluster, make scheduling decisions, detect cluster events, and respond to them (equivalent to the cluster brain).

#### 3. What are the key components of the Control Plane?
- `kube-apiserver` (exposes API)
- `etcd` (state database)
- `kube-scheduler` (assigns nodes to Pods)
- `kube-controller-manager` (runs background controllers)
- `cloud-controller-manager` (integrates cloud APIs)

#### 4. What is the API Server (`kube-apiserver`)?
The central management hub of the Kubernetes cluster. It exposes the HTTP API, validates requests, and updates configuration states in etcd. All components communicate via the API Server.

#### 5. What is `etcd` and why is it critical?
A highly available, consistent, and distributed key-value store used as Kubernetes' backing database for all cluster data (spec configurations, statuses, metadata). If etcd data is lost, the cluster is destroyed.

#### 6. What is the Scheduler (`kube-scheduler`)?
A Control Plane service that monitors newly created Pods with no assigned node, and selects the most optimal worker node based on resource availability, constraints, and affinity rules.

#### 7. What does the Controller Manager (`kube-controller-manager`) do?
A daemon that consolidates multiple control loops into a single binary. It monitors the state of the cluster through the API Server and makes changes attempting to move the current state toward the desired state.

#### 8. Name three controllers run by the Controller Manager.
- Node Controller (detects if nodes go down)
- Replication Controller (maintains Pod counts)
- Endpoint Controller (populates Service endpoints)

#### 9. What are Worker Nodes in Kubernetes?
The compute machines (VMs or bare-metal servers) that host and execute the actual containerized applications (workloads).

#### 10. What are the core components running on a Worker Node?
- **Kubelet** (agent monitoring PodSpecs)
- **Kube-proxy** (virtual network manager)
- **Container Runtime** (executes containers, e.g. containerd)

#### 11. What is the Kubelet?
An agent that runs on each node in the cluster. It ensures containers are running in a Pod according to the PodSpecs received from the API Server, restarting containers if they fail.

#### 12. What is Kube-proxy?
A network agent that runs on each node. It maintains network rules on host interfaces to allow network communication to Pods from inside or outside the cluster (utilizing iptables or IPVS).

#### 13. What is a Container Runtime?
The software responsible for executing container images on the host (e.g. `containerd`, `CRI-O`). Kubernetes interfaces with it using the Container Runtime Interface (CRI).

#### 14. What is the difference between a Node and a Pod?
* **Node**: A physical or virtual server machine in the cluster.
* **Pod**: The smallest deployable unit in Kubernetes, hosting one or more containers sharing network and storage resources.

#### 15. What is the purpose of the Container Network Interface (CNI)?
A library and standard specification that allows third-party plugins (like Calico, Flannel, Weave) to configure network interfaces and assign IP addresses to Pods in the cluster.

#### 16. What is a Namespace?
A virtual cluster abstraction within a physical Kubernetes cluster, used to partition resources and isolate environments (e.g., dev, testing, production) for different teams.

#### 17. How do you view all namespaces in a cluster?
Run `kubectl get ns`.

#### 18. What is the difference between declarative and imperative commands in kubectl?
* **Imperative**: You instruct Kubernetes exactly what to do using CLI commands (e.g. `kubectl run nginx --image=nginx`).
* **Declarative**: You define the desired state in a YAML file and tell Kubernetes to apply it (e.g. `kubectl apply -f nginx.yaml`), letting Kubernetes figure out how to match the state.

#### 19. What is Minikube?
A lightweight Kubernetes tool that provisions a single-node local cluster inside a VM or container on your workstation, designed for learning and local testing.

#### 20. What is `kubectl`?
The command-line tool used to communicate with the Kubernetes API Server to manage cluster resources.

#### 21. What is a kubeconfig file?
A configuration file (usually located at `~/.kube/config`) containing cluster API endpoints, security certificates, and authentication tokens, allowing `kubectl` to connect to target clusters.

#### 22. What is a Custom Resource Definition (CRD)?
A powerful feature that allows you to extend the Kubernetes API by defining custom resources (objects) beyond standard resources like Pods and Deployments, allowing developers to create custom operators.

#### 23. What is a Kubernetes Operator?
A software extension that utilizes Custom Resources (CRDs) to manage complex applications and their lifecycles automatically (e.g. managing database scaling and backups).

#### 24. What is declarative reconciliation?
The continuous process where Kubernetes controllers compare the actual state of resources in the cluster against the desired state defined in manifests, performing corrections automatically.

#### 25. Explain high availability in etcd.
`etcd` uses the Raft consensus algorithm. To maintain high availability and survive failures, etcd requires a quorum (majority) of active nodes, which is why clusters must be provisioned with an odd number of members (typically 3 or 5).

---

## 🎛️ Section 2: Pods, Deployments & Workloads (26–50)

#### 26. What is a Pod?
The basic execution unit of a Kubernetes application. It represents a single running process in your cluster and hosts one or more containers.

#### 27. Why would you run multiple containers inside a single Pod (Sidecar pattern)?
To run tightly coupled helper processes that must share the same network loopback interface, storage volumes, and lifecycle (e.g., a main web server container paired with a log-shipping sidecar container).

#### 28. Do containers in the same Pod share IP addresses?
Yes. They share the same network namespace, including IP address, network ports, and loopback interface. They can communicate with each other using `localhost`.

#### 29. What is a Deployment?
A controller resource that provides declarative updates for Pods and ReplicaSets. You describe a desired state in a Deployment manifest, and the deployment controller changes the actual state to the desired state at a controlled rate.

#### 30. What is a ReplicaSet?
A controller that ensures a specified number of identical Pod replicas are running at any given time. It is managed by Deployments under the hood.

#### 31. Explain what a DaemonSet is.
A controller that ensures all (or a subset of) nodes run a copy of a specific Pod. Common use cases include log collection daemons (fluentd) and monitoring agents (node-exporter).

#### 32. What is a StatefulSet?
A workload controller used to manage stateful applications. Unlike Deployments, it maintains a sticky identity for each Pod, provisioning them sequentially with persistent index names (e.g. `db-0`, `db-1`) and dedicated persistent storage.

#### 33. What is a Job in Kubernetes?
A controller that creates one or more Pods, ensures they run to completion (exit code 0), and then terminates. Used for batch runs or one-off migration tasks.

#### 34. What is a CronJob?
A wrapper around a Job that triggers execution periodically based on a defined cron schedule.

#### 35. Explain the Pod lifecycle states.
- **Pending**: API Server accepted the Pod, but it is not yet scheduled or downloading images.
- **Running**: Pod is bound to a node, and all containers are created and started.
- **Succeeded**: All containers terminated successfully (exit code 0) and will not restart.
- **Failed**: At least one container terminated in failure (non-zero exit code).
- **Unknown**: State cannot be obtained (typically network loss with the node Kubelet).

#### 36. What is the difference between Liveness, Readiness, and Startup Probes?
* **Liveness Probe**: Checks if the container is alive. If it fails, Kubelet kills the container and restarts it.
* **Readiness Probe**: Checks if the container is ready to accept network traffic. If it fails, the Pod's IP is removed from all associated Service endpoints.
* **Startup Probe**: Checks if the application inside the container has started up. Disables Liveness/Readiness checks until it succeeds to prevent premature restarts.

#### 37. What is `ImagePullBackOff`?
An error indicating that the Kubelet failed to pull the container image from the registry (due to network failure, wrong tag, or missing private pull credentials) and is backing off before retrying.

#### 38. What is `CrashLoopBackOff`?
An error indicating that a container started, crashed, restarted, and crashed again in a continuous loop. Kubelet backs off before retrying restarts to protect CPU resources.

#### 39. What are Init Containers?
Specialized containers that run to completion *before* the main app containers start in a Pod. Commonly used to run database migration scripts or wait for dependent services to be online.

#### 40. Explain resource Requests vs. Limits in a PodSpec.
* **Requests**: The minimum amount of CPU and RAM the container requires to run. The scheduler uses this to select a node.
* **Limits**: The maximum amount of CPU and RAM the container is allowed to consume on a node.

#### 41. What happens if a container exceeds its Memory Limit?
The container is terminated with an Out-of-Memory (OOM) error (exit code 137) and restarted by the Kubelet.

#### 42. What happens if a container exceeds its CPU Limit?
The container is throttled (its CPU usage is restricted), but it is not killed or restarted.

#### 43. Explain Pod anti-affinity.
Rules that instruct the scheduler to avoid placing new Pods on the same node or zone as existing Pods of a certain type, ensuring high availability (e.g. keeping replica Pods on separate nodes).

#### 44. What are Taints and Tolerations?
* **Taints**: Applied to *Nodes*. They allow a node to repel a set of Pods.
* **Tolerations**: Applied to *Pods*. They allow the Pod to schedule onto nodes with matching taints.

#### 45. What is a Node Selector?
A simple field in the PodSpec that specifies a key-value label pair a node must have to schedule that Pod:
```yaml
nodeSelector:
  disktype: ssd
```

#### 46. What is a Headless Service?
A Service with `clusterIP: None`. It does not provide a virtual IP or load balancing; instead, querying its DNS returns the direct A records (IPs) of all backend Pods, commonly used with StatefulSets.

#### 47. What is a Pod Disruption Budget (PDB)?
A configuration that limits the number of Pods of a given application that can be down simultaneously during voluntary disruptions (e.g. node drains for OS patching), protecting app availability.

#### 48. What does `kubectl drain <node-name>` do?
Evicts all running Pods from the target node, scheduling them onto other nodes, and marks the node as unschedulable to prepare it for maintenance.

#### 49. What does `kubectl cordon <node-name>` do?
Marks the target node as unschedulable, preventing new Pods from being placed on it, but does not evict existing Pods.

#### 50. How do you roll back a deployment using kubectl?
```bash
kubectl rollout undo deployment/my-deployment
```

---

## 🌐 Section 3: Networking, Services & Ingress (51–75)

#### 51. What is a Service in Kubernetes?
An abstraction that defines a logical set of Pods and a policy by which to access them, providing a stable, virtual IP and DNS name to target dynamic Pods.

#### 52. What are the four types of Kubernetes Services?
- **ClusterIP** (Internal IP only)
- **NodePort** (Static port exposed on Node IPs)
- **LoadBalancer** (Provisions cloud provider external LB)
- **ExternalName** (DNS CNAME redirect)

#### 53. What is the default Service type?
`ClusterIP`.

#### 54. Explain Ingress.
An API object that manages external access to services in a cluster, typically HTTP/S routing. It acts as a Layer 7 load balancer and reverse proxy, supporting host and path-based routing.

#### 55. What is the difference between Ingress and Ingress Controller?
* **Ingress**: The configuration rule set (YAML file) defining host/path routing.
* **Ingress Controller**: The actual daemon application (such as Nginx Ingress or Traefik) that runs in the cluster, reads the Ingress rules, and routes traffic.

#### 56. What is CoreDNS?
A flexible, extensible DNS server that runs in the cluster and registers DNS records for all Services and Pods, allowing services to resolve each other by name.

#### 57. What is a NetworkPolicy?
An API object that defines firewall rules at the Pod level, controlling how groups of Pods are allowed to communicate with each other and other network endpoints (ingress/egress traffic rules).

#### 58. By default, are Pod communications restricted in a cluster?
No. By default, Kubernetes networking is non-isolated; all Pods can communicate with all other Pods in the cluster without restrictions.

#### 59. What does the `targetPort` represent in a Service definition?
The port number the application container is listening on inside the Pod.

#### 60. What does the `port` represent in a Service?
The virtual port number the Service exposes to other cluster resources.

#### 61. What is a NodePort port range?
`30000` to `32767`.

#### 62. Explain the role of selectors in Services.
Selectors are key-value label queries (e.g. `app: web`). The Service controller queries the cluster for Pods with matching labels and maps them as active endpoints for the Service.

#### 63. What is Kube-dns?
The older DNS resolution system for Kubernetes, now replaced by CoreDNS.

#### 64. What is Service Mesh?
An infrastructure layer dedicated to handling secure, fast, and observable service-to-service communication, typically using sidecar proxies (e.g., Istio, Linkerd).

#### 65. What is a virtual IP in Kubernetes?
An IP address assigned to a Service that does not map to a physical network card, but is intercepted by `kube-proxy` rules to distribute traffic.

#### 66. How does a Pod resolve a Service named `db-service` in the same namespace?
By querying the hostname `db-service`. CoreDNS resolves this automatically to the Service's ClusterIP.

#### 67. How does a Pod in namespace `development` resolve a Service named `db-service` in namespace `production`?
By querying the Fully Qualified Domain Name (FQDN):
`db-service.production.svc.cluster.local`.

#### 68. What is the endpoint controller?
A controller that continuously tracks Pod availability and populates the `Endpoints` resource associated with a Service.

#### 69. What is IPVS mode in Kube-proxy?
An alternative networking mode to `iptables` that uses IP Virtual Server (IPVS) inside the Linux kernel, offering better scalability and performance for large clusters.

#### 70. What is an egress rule in NetworkPolicy?
A policy rule defining what outbound traffic targets a Pod is permitted to connect to.

#### 71. What is an ingress rule in NetworkPolicy?
A policy rule defining what inbound source IPs or Pods are permitted to connect to a target Pod.

#### 72. Explain the term CNI chaining.
Running multiple CNI plugins together (e.g. using Flannel for basic network routing and Calico for NetworkPolicy enforcement).

#### 73. What is Calico?
A popular open-source CNI networking and network security plugin for Kubernetes.

#### 74. What is a NodePort Service?
A service type that exposes the application on a specific port on every node in the cluster, routing incoming traffic to backend Pods.

#### 75. Explain what Kube-proxy iptables mode does.
Kube-proxy writes redirection rules inside the host OS iptables tables so any packets sent to a Service's virtual IP are randomly redirected to a target Pod's IP.

---

## 💾 Section 4: Volumes, Configurations & Secrets (76–100+)

#### 76. What is a Volume in Kubernetes?
A directory accessible to containers in a Pod. Unlike container filesystems, a volume outlives individual container restarts.

#### 77. What is `emptyDir` volume?
An ephemeral volume created when a Pod is assigned to a node. It exists as long as the Pod runs on that node and is deleted when the Pod terminates.

#### 78. What is a PersistentVolume (PV)?
A piece of storage in the cluster that has been provisioned by an administrator or dynamically provisioned using Storage Classes. It has a lifecycle independent of any individual Pod.

#### 79. What is a PersistentVolumeClaim (PVC)?
A user request for storage. It is similar to a Pod; Pods consume node resources, while PVCs consume PV storage resources.

#### 80. Explain the role of StorageClass.
Allows administrators to define classes of storage (e.g., slow HDD vs fast SSD) and enables dynamic provisioning of Persistent Volumes automatically when a PVC is created.

#### 81. What is the difference between Static and Dynamic Volume Provisioning?
* **Static**: Cluster administrator manually creates PVs, and PVCs bind to them if they match.
* **Dynamic**: When a PVC requests a StorageClass, the class automatically provisions the storage in the cloud (e.g., AWS EBS) and creates the matching PV, eliminating manual setup.

#### 82. Explain the PV Access Modes.
- **ReadWriteOnce (RWO)**: Mounted as read-write by a single node.
- **ReadOnlyMany (ROX)**: Mounted as read-only by many nodes.
- **ReadWriteMany (RWM)**: Mounted as read-write by many nodes (requires NFS/EFS storage).

#### 83. What is a ConfigMap?
An API object used to store non-confidential data in key-value pairs, allowing you to decouple environment configurations from container images.

#### 84. What is a Secret?
An API object used to store sensitive data (like passwords, keys, tokens) in base64 encoded format, protecting it from plain-text exposure in configuration files.

#### 85. Are Kubernetes Secrets encrypted by default?
No. By default, Secrets are only **base64 encoded**, not encrypted. Anyone with access to the YAML can decode them. To secure them, you must enable encryption-at-rest in the cluster or integrate external vaults.

#### 86. How can you inject ConfigMaps and Secrets into a container?
- As environment variables inside the PodSpec.
- As files mounted inside a volume on the container's filesystem.

#### 87. What happens if a mounted ConfigMap file is updated?
Kubernetes automatically updates the file mounted inside the container volume after a short delay (without restarting the container). Note: If ConfigMap was injected as environment variables, updates require a Pod restart.

#### 88. What is Helm?
Helm is the package manager for Kubernetes. It automates the creation, packaging, configuration, and deployment of Kubernetes applications using Charts.

#### 89. What is a Helm Chart?
A collection of files inside a directory that describe a related set of Kubernetes resources, parameterized using templates and config values.

#### 90. Explain `values.yaml` in Helm.
The file containing the default configuration parameters (variables) for a Helm chart. Users can override these parameters during installation.

#### 91. How do you view all installed Helm releases in a namespace?
Run `helm list`.

#### 92. What is Role-Based Access Control (RBAC)?
A security mechanism that regulates access to Kubernetes API resources based on the roles of individual users or service accounts.

#### 93. What is the difference between a Role and a ClusterRole?
* **Role**: Defines permissions (rules) to access resources within a specific namespace.
* **ClusterRole**: Defines permissions at the cluster-wide level (non-namespaced resources like Nodes, or resources across all namespaces).

#### 94. What is the difference between a RoleBinding and a ClusterRoleBinding?
* **RoleBinding**: Grants the permissions defined in a Role to a user or group within a specific namespace.
* **ClusterRoleBinding**: Grants the permissions defined in a ClusterRole to a user or group cluster-wide.

#### 95. What is a ServiceAccount?
An identity created by Kubernetes to authenticate and authorize internal processes and Pods to make requests to the API Server.

#### 96. What is `kube-root-ca.crt`?
A certificate authority file mounted automatically inside every container to allow applications to verify their connection to the API Server.

#### 97. Explain the PV Reclaim Policies.
- **Retain**: When PVC is deleted, the PV remains but is marked as released, preserving data for manual cleanup.
- **Delete**: When PVC is deleted, the backing storage volume in the cloud is deleted automatically.
- **Recycle**: Scrubs the volume (`rm -rf`) to make it available for new PVCs (deprecated).

#### 98. How do you list all API resources supported by the cluster?
Run `kubectl api-resources`.

#### 99. Explain what a tainted node does.
A node with a taint prevents any Pods that do not tolerate that taint from scheduling on it.

#### 100. How do you check etcd health?
Run etcdctl command checks:
```bash
etcdctl endpoint health
```
#### 101. What does `helm rollback` do?
Rolls back a release to a previous release history version.
