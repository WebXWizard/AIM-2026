# Most Important Production-Ready YAML Files

These are the most important production-ready YAML files every DevOps Intern should know.

## 1. Docker Compose (`docker-compose.yml`)

```yaml
version: '3.8'

services:
  app:
    image: nginx
    container_name: nginx-app
    ports:
      - "80:80"

  redis:
    image: redis
    container_name: redis-db
```

**Commands:**
* `docker-compose up -d`
* `docker-compose ps`
* `docker-compose down`
* `docker-compose logs`

## 2. Kubernetes Deployment (`deployment.yaml`)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:latest
        ports:
        - containerPort: 80
```

**Commands:**
* `kubectl apply -f deployment.yaml`
* `kubectl get deployments`
* `kubectl get pods`

## 3. Kubernetes Service (`service.yaml`)

```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  ports:
    - port: 80
      targetPort: 80
  type: NodePort
```

**Commands:**
* `kubectl apply -f service.yaml`
* `kubectl get svc`

## 4. ConfigMap (`configmap.yaml`)

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  ENV: "production"
  DB_URL: "redis-db:6379"
```

**Commands:**
* `kubectl apply -f configmap.yaml`
* `kubectl get configmaps`

## 5. Kubernetes Secret (`secret.yaml`)

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
data:
  password: c2VjcmV0cGFzc3dvcmQ= # base64 encoded
```

**Commands:**
* `kubectl apply -f secret.yaml`
* `kubectl get secrets`

## 6. GitHub Actions (`.github/workflows/deploy.yml`)

```yaml
name: Node.js CI/CD
on:
  push:
    branches:
      - main
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v4
      - name: Setup NodeJS
        uses: actions/setup-node@v4
        with:
          node-version: 22
      - name: Install Dependencies
        run: npm install
      - name: Run Tests
        run: npm test
      - name: Build Project
        run: npm run build
```

## 7. Ansible Playbook (`playbook.yml`)

```yaml
---
- name: Install and Start Nginx
  hosts: webservers
  become: yes
  tasks:
    - name: Install Nginx
      apt:
        name: nginx
        state: present
    - name: Start Nginx
      service:
        name: nginx
        state: started
        enabled: yes
```

## 8. Helm Values (`values.yaml`)

```yaml
replicaCount: 3

image:
  repository: nginx
  pullPolicy: IfNotPresent
  tag: "latest"

service:
  type: ClusterIP
  port: 80
```

## 9. ArgoCD Application (`application.yaml`)

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: my-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: 'https://github.com/my-org/my-repo.git'
    path: k8s
    targetRevision: HEAD
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: production
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```
