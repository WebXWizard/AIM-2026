# DevOps Master Curriculum: Module 06 - Kubernetes

This module provides a production-grade, deep-dive guide to Kubernetes and Container Orchestration for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Kubernetes (K8s) is an open-source container orchestration platform designed to automate the deployment, scaling, management, and networking of containerized applications at scale.

### Why is it used?
While Docker handles individual containers on a single host, running thousands of microservices across a cluster of virtual machines requires orchestration. K8s monitors host VMs, schedules containers onto the most efficient nodes, handles DNS routing, performs health check restarts, and scales workloads automatically based on user traffic.

### What problem does it solve?
1. **Manual Deployments**: Automates rollouts and rollbacks without downtime.
2. **Resource Bin-Packing**: Evaluates CPU/RAM requirements and schedules containers dynamically to maximize host VM utilization.
3. **High Availability**: If a host node dies, K8s automatically reschedules its containers onto healthy nodes.

### Real-World Analogy
Think of Kubernetes as a massive hotel management system. 
* The **Containers** are the guests.
* The **Host Nodes (VMs)** are the rooms.
* The **Kubernetes Control Plane** is the hotel front desk manager.
* The **Kubelet** is the room service staff checking if guests are comfortable.
If a room experiences a plumbing failure (node crash), the front desk manager immediately shifts the guests (reschedules the containers) to a healthy room in another wing of the hotel.

### Basic Architecture

```text
                  ┌───────────────────────────────┐
                  │         CONTROL PLANE         │
                  │   ┌──────────────┐            │
   [ CLI client ] │   │  API Server  │            │
  (kubectl apply) │   └──────┬───────┘            │
        │         │          │                    │
        ▼         │   ┌──────▼───────┐ ┌───────┐  │
    (REST API) ───┼──►│  Scheduler   │ │ etcd  │  │
                  │   └──────┬───────┘ └───────┘  │
                  │   ┌──────▼───────┐            │
                  │   │ Controller   │            │
                  │   │   Manager    │            │
                  │   └──────────────┘            │
                  └──────────┬────────────────────┘
                             │ (Node state checks)
        ┌────────────────────┴────────────────────┐
        ▼ (worker node)                           ▼ (worker node)
  ┌─────────────────────────┐               ┌─────────────────────────┐
  │  Kubelet  ◄──► Kube-    │               │  Kubelet  ◄──► Kube-    │
  │               Proxy     │               │               Proxy     │
  │    │            │       │               │    │            │       │
  │    ▼            ▼       │               │    ▼            ▼       │
  │ [ Pod ]     [ iptables ]│               │ [ Pod ]     [ iptables ]│
  └─────────────────────────┘               └─────────────────────────┘
```

---

## 2. Internal Working

### Control Plane Components (Master)
* **kube-apiserver**: The gateway for all REST requests (commands). It is the only component that writes state changes directly to etcd.
* **etcd**: A distributed, consistent key-value store that serves as Kubernetes' source of truth for all cluster configuration and state metadata.
* **kube-scheduler**: Watches for newly created Pods that have no assigned node, checks node resource availabilities, and assigns (binds) the Pod to a worker node.
* **kube-controller-manager**: Runs background controller loops (e.g. Node Controller, Deployment Controller) that monitor the cluster state and drive changes to match the desired state.

### Worker Node Components
* **kubelet**: An agent running on each node that ensures containers described in PodSpecs are running and healthy.
* **kube-proxy**: A network proxy that runs on each node, managing host network rules (iptables or IPVS) to forward traffic destined for Services to the correct backend Pods.
* **Container Runtime (CRI)**: The software (e.g. containerd) that downloads images and executes container processes.

### Pod Lifecycle
1. **Pending**: Pod resource description accepted by K8s; scheduler searching for a node.
2. **Running**: Pod is bound to a node; containers created.
3. **Succeeded**: Pod completed tasks successfully (Job exit code 0).
4. **Failed**: Container crashed or terminated with error codes (exit code non-zero).
5. **CrashLoopBackOff**: Container crashes repeatedly; Kubelet applies exponential back-off delays before subsequent restarts.

---

## 3. Production Usage

### Enterprise Workloads
* **Deployments**: Standard stateless applications (web APIs, frontends) that scale up/down easily.
* **StatefulSets**: Applications requiring stable network identities and persistent storage (e.g. Databases, Elasticsearch).
* **DaemonSets**: Runs a single copy of a Pod on every node in the cluster (e.g. Prometheus Node Exporters, Fluentd log collectors).

### Service Mesh & Ingress Controllers
In production, external users access applications via an **Ingress Controller** (like Nginx Ingress or Traefik) which terminates SSL and routes HTTP routes to internal K8s Service interfaces:

```text
  [ Public Internet ] ➔ [ AWS Load Balancer ] ➔ [ Ingress Controller ] ➔ [ Cluster Service ] ➔ [ Pods ]
```

---

## 4. Hands-On Labs

### Beginner Lab: Deploying a Stateless Application
Create a deployment and expose it via a service.

1. Create deployment manifest `web-deploy.yaml`:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: nginx-web
     labels:
       app: web
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         containers:
         - name: nginx
           image: nginx:alpine
           ports:
           - containerPort: 80
   ```
2. Apply the deployment:
   ```bash
   kubectl apply -f web-deploy.yaml
   ```
3. Expose the pods via a service:
   ```yaml
   # web-svc.yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: nginx-service
   spec:
     selector:
       app: web
     ports:
       - protocol: TCP
         port: 80
         targetPort: 80
     type: ClusterIP
   ```
   Apply: `kubectl apply -f web-svc.yaml`

### Intermediate Lab: ConfigMaps, Secrets & Storage
Mount configurations and persistent storage to a Pod.

Create database setup manifest `db-pv.yaml`:
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: db-claim
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pg-db
spec:
  replicas: 1
  selector:
    matchLabels:
      app: database
  template:
    metadata:
      labels:
        app: database
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        env:
        - name: POSTGRES_PASSWORD
          value: "securepass"
        volumeMounts:
        - mountPath: /var/lib/postgresql/data
          name: db-data
      volumes:
      - name: db-data
        persistentVolumeClaim:
          claimName: db-claim
```
Apply the manifests:
```bash
kubectl apply -f db-pv.yaml
```

### Advanced Lab: Resource Allocations & Probes
Configure CPU/RAM boundaries and lifecycle validation hooks.

Create `prod-app.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prod-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: prod-api
  template:
    metadata:
      labels:
        app: prod-api
    spec:
      containers:
      - name: api
        image: nginx:alpine
        resources:
          requests:
            memory: "64Mi"
            cpu: "100m"
          limits:
            memory: "128Mi"
            cpu: "200m"
        readinessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 10
        livenessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 15
          periodSeconds: 20
```
Apply and verify status:
```bash
kubectl apply -f prod-app.yaml
kubectl get pods --watch
```

---

## 5. DevOps Perspective

* **CI/CD Integrations**: Pipelines compile code and trigger rolling updates: `kubectl set image deployment/prod-api api=registry.com/api:sha123`.
* **GitOps Continuous Delivery**: Tools like **ArgoCD** listen to your Git configuration repository and apply YAML manifests automatically to keep Kubernetes synchronized.
* **Terraform Provisions**: Used to create Kubernetes clusters (AWS EKS, GCP GKE), configure namespaces, and bootstrap workloads using Helm providers.

---

## 6. Troubleshooting

### Real-World Incident: Pod stuck in CrashLoopBackOff
* **Symptom**: Pod fails to reach the Running state. Status displays `CrashLoopBackOff`.
* **Root Cause**: The application process inside the container returned a non-zero exit status code on boot (due to missing database connection parameters, syntax errors in configurations, or permission faults).
* **Recovery & Debugging Steps**:
  1. Print the container standard logs:
     ```bash
     kubectl logs <pod-name>
     # If multiple containers run in the pod:
     kubectl logs <pod-name> -c <container-name>
     ```
  2. Inspect system event parameters:
     ```bash
     kubectl describe pod <pod-name>
     ```
  3. Validate database dependencies are reachable, configuration values are mapped, and run commands contain correct entrypoint parameters.

### Triage Commands Cheat Sheet
* `kubectl get pods -A -o wide`: List all pods in the cluster across all namespaces with node mapping information.
* `kubectl describe node <node-name>`: Check host node resources, memory pressures, and scheduled Pod lists.
* `kubectl exec -it <pod-name> -- sh`: Start an interactive shell inside a running pod.

---

## 7. Best Practices

* **Always Define Resources**: Deploy containers with explicitly configured requests and limits to prevent memory starvation crash loops.
* **Probes Integration**: Configure both Liveness and Readiness probes to guarantee bad builds do not receive traffic during updates.
* **Network Policies**: By default, K8s networking is open. Define NetworkPolicies to restrict internal pod-to-pod communications (e.g. only web pods can talk to db pods).

---

## 8. Security

### Secrets Encryption
Store sensitive configuration values in `Secret` objects. For production security, enable KMS envelope encryption for etcd secrets storage so database passwords are not stored in plain text.

### Role-Based Access Control (RBAC)
Do not use admin roles for general tasks. Enforce least privilege using `Roles` and `RoleBindings` targeted at specific namespaces.

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is a Pod in Kubernetes?**
   - *Answer*: The smallest deployable unit in Kubernetes, wrapping one or more tightly coupled containers sharing network interfaces and storage volumes.

2. **What is the difference between a Pod and a Container?**
   - *Answer*: A container is a single execution process. A Pod is a Kubernetes abstraction that manages host allocations, network namespaces, and lifecycle wrappers for containers.

3. **What is the difference between ReplicaSet and Deployment?**
   - *Answer*: A ReplicaSet manages container scaling (recreating pods to maintain the desired count). A Deployment is a higher-level controller that manages ReplicaSet updates, enabling rolling rollouts and rollbacks.

4. **What is a Service in Kubernetes?**
   - *Answer*: An abstraction that defines a logical set of Pods and a policy to access them, providing a stable IP address and DNS name.

5. **What does kubelet do?**
   - *Answer*: The node agent that ensures containers described in PodSpecs are running and healthy on the host machine.

6. **What is the default port of the Kubernetes API Server?**
   - *Answer*: Port 6443.

7. **How do you view log streams from a pod?**
   - *Answer*: Run `kubectl logs <pod-name>`.

8. **What does `kubectl apply -f manifest.yaml` do?**
   - *Answer*: Instructs the API server to create or update resource states described in the manifest file.

9. **What is a Namespace?**
   - *Answer*: A virtual cluster partition used to segment resources (e.g. Dev, Staging, Prod) inside the same physical Kubernetes cluster.

10. **What is etcd?**
    - *Answer*: A highly available, distributed key-value store used to hold all cluster configuration data and state metadata.

### Intermediate Questions (10)

11. **Explain the difference between ClusterIP, NodePort, and LoadBalancer service types.**
    - *Answer*:
      * `ClusterIP` (default): Exposes the service on a private IP internal to the cluster.
      * `NodePort`: Exposes the service on a static port on each node's IP (range 30000-32767).
      * `LoadBalancer`: Creates an external load balancer in the cloud provider, routing traffic to the internal NodePort.

12. **What is a Liveness Probe vs. a Readiness Probe?**
    - *Answer*:
      * Liveness Probe: Checks if the container needs to be restarted. If it fails, the kubelet kills and restarts the container.
      * Readiness Probe: Checks if the container is ready to receive network traffic. If it fails, the service endpoints controller removes the Pod's IP from the service list.

13. **How does rolling update strategy work in deployments?**
    - *Answer*: It replaces old Pods with new ones gradually, ensuring zero downtime. You configure parameters like `maxSurge` (how many extra pods can be created) and `maxUnavailable` (how many pods can be offline during update).

14. **What is a PersistentVolume (PV) vs. a PersistentVolumeClaim (PVC)?**
    - *Answer*: A PV is a storage resource provisioned by cluster administrators (or dynamic storage classes). A PVC is a request for storage by a developer, which binds to a matching PV.

15. **Explain the purpose of DaemonSets.**
    - *Answer*: A controller that ensures a copy of a specific Pod runs on all (or selected) nodes. Used for background system services (monitoring exporters, log collectors).

16. **How does K8s resolve internal service DNS queries?**
    - *Answer*: Using CoreDNS. A query for service `my-svc` in namespace `dev` resolves to `my-svc.dev.svc.cluster.local`.

17. **What is a Headless Service?**
    - *Answer*: A service with `clusterIP: None`. Instead of returning a single virtual IP, CoreDNS returns the list of direct Pod IP addresses, commonly used in stateful cluster setups like databases.

18. **Explain the difference between Resource Requests and Resource Limits.**
    - *Answer*:
      * Requests: The minimum CPU/RAM guaranteed to the container (used by scheduler to assign nodes).
      * Limits: The maximum CPU/RAM resource cap a container is allowed to consume.

19. **What is kube-proxy, and what routing modes does it support?**
    - *Answer*: The network routing agent running on nodes. It supports `userspace`, `iptables`, and `IPVS` (IP Virtual Server) routing modes.

20. **What is an Ingress Resource?**
    - *Answer*: An API object that manages external access to services, typically HTTP/HTTPS traffic. It supports path routing, host routing, and SSL termination.

### Advanced Questions (21-30)

21. **Explain the Kubernetes API Server request workflow.**
    - *Answer*: A request is sent to the API Server ➔ Authenticated (token/certificates) ➔ Authorized (RBAC validation) ➔ Admission Controllers execute changes ➔ Resource schema validated ➔ Written to etcd database ➔ Controller loops trigger scheduler actions.

22. **What is the difference between etcd and traditional databases in terms of consistency?**
    - *Answer*: etcd uses the Raft consensus algorithm, prioritizing consistency and partition tolerance (CP in CAP theorem) to guarantee all cluster actions resolve to a single state.

23. **How do Admission Controllers work?**
    - *Answer*: Intercept requests to the API server after authentication and authorization but before object persistence to etcd. They can mutate (modify) requests (Mutating Admission Webhooks) or validate them (Validating Admission Webhooks).

24. **Explain how Pod Anti-Affinity is used in production.**
    - *Answer*: A scheduling configuration telling the scheduler not to place replica pods of the same application on the same host or availability zone, ensuring high availability in case of node failures.

25. **What is an Orphan Pod?**
    - *Answer*: A Pod created manually without a controller (like Deployment or ReplicaSet). If it crashes or the node dies, it is not rescheduled or recovered.

26. **Explain the difference between Kube-Scheduler filter and score phases.**
    - *Answer*:
      * Filter: Checks node constraints (e.g. requests matching available CPU/RAM, taints/tolerations).
      * Score: Ranks the nodes that passed the filter phase to find the best match.

27. **What is a Taint and a Toleration?**
    - *Answer*:
      * Taint: Applied to a node to repel pods (e.g. `node.kubernetes.io/unschedulable`).
      * Toleration: Applied to a pod, allowing it to schedule on a node with matching taints.

28. **How does K8s handle OOM (Out of Memory) priorities?**
    - *Answer*: When a node runs out of RAM, it evicts pods based on their Quality of Service (QoS) classes: `BestEffort` (no requests/limits) is evicted first, followed by `Burstable` (requests < limits), and `Guaranteed` (requests == limits) is evicted last.

29. **What is the purpose of an Init Container?**
    - *Answer*: A container that runs and completes before application containers start, commonly used to wait for dependent services (like databases) to become ready.

30. **Explain how Horizontal Pod Autoscaler (HPA) functions.**
    - *Answer*: A controller that queries resource metrics (via Metrics Server) and adjusts the number of replica Pods dynamically to maintain targets.

### Scenario-Based Questions (31-40)

31. **A pod is stuck in Pending status. How do you troubleshoot?**
    - *Answer*: The scheduler cannot find a node that satisfies the Pod's requirements.
    - *Fix*: Run `kubectl describe pod <pod-name>`. Check for insufficient CPU/RAM on nodes, node selector mismatches, or taints/tolerations blocks.

32. **A deployment rollout succeeded but user traffic is getting 503 errors. Why?**
    - *Answer*: The containers booted successfully, but the application crashed internally under initial traffic, or readiness probes are failing.
    - *Fix*: Run `kubectl describe deployment` to check status updates. Inspect pod logs to verify application startup.

33. **Your stateful pod loses data every time the container restarts. Why?**
    - *Answer*: The pod is using an `emptyDir` volume or local ephemeral storage instead of persistent storage.
    - *Fix*: Bind the deployment to a PersistentVolumeClaim (PVC).

34. **You updated a ConfigMap, but the configuration changes are not reflected in your Pod. Why?**
    - *Answer*: The ConfigMap is mounted as an environment variable (which requires a pod restart to update) or the file replication propagation lag hasn't caught up.

35. **Your node is marked as NotReady. How do you recover?**
    - *Answer*: The kubelet on the node failed to report status to the API server due to host network issues or CPU/RAM exhaustion.
    - *Fix*: SSH into the node, check system resources, and restart the kubelet daemon: `sudo systemctl restart kubelet`.

36. **How do you migrate running pods to other nodes before shutting down a VM for maintenance?**
    - *Answer*: Drain the node:
      `kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data`

37. **A pod has status ImagePullBackOff. How do you diagnose?**
    - *Answer*: Kubelet cannot download the container image due to incorrect image name, tag, or missing private registry credentials.
    - *Fix*: Validate image paths and ensure a secret is bound to the `imagePullSecrets` configuration.

38. **A cluster database has high write latency. How do you inspect storage metrics?**
    - *Answer*: Validate the storage class performance configurations.
    - *Fix*: Use `kubectl top pods` to check database resource usage. Upgrade storage volume IOPS settings.

39. **Your container fails to download files from an external API, but other pods are healthy. Why?**
    - *Answer*: A NetworkPolicy is blocking outbound (egress) traffic from the pod's namespace.

40. **How do you temporarily stop a deployment from executing updates?**
    - *Answer*: Pause the deployment:
      `kubectl rollout pause deployment/my-deployment`

### Real Production Questions (41-50)

41. **How do you back up a Kubernetes cluster configuration?**
    - *Answer*: Take snapshots of the etcd database using the `etcdctl` utility.

42. **What is a dynamic storage class?**
    - *Answer*: A Kubernetes configuration that provisions physical storage volumes (like AWS EBS or GCP Persistent Disks) automatically when a PVC is created.

43. **How do you restrict pod scaling to specific hosts (like SSD-only nodes)?**
    - *Answer*: Label the nodes and configure a `nodeSelector` in the PodSpec:
      ```yaml
      nodeSelector:
        disktype: ssd
      ```

44. **What is the difference between Kube-Proxy IPVS and Iptables modes?**
    - *Answer*: Iptables executes sequential checks ($O(n)$ complexity), slowing down in large clusters. IPVS uses hash tables ($O(1)$ complexity), supporting high-load service routing.

45. **How do you inject secrets safely into a pod as files?**
    - *Answer*: Mount the secret as a volume:
      ```yaml
      volumeMounts:
      - name: secret-vol
        mountPath: "/etc/secrets"
        readOnly: true
      ```

46. **What is the Kubernetes controller manager loop rate?**
    - *Answer*: By default, controllers evaluate cluster state every 30 seconds.

47. **How do you scale a deployment to 5 replicas dynamically?**
    - *Answer*: Run: `kubectl scale deployment/my-deploy --replicas=5`.

48. **What is a Service Account?**
    - *Answer*: An identity created inside Kubernetes that allows Pod processes to authenticate and communicate with the API Server.

49. **How do you view API server events in real-time?**
    - *Answer*: Run `kubectl get events -w`.

50. **What does the command `kubectl explain pod.spec` do?**
    - *Answer*: Prints documentation and fields specification for the Pod Spec object schema directly in the terminal.

---

## 10. Real-World Scenarios

### Playbook: Node Memory Pressure Evictions
When nodes run out of memory:
1. Identify affected nodes: `kubectl get nodes`.
2. Inspect pod QoS profiles: `kubectl get pods -A -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass`.
3. Clear low-priority best-effort workloads to free up host RAM.

---

## 11. Mini Projects

### Project: High-Availability Microservices Setup
Deploy a containerized application behind an Nginx Ingress Controller with custom scaling metrics.

Create `ingress.yaml`:
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: app.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: nginx-service
            port:
              number: 80
```

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `kubectl get endpoints`: View service-to-pod mappings.
* `kubectl cordon <node>`: Mark node as unschedulable.

---

## 13. Documentation & Resources
* [Kubernetes Documentation Portal](https://kubernetes.io/docs/)
* Recommended Book: *Kubernetes Up & Running* by Kelsey Hightower.

---

## 14. Interviewer Mindset
* **Red Flags**: Deploying database workloads as standard stateless Deployments without PVCs, using ClusterIP to route public internet traffic, or lack of RBAC permission scopes.

---

## 15. Resume Perspective
* **ATS Keywords**: Kubernetes, K8s, EKS, Control Plane, Pods, Services, ConfigMaps, Secrets, PVC, DaemonSets, Helm, RBAC.
* **Resume Bullet Points**:
  - *"Migrated applications to AWS EKS container clusters, establishing auto-scaling rules and network policies, increasing platform reliability to 99.9%."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Creating deployment manifests, checking logs, and basic kubectl operations.
* **Junior DevOps (1 Year)**: Deploying StatefulSets, managing ingress routing paths, debugging crash-looping containers, and configuring resource limits.

---

## 17. Final Assessment

### 25 MCQs
1. **Which component stores the state of the Kubernetes cluster?**
   - A) kube-apiserver
   - B) etcd
   - C) kube-scheduler
   - D) kubelet
   - *Answer*: B (etcd)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a deployment manifest for a backend API container. Add a ConfigMap environment injection, configure requests and limits, implement liveness and readiness probes, expose it via a ClusterIP service, and configure an ingress resource routing subdomain `api.internal.local` to the service.
