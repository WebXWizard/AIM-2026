# 💻 Chapter 12 Projects: Application Clusters & ConfigMaps

This document details a mini project (Deploying a Multi-Container Application Stack) and an assignment (Injecting Environment Variables using ConfigMaps).

---

## 🚀 Mini Project: Node.js and MongoDB Deployment on Kubernetes

### Objective
Deploy a full-stack web application cluster consisting of a Node.js API deployment exposed via a service, and a MongoDB backend instance utilizing local persistent storage mounts.

### Project Manifests

#### 1. Create a workspace
```bash
mkdir -p /tmp/k8s-project
cd /tmp/k8s-project
```

#### 2. Create the Database Storage Manifest (`db-storage.yaml`)
Create `/tmp/k8s-project/db-storage.yaml` to define local storage access:
```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: mongo-pv
spec:
  capacity:
    storage: 5Gi
  accessModes:
    - ReadWriteOnce
  hostPath:
    path: "/tmp/mongo-data"
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mongo-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
```

#### 3. Create the Database Deployment & Service Manifest (`db-deploy.yaml`)
Create `/tmp/k8s-project/db-deploy.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mongo-db
spec:
  replicas: 1
  selector:
    matchLabels:
      role: database
  template:
    metadata:
      labels:
        role: database
    spec:
      containers:
        - name: mongodb
          image: mongo:6.0
          ports:
            - containerPort: 27017
          volumeMounts:
            - name: storage
              mountPath: /data/db
      volumes:
        - name: storage
          persistentVolumeClaim:
            claimName: mongo-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: database-service
spec:
  ports:
    - port: 27017
  selector:
    role: database
```

#### 4. Create the Frontend API Manifest (`api-deploy.yaml`)
Create `/tmp/k8s-project/api-deploy.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-server
spec:
  replicas: 2
  selector:
    matchLabels:
      role: backend
  template:
    metadata:
      labels:
        role: backend
    spec:
      containers:
        - name: api
          image: node:18-alpine
          command: ["sh", "-c", "npm install express && node -e \"
            const express = require('express');
            const app = express();
            app.get('/', (req, res) => res.send('API running on K8s cluster!'));
            app.listen(3000);\" "]
          ports:
            - containerPort: 3000
---
apiVersion: v1
kind: Service
metadata:
  name: api-service
spec:
  type: NodePort
  ports:
    - port: 3000
      targetPort: 3000
      nodePort: 32000
  selector:
    role: backend
```

### Execution Steps
1. Apply the manifests:
   ```bash
   kubectl apply -f db-storage.yaml
   kubectl apply -f db-deploy.yaml
   kubectl apply -f api-deploy.yaml
   ```
2. Check resource status:
   ```bash
   kubectl get pv,pvc,pods,svc
   ```
3. Test API access:
   ```bash
   curl http://$(minikube ip):32000
   ```

---

## 📝 Assignment: Configuration Injection using ConfigMaps

### Task Description
Configure a ConfigMap to inject application configuration variables into a container runtime:

1.  Create a ConfigMap named `app-config` containing variables:
    *   `DB_HOST` = `database-service`
    *   `DB_NAME` = `production_db`
2.  Write a Deployment manifest `config-deploy.yaml` for a Node.js container that mounts these variables as environment variables using `envFrom`.
3.  Deploy the manifest and run `kubectl exec` to verify the environment variables are active inside the container.

### Submission Guidelines
Submit your ConfigMap and Deployment YAML blocks, and paste the `printenv` console logs showing the variables active inside the container.
```
