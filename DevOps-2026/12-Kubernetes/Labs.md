# 🧪 Chapter 12 Labs: Deployments, Services, & Self-Healing

Hands-on exercises to deploy applications, configure service routing, and verify Kubernetes self-healing and reconciliation capabilities.

---

## 🛠️ Lab 1: Deploying a Multi-Replica Web Application

### Goal
Create a namespace, deploy 3 replicas of an Nginx web application, expose the pods using a NodePort Service, and verify network access.

---

### Step-by-Step Instructions

#### Step 1: Start your local Minikube cluster
```bash
minikube start
```

#### Step 2: Create a dedicated Namespace
It is best practice to isolate resources using namespaces. Create a file named `namespace.yaml`:
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: lab-environment
```
Apply the namespace:
```bash
kubectl apply -f namespace.yaml
```

#### Step 3: Write the Deployment manifest
Create a file named `deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  namespace: lab-environment
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-server
  template:
    metadata:
      labels:
        app: web-server
    spec:
      containers:
        - name: nginx
          image: nginx:1.25-alpine
          ports:
            - containerPort: 80
```
Apply the deployment:
```bash
kubectl apply -f deployment.yaml
```

#### Step 4: Verify the Pods are running
List the pods in your namespace:
```bash
kubectl get pods -n lab-environment
# Confirm all 3 pods display a status of "Running"
```

#### Step 5: Write the Service manifest
To load balance traffic across the pods, create a NodePort service. Create a file named `service.yaml`:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
  namespace: lab-environment
spec:
  type: NodePort
  selector:
    app: web-server
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080
```
Apply the service:
```bash
kubectl apply -f service.yaml
```

#### Step 6: Verify Service routing and access
1. Retrieve the Minikube IP address:
   ```bash
   minikube ip
   ```
2. Test network access to the Nginx service:
   ```bash
   curl http://<MINIKUBE_IP>:30080
   # Confirm response prints the default Nginx welcome page
   ```

---

## 🛠️ Lab 2: Verifying Self-Healing and the Reconciliation Loop

### Goal
Demonstrate how Kubernetes automatically detects pod deletions and schedules replacement instances to maintain the declared state.

---

### Step-by-Step Instructions

#### Step 1: List running pods and record their names
```bash
kubectl get pods -n lab-environment
# Record the name of one pod (e.g. nginx-deployment-xxxx-yyyy)
```

#### Step 2: Manually delete the target pod
```bash
kubectl delete pod <POD_NAME> -n lab-environment
```

#### Step 3: Monitor the status immediately
```bash
kubectl get pods -n lab-environment -w
```
*Observe that the old pod is terminated, and a new pod is initialized instantly with a different suffix.*
*This proves that the Deployment Controller detects the resource mismatch (actual replicas = 2, desired replicas = 3) and corrects the state.*
```
