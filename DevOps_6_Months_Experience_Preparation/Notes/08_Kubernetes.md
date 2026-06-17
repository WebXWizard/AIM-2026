# ☸️ Module 08: Kubernetes (Basic to Intermediate)

---

## 1. Concept
Kubernetes (K8s) is an open-source container orchestration engine designed for automating the deployment, scaling, load balancing, health monitoring, and lifecycle management of containerized workloads. It groups containers into logical units (Pods) to run microservices at scale.

---

## 2. Why Companies Use It
* **Automated Scaling:** Scales application container instances up or down automatically based on CPU and memory metrics.
* **Self-Healing:** Monitors container health. If a container crashes, Kubernetes automatically restarts it; if a node dies, it relocates those containers to a healthy node.
* **Load Balancing:** Automatically distributes incoming web traffic across replica containers.
* **GitOps Alignment:** Infrastructure and application states are defined in declarative YAML manifests, facilitating deployment directly from Git.

---

## 3. Real-world Examples
* **Microservices Hosting:** Running an application cluster consisting of a front-end UI, backend authentication APIs, and notification engines, scaling replicas dynamically as user load grows.
* **Zero-Downtime Releases:** Rolling out application updates step-by-step to pods without downtime (Rolling Update deployments).

---

## 4. Key Commands & Components
### Core Components
* **Pod:** The smallest deployable object in Kubernetes. It groups one or more containers (e.g. app container and sidecar logging container) sharing network IP, storage volumes, and ports.
* **Deployment:** Defines the declarative configuration for Pods and ReplicaSets, managing rollout updates and scaling.
* **Service:** Exposes a set of Pods as a network service (ClusterIP, NodePort, LoadBalancer).
* **ConfigMap / Secret:** Key-value stores to inject environment configurations and sensitive passwords into pods without hardcoding them in images.

### Kubectl CLI Commands
* `kubectl get pods`: List all active pods in the active namespace.
* `kubectl describe pod <pod_name>`: Show low-level metadata, event logs, and status details of a specific pod.
* `kubectl logs <pod_name>`: View log output of a pod container.
* `kubectl exec -it <pod_name> -- sh`: Open interactive shell inside a pod container.
* `kubectl apply -f manifest.yaml`: Apply a configuration change to the cluster.

---

## 5. Common Interview Questions
### Q1: What is the difference between a Pod and a Container?
* A **Container** is an isolated image instance (created by Docker) running a single process.
* A **Pod** is a Kubernetes wrapper that contains one or more containers. Containers inside a Pod share the same network namespace (IP address, port range), IPC namespace, and storage volumes.

### Q2: What is the difference between a Deployment and a Pod?
* A **Pod** is a single instance of a running workload. If it dies, it is not recreated automatically.
* A **Deployment** is a controller that manages Pods. It defines the desired state (e.g., "run 3 replicas of the frontend pod"). If a pod fails, the Deployment controller detects the drift and creates a new one to maintain the target count.

### Q3: Explain Service Types in Kubernetes.
* **ClusterIP (Default):** Exposes the Service on a cluster-internal IP. Only accessible from inside the cluster.
* **NodePort:** Exposes the Service on each Node's IP at a static port (usually range 30000-32767). Accessible externally at `<NodeIP>:<NodePort>`.
* **LoadBalancer:** Provisions an external Load Balancer in the cloud (e.g. AWS ELB), routing public traffic to your NodePort.

### Q4: ConfigMap vs Secret?
* **ConfigMap:** Stores non-sensitive configuration data in key-value pairs (e.g. environment labels, config files).
* **Secret:** Stores sensitive data (e.g., API keys, passwords, database credentials) encoded in Base64. (Note: Base64 is only encoding, not encryption; K8s Secrets should be secured using encryption-at-rest or integration with tools like HashiCorp Vault).

---

## 6. Scenario-based Questions
### Scenario 1: A Pod status is stuck in `CrashLoopBackOff`. How will you troubleshoot?
* **Reason:** The pod starts, but crashes immediately repeatedly.
1. **Fetch Event Log:** Run `kubectl describe pod <pod_name>`. Scroll to the bottom to view the "Events" section. Check for exit codes, OOM (Out Of Memory) kills, or failed health checks.
2. **View Logs:** Run `kubectl logs <pod_name> --previous`. Check for startup error stack traces (e.g. database connection failures, missing config files).
3. **Validate Configs:** Verify that env keys, ConfigMaps, and Secrets referenced by the pod are active in the namespace.

### Scenario 2: Deployment failed after an update. How do you roll back?
1. **Check Status:** Run `kubectl rollout status deployment/<deployment_name>`.
2. **Check History:** Run `kubectl rollout history deployment/<deployment_name>` to see previous revision numbers.
3. **Execute Rollback:** Undo the last update:
   ```bash
   kubectl rollout undo deployment/<deployment_name>
   ```
   Or roll back to a specific revision:
   ```bash
   kubectl rollout undo deployment/<deployment_name> --to-revision=2
   ```

---

## 7. Troubleshooting Steps
1. **Image Pull Failures (`ImagePullBackOff`):** Verify image tag name spelling. If using private registries, ensure the pod has `imagePullSecrets` set.
2. **Pod in Pending State:** Run `kubectl describe pod <name>` to check for scheduling failures. Common causes include insufficient CPU/Memory resources on nodes or toleration issues.
3. **Service not receiving traffic:** Verify that service selectors (`selector: app: web`) match the labels on your target deployment pods.

---

## 8. Hands-on Project: Simple Nginx Deployment
Create and apply a Kubernetes configuration:
1. Create `app-deployment.yaml`:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: static-web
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
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: static-web-svc
   spec:
     type: NodePort
     selector:
       app: web
     ports:
       - port: 80
         targetPort: 80
         nodePort: 30080
   ```
2. Apply:
   ```bash
   kubectl apply -f app-deployment.yaml
   ```
3. Test connectivity locally:
   ```bash
   curl http://localhost:30080
   ```

---

## 9. Resume Points
* "Deployed scalable microservices on Kubernetes using Pod specifications, Deployment configs, and NodePort service resource mappings."
* "Managed external application configurations and application secrets using ConfigMaps and Secrets within Kubernetes namespaces."

---

## 10. Common Mistakes
* **Not configuring Pod Resource Limits:** Omitting CPU and Memory requests and limits. A single buggy container with a memory leak can consume all node RAM, crashing neighboring workloads.
* **Using `latest` image tags in production:** Using `latest` tags causes Kubernetes to pull different images on different nodes if the tag updates, leading to version discrepancies and erratic bugs. Always use specific tag versions (e.g. `1.2.3`).
