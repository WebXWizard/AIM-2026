# 🧪 Phase 10 Labs: Cluster Deployments & Package Management

Hands-on exercises to deploy scalable microservices, manage config settings, map volumes, write custom Helm charts, and enforce RBAC policies.

---

## 🛠️ Lab 1: Deploying a Multi-Tier Application with ConfigMaps & Secrets

### Goal
Deploy a Node.js web application that connects securely to a MongoDB database container within a Kubernetes cluster.

### Step-by-Step Instructions

1. **Deploy the Database Credentials (Secret)**:
   Create `db-secret.yaml`:
   ```yaml
   apiVersion: v1
   kind: Secret
   metadata:
     name: mongodb-secret
   type: Opaque
   data:
     # base64 encoded strings
     mongo-root-username: YWRtaW51c2Vy # adminuser
     mongo-root-password: c2VjcmV0cGFzc3dvcmQ= # secretpassword
   ```
   Apply: `kubectl apply -f db-secret.yaml`

2. **Deploy the Database (Deployment & Service)**:
   Create `db-deployment.yaml`:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: mongodb-deployment
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: mongodb
     template:
       metadata:
         labels:
           app: mongodb
       spec:
         containers:
         - name: mongodb
           image: mongo:6.0
           ports:
           - containerPort: 27017
           env:
           - name: MONGO_INITDB_ROOT_USERNAME
             valueFrom:
               secretKeyRef:
                 name: mongodb-secret
                 key: mongo-root-username
           - name: MONGO_INITDB_ROOT_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: mongodb-secret
                 key: mongo-root-password
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: mongodb-service
   spec:
     selector:
       app: mongodb
     ports:
     - protocol: TCP
       port: 27017
       targetPort: 27017
   ```
   Apply: `kubectl apply -f db-deployment.yaml`

3. **Deploy the Web App**:
   Create `web-deployment.yaml`:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web-app-deployment
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: web-app
     template:
       metadata:
         labels:
           app: web-app
       spec:
         containers:
         - name: web-app
           image: node:18-alpine
           command: ["sh", "-c", "echo 'Connecting to DB...' && sleep 3600"]
           ports:
           - containerPort: 3000
           env:
           - name: MONGO_URL
             value: "mongodb://mongodb-service:27017"
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: web-app-service
   spec:
     type: NodePort
     selector:
       app: web-app
     ports:
     - protocol: TCP
       port: 3000
       targetPort: 3000
       nodePort: 32000
   ```
   Apply: `kubectl apply -f web-deployment.yaml`

4. **Verify Deployment Health**:
   ```bash
   kubectl get pods -l app=web-app
   kubectl get service web-app-service
   ```

---

## 🛠️ Lab 2: Creating a Custom Helm Chart

### Goal
Package your application YAML manifests into a reusable Helm chart.

### Step-by-Step Instructions

1. **Generate Chart Boilerplate**:
   ```bash
   helm create my-web-chart
   cd my-web-chart
   ```

2. **Configure default values (`values.yaml`)**:
   Edit `values.yaml` to specify default configuration variables:
   ```yaml
   replicaCount: 3
   image:
     repository: node
     tag: 18-alpine
     pullPolicy: IfNotPresent
   service:
     type: ClusterIP
     port: 80
   ```

3. **Edit Template (`templates/deployment.yaml`)**:
   Add placeholders matching values:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: {{ include "my-web-chart.fullname" . }}
   spec:
     replicas: {{ .Values.replicaCount }}
     selector:
       matchLabels:
         app: {{ include "my-web-chart.name" . }}
     template:
       metadata:
         labels:
           app: {{ include "my-web-chart.name" . }}
       spec:
         containers:
         - name: web-app
           image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
           ports:
           - containerPort: 80
   ```

4. **Install the Chart**:
   ```bash
   helm install prod-app-release ./ --values values.yaml
   ```

---

## 📝 Assignments

### Assignment 1: Pod Autoscaler (HPA) Configuration
- Configure a Horizontal Pod Autoscaler (HPA) resource that monitors the web-app deployment and scales its replicas between 2 and 8 if CPU utilization exceeds 75%. Document the YAML configuration.

### Assignment 2: RBAC Policy Lockout
- Create a Namespace named `dev-namespace`. Write a ClusterRole and a RoleBinding manifest that grants a user named `developer-bob` read-only (`get`, `list`, `watch`) access to Pods *only* inside `dev-namespace`.
