# ☸️ Module 09: Kubernetes (1-Year Mastery)

---

## 1. Concept Explanation
Kubernetes (K8s) is an open-source container orchestration engine. It automates container deployment, scaling, load balancing, health monitoring, and network routing, organizing containers into logical units called Pods.

---

## 2. Architecture
Kubernetes uses a Control Plane (Master) and Worker Node architecture:

```
+-------------------------------------------------------------+
|                        Control Plane                        |
|  [API Server] <---> [etcd] (State DB)                       |
|   |         |                                               |
|   v         v                                               |
| [Sched]   [Controller Mgr]                                  |
+----+--------------------------------------------------------+
     |
     | Communicates over network (TLS)
     v
+----+--------------------------------------------------------+
|                         Worker Node                         |
|  [kubelet] (Agent) <---> [Container Runtime] (Docker)       |
|   |                                                         |
|   v                                                         |
|  [kube-proxy] (Routing)                                     |
+-------------------------------------------------------------+
```

---

## 3. Hands-on Practical
### Key Commands
```bash
kubectl get pods -A             # Get pods in all namespaces
kubectl describe pod <name>     # Output detailed event log of pod
kubectl logs <name> --previous  # Read stdout of crashed container instance
kubectl exec -it <name> -- sh   # Execute interactive shell in container
kubectl apply -f manifest.yaml  # Apply configuration resource
```

---

## 4. Production Scenario
### Incident: "Pod stays in `CrashLoopBackOff` state."
* **Investigation & Resolution:**
  1. Check events log: `kubectl describe pod <pod_name>`. Look for OOMKilled events or failed probes.
  2. If OOMKilled, increase container resource memory limits in the deployment yaml.
  3. View container output logs: `kubectl logs <pod_name> --previous`. Check for startup stack traces (e.g. missing configurations, DB connection timeouts).
  4. Fix configuration env values, verify Database connections, and re-apply deployment manifest.

---

## 5. Interview Preparation
### Q1: Difference between Deployment and StatefulSet?
* **Deployment:** Manages stateless pods. Pods are interchangeable and get random, dynamic hostnames and IP addresses. Ideal for frontend web applications.
* **StatefulSet:** Manages stateful pods. Pods are assigned stable, persistent unique identifiers (e.g. `db-0`, `db-1`) and persistent volume connections that match. Ideal for databases and cluster services.

### Q2: What is Ingress?
* Ingress is an API object managing external routing access to services inside the cluster, typically handling HTTPS termination, path routing, and host header routing rules via an Ingress Controller (like Nginx Ingress).

---

## 6. Resume Preparation
* **Resume Point:** "Orchestrated scalable microservice deployments on Kubernetes, implementing custom resource limits, readiness probes, and NodePort services."
* **Project Idea:** Deploy a 3-replica web application with ConfigMaps, Secret mounts, and persistent database mappings inside Kubernetes.

---

## 7. Common Mistakes
* **No Resource Limits:** Not configuring memory/CPU limits in containers. If a container suffers a memory leak, it can consume all node RAM, crashing neighboring pods.
* **Using `latest` image tags:** Pulling images tagged with `latest` can lead to unpredictable deployments if the image registry tag updates. Always use explicit tags.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Monitor cluster metrics (nodes CPU/RAM, pod status) using Prometheus and Grafana.
* **Security:** Enforce role-based access control (RBAC) to limit namespace authorizations.
* **Scalability & HA:** Configure Horizontal Pod Autoscalers (HPA) to scale pods based on CPU utilization dynamically.

---

## 9. Mini Project: Simple Deployment Setup
Create and deploy a manifest:
`deployment.yaml`
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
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
          resources:
            limits:
              cpu: "500m"
              memory: "256Mi"
            requests:
              cpu: "250m"
              memory: "128Mi"
```
Run command: `kubectl apply -f deployment.yaml`.

---

## 10. Cheat Sheet
* `kubelet`: Node agent checking if containers run inside pods.
* `etcd`: Distributed key-value database storing cluster configuration state.
* `kube-proxy`: Directs virtual network routing rules across worker nodes.
