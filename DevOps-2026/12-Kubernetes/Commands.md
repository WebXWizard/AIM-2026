# 💻 Kubernetes Commands & Manifest Configurations

This document details Kubernetes system directory structures under `/etc/kubernetes/`, explains deployment manifests line-by-line, and covers cluster administration using the `kubectl` CLI.

---

## 1. Directory Structure: `/etc/kubernetes/`

On production nodes bootstrapped using `kubeadm`, Kubernetes stores configurations, keys, and certificates under `/etc/kubernetes/`:

```text
/etc/kubernetes/ (Kubernetes System Configuration Home)
├── admin.conf            -> Cluster administrator config (contains auth keys, API endpoints)
├── kubelet.conf          -> Kubelet agent configuration settings
├── manifests/            -> Static Pod manifest directory (API Server, Scheduler run here)
│   ├── kube-apiserver.yaml
│   ├── kube-scheduler.yaml
│   └── etcd.yaml
└── pki/                  -> Public Key Infrastructure folder housing SSL certificates
    ├── ca.crt            -> Cluster Certificate Authority certificate
    ├── apiserver.crt     -> API Server TLS certificate
    └── etcd/             -> Database certificates subfolder
```

---

## 2. Configuration Files Explained: Production Deployment Manifest (`deployment.yaml`)

This YAML configuration defines a Deployment resource to manage three replica pods of an Nginx application.

```yaml
apiVersion: apps/v1
# Line Explanation: Specifies the API group version for Deployments (apps/v1).

kind: Deployment
# Line Explanation: Declares that the resource type is a Deployment, which manages replicasets and rollouts.

metadata:
  name: nginx-webserver
  namespace: default
  labels:
    app: production-web
# Line Explanation: Sets the resource name, target namespace, and metadata labels to categorize the Deployment.

spec:
  replicas: 3
  # Line Explanation: Declares the desired state count. Kubernetes will ensure exactly 3 pods run in the cluster.

  selector:
    matchLabels:
      app: web-pod
  # Line Explanation: Dictates how the Deployment locates which Pods to manage. Matches labels defined on the Pod template.

  template:
    metadata:
      labels:
        app: web-pod
    # Line Explanation: The Pod blueprint definition. The labels here must match the selector definition above.

    spec:
      containers:
        - name: nginx-container
          image: nginx:1.25-alpine
          # Line Explanation: The image tag to pull from the registry to run inside the pod.

          ports:
            - containerPort: 80
          # Line Explanation: Declares the port that the application process is listening on inside the container.

          resources:
            requests:
              memory: "64Mi"
              cpu: "100m"
            limits:
              memory: "128Mi"
              cpu: "200m"
          # Line Explanation: Resource controls. "Requests" reserve host capacities on scheduling; "Limits" cap runtime usage (cgroups).
```

---

## 3. Command Reference Guide: `kubectl` CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Resource Discovery & Diagnostics

#### 1. `kubectl get` (List Cluster Resources)
* **Syntax**: `kubectl get <resource_type> [options]`
* **Common Options**:
  * `-n <namespace>`: Specify target namespace.
  * `-o wide`: Display extended metadata details (like host Node name and Pod IP).
  * `-o yaml`: Output the resource definition in YAML format.
* **Command Example**:
  ```bash
  kubectl get pods -n production -o wide
  ```
* **Output**:
  ```text
  NAME               READY   STATUS    RESTARTS   AGE   IP           NODE
  webserver-7a8b-c   1/1     Running   0          5m    10.244.1.5   worker-node-02
  ```
* **Production Use Case**: Checking if pods are running and identifying which host VM they are scheduled on.

#### 2. `kubectl describe` (Inspect Detailed Resource State)
* **Syntax**: `kubectl describe <resource> <name> [options]`
* **Command Example**:
  ```bash
  kubectl describe pod nginx-webserver-7a8b-c
  ```
* **Production Use Case**: Auditing cluster events (pulling images, mounting volumes, container start status) to diagnose pod crash loops.

---

### B. Troubleshooting & Port Forwarding

#### 3. `kubectl logs` (Stream Container Outputs)
* **Syntax**: `kubectl logs <pod_name> [options]`
* **Common Options**:
  * `-f`: Stream logs in real-time (follow).
  * `-c <container>`: Specify target container name (required in multi-container pods).
* **Command Example**:
  ```bash
  kubectl logs -f nginx-webserver-7a8b-c -c nginx-container
  ```
* **Production Use Case**: Auditing application error logs to debug runtime code exceptions.

#### 4. `kubectl port-forward` (Establish Local Tunnel Sockets)
* **Syntax**: `kubectl port-forward <pod_or_service> <local_port>:<target_port> [options]`
* **Command Example**:
  ```bash
  kubectl port-forward svc/nginx-service 8080:80
  ```
* **Production Use Case**: Tunneling local developer ports securely to a private cluster database or service for quick debugging runs without exposing public ingress.
