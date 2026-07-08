# Module 8: Kubernetes - 02: K8s Objects

This module covers Kubernetes objects, including Pod lifecycle states, Deployments controllers, Service network endpoints, Ingress routing, ConfigMaps, Secrets, and volume mappings.

---

## STEP 1: THEORY

### 1. What are Kubernetes Objects?
Kubernetes objects are persistent entities in the Kubernetes system that represent the state of your cluster. They are declared in YAML files:
- **Deployment**: Manages a set of identical Pods, handling scaling, updates, and rollbacks.
- **Service**: An abstract way to expose an application running on a set of Pods as a network service.
- **Ingress**: Manages external HTTP/S routing access to cluster services (acts as an application router).
- **ConfigMap & Secret**: Key-value configurations used to inject settings and sensitive passwords into containers.

### 2. Why Were They Created?
Before Kubernetes, managing updates meant logging into servers, stopping the old script, downloading the new release, and restarting. If something went wrong, rolling back was a nightmare. Exposing services across a dynamic cluster of server IPs required custom load-balancer scripting.

### 3. What Problem Do They Solve?
- **Deployments** execute rolling updates. If a new version crashes, the deployment automatically halts the rollout and rolls back to the previous version.
- **Services** provide a single, stable IP address and DNS name. Even if Pods are deleted and recreated with new IPs, the Service IP never changes.

### 4. Real-World Example
When Zomato deploys a new food order feature, Kubernetes spins up the new container instances one-by-one (rolling update) to ensure zero downtime for customers ordering food.

### 5. Interview Explanation
> *"Kubernetes objects are declared declaratively via YAML manifests. A Deployment manages Pod replica counts via an underlying ReplicaSet. We expose these transient Pods using Services (like ClusterIP or LoadBalancer) which map selectors to matching Pod labels. Configuration is decoupled from code using ConfigMaps for static variables and Secrets for base64 encoded parameters."*

---

## STEP 2: ARCHITECTURE

Here is the relationship flow from a Deployment controller down to active Pods and Services:

```text
  [ User Traffic ]
         │
         ▼
  [ Ingress Controller (Port 80/443) ]
         │ (Routes based on domain path)
         ▼
  [ Kubernetes Service (Load Balancer) ]
         │ (Uses selectors to map labels)
         ▼
  [ Pod 1 (IP: 10.244.0.5) ] <───┐
  [ Pod 2 (IP: 10.244.0.6) ] <───┼── (Managed by ReplicaSet)
  [ Pod 3 (IP: 10.244.0.7) ] <───┘
         ▲
         │ (Decides replicas and handles updates)
  [ Deployment Controller ]
```

---

## STEP 3: HANDS-ON LAB

### 1. Deploy a Containerized Web Application

#### 1. Create a ConfigMap `app-config.yaml`:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: web-config
data:
  APP_COLOR: "blue"
  API_URL: "http://api.myapp.internal"
```

#### 2. Create a Deployment Manifest `web-deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  labels:
    app: web-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web-container
        image: nginx:alpine
        ports:
        - containerPort: 80
        envFrom:
        - configMapRef:
            name: web-config
```

#### 3. Create a Service Manifest `web-service.yaml`:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: web-service
spec:
  type: ClusterIP # Internal cluster network only
  selector:
    app: web-app # Target pods with this label
  ports:
  - port: 80
    targetPort: 80
```

#### 4. Apply the Manifests to your Cluster:
```bash
kubectl apply -f app-config.yaml
kubectl apply -f web-deployment.yaml
kubectl apply -f web-service.yaml
```
* **kubectl apply -f**: Create or update resources declared in the YAML file path.

#### 5. Verify Objects State:
```bash
kubectl get deployments
kubectl get services
kubectl get pods
```
* *Expected Output*: Displays 3 running replicas of `web-app` and the active internal ClusterIP of `web-service`.

---

## STEP 4: DEEP DIVE

### 1. Deployment Update Strategies
- **RollingUpdate (Default)**: Gradually replaces old pods with new ones. K8s monitors new pods; once they pass health checks, it terminates old pods, ensuring zero downtime.
- **Recreate**: Terminates all existing pods before starting the new ones. Causes brief downtime but prevents running two different code versions simultaneously (useful for legacy databases).

### 2. Service Sizing & Types
- **ClusterIP (Default)**: Exposes the service on a private IP internal to the cluster. Accessible only within the cluster.
- **NodePort**: Exposes the service on each node’s IP at a static port (in the range 30000-32767).
- **LoadBalancer**: Provisions a cloud load balancer (e.g. AWS ALB/NLB) that routes traffic directly to the service.

---

## STEP 5: TROUBLESHOOTING

### 1. Service Not Routing Traffic (No Endpoints)
- **Problem**: Accessing the Service IP returns timeout, or `kubectl get endpoints` shows `<none>`.
- **Cause**: The selector labels declared in the Service YAML do not match the labels assigned to the Pod template in the Deployment YAML.
- **Fix**: Open both YAML files and verify that the `spec.selector` in the Service matches the `spec.template.metadata.labels` of the Deployment.

### 2. Pod Stuck in ImagePullBackOff
- **Error**: Running `kubectl get pods` shows status `ImagePullBackOff` or `ErrImagePull`.
- **Cause**: Docker image path is misspelled, the tag does not exist, or the image is in a private registry without configure access secrets.
- **Fix**: Run `kubectl describe pod <pod_name>` to inspect errors. Re-verify the image name or create a `docker-registry` secret and attach it as `imagePullSecrets`.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between a ConfigMap and a Secret?
  - **A**: ConfigMaps store plain text configurations. Secrets store sensitive configurations (like passwords or API tokens) encoded in base64.
- **Q**: How do you scale a deployment named `web-app` to 5 replicas?
  - **A**: Run `kubectl scale deployment web-app --replicas=5`.

### 2. Intermediate Questions
- **Q**: What is an Ingress Controller? How does it differ from a standard LoadBalancer Service?
  - **A**: A LoadBalancer service provisions a separate cloud balancer for every service (costly). An Ingress Controller (like Nginx Ingress) is a single reverse-proxy pod that routes multiple domain paths to different internal services using a single cloud balancer.
- **Q**: Explain the difference between Liveness and Readiness probes.
  - **A**: Liveness probes check if a container is running (if it fails, K8s restarts it). Readiness probes check if a container is ready to accept user network traffic (if it fails, K8s removes it from the Service load balancer list).

### 3. Advanced Questions
- **Q**: What is a StatefulSet? When should you use it instead of a Deployment?
  - **A**: A StatefulSet manages pods with unique, persistent identities (e.g. `db-0`, `db-1`) and dedicated persistent volumes. Use it for stateful databases (like MongoDB, PostgreSQL, Kafka) where node sync order and stable storage mapping are mandatory.
- **Q**: Explain the role of the Headless Service in Kubernetes.
  - **A**: A service with `clusterIP: None`. It doesn't load balance; instead, it returns DNS SRV records for all underlying Pod IPs, allowing client services to communicate directly with specific database replicas.

### 4. Scenario-Based Questions
- **Q**: *"We deployed an update, and our pods are crashing immediately due to a syntax error. We need to rollback to the previous version instantly. What commands do you run?"*
  - **A**: Run `kubectl rollout history deployment web-app` to see previous revision numbers. Then execute `kubectl rollout undo deployment web-app` to rollback to the last successful version.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Zomato (Microservice Routing with Ingress)
Zomato handles millions of searches and food orders. They deploy independent microservices in Kubernetes. Nginx Ingress controllers inspect incoming URL paths, routing `/search` requests to the search microservice, and `/order` requests to the ordering pipeline.

---

## STEP 8: PROJECT

Let's write a complete Kubernetes Manifest combining a Deployment, a Service, and a ConfigMap:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-env-config
data:
  DB_HOST: "mongo-service"
  NODE_ENV: "production"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: node-api-deployment
spec:
  replicas: 2
  selector:
    matchLabels:
      app: node-api
  template:
    metadata:
      labels:
        app: node-api
    spec:
      containers:
      - name: api-container
        image: node:18-alpine
        command: ["node", "server.js"]
        ports:
        - containerPort: 5000
        envFrom:
        - configMapRef:
            name: app-env-config
---
apiVersion: v1
kind: Service
metadata:
  name: node-api-service
spec:
  type: ClusterIP
  selector:
    app: node-api
  ports:
  - port: 80
    targetPort: 5000
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a YAML configuration for a Secret containing base64 encoded API keys.
2. Setup a hostPath volume mount inside a Pod manifest.
3. Expose a deployment using a NodePort service on port 30080.
4. Scale a deployment dynamically using `kubectl scale`.
5. View the events of a namespace using `kubectl get events`.

### Debugging Tasks (5)
1. **Scenario**: A pod shows status `CreateContainerConfigError`. *Fix*: Ensure the ConfigMap or Secret referenced in the Pod environment variables is already created in the namespace.
2. **Scenario**: You update a ConfigMap, but the environment variables inside the running pods do not update. *Fix*: Pod environment variables do not auto-refresh. Restart the pods using `kubectl rollout restart deployment <name>`.
3. **Scenario**: Accessing a NodePort service fails. *Fix*: Ensure your node’s external firewall (AWS Security Group) allows incoming connections on the assigned NodePort port (30000-32767).
4. **Scenario**: A pod is stuck in `Terminating`. *Fix*: Force delete the pod: `kubectl delete pod <name> --grace-period=0 --force`.
5. **Scenario**: You cannot access a pod across different namespaces. *Fix*: Services are namespace isolated. Query using the full DNS path: `<service_name>.<namespace>.svc.cluster.local`.

---

## STEP 10: REVISION NOTES

### Core Manifest Keys
- `apiVersion`: The API group version schema.
- `kind`: The type of resource object (Pod, Service, Deployment).
- `metadata`: Contains names, namespaces, and labels.
- `spec`: Desired configuration state of the resource.
- `status`: Actual current runtime state managed by Kubernetes.

### Quick Commands Cheat Sheet
- `kubectl apply -f <file>`: Create/Update resources.
- `kubectl get pods -n <namespace>`: List pods in a namespace.
- `kubectl describe pod <name>`: Show detailed logs and events of a pod.
- `kubectl get svc`: List service routing tables.
- `kubectl rollout restart deployment/<name>`: Restart all deployment pods.
- `kubectl rollout undo deployment/<name>`: Rollback deployment to previous version.
