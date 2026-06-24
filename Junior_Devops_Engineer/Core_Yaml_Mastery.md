# Core YAML Mastery: 9 Essential DevOps Configurations

This guide provides a production-grade breakdown of the 9 most important YAML files every DevOps Intern must master. Write these configurations from memory, understand their parameters, and know the key CLI commands associated with each.

---

## Learning Path

```text
  1. Docker Compose ──► 2. K8s Deployment ──► 3. K8s Service ──► 4. K8s ConfigMap
                                                                        │
  8. Helm values ◄──── 7. Ansible Playbook ◄─ 6. GitHub Actions ◄── 5. K8s Secret
         │
         ▼
  9. ArgoCD Application
```

---

## 1. Docker Compose (`docker-compose.yml`)

Docker Compose simplifies local multi-container configurations, allowing developers to spin up applications and database systems using a single configuration file.

### Configuration Template
```yaml
version: '3.8'

services:
  app:
    image: nginx:alpine
    container_name: nginx-app
    ports:
      - "80:80"
    restart: always

  redis:
    image: redis:alpine
    container_name: redis-db
    restart: always
```

### Key Field Explanations
* **`version`**: The Docker Compose file format schema version (e.g. `'3.8'`).
* **`services`**: Defines the list of separate container application components to run.
* **`app` / `redis`**: Service names (logical identifiers) that double as internal hostnames.
* **`image`**: The source Docker image to pull and run from registries (e.g., DockerHub).
* **`container_name`**: The custom name assigned to the container (overriding default hashes).
* **`ports`**: Maps host ports to container ports (format: `"HOST:CONTAINER"`).
* **`restart`**: Defines the restart policy (e.g. `always` restarts if it crashes).

### Core Commands
```bash
# Start all containers in detached (background) mode
docker-compose up -d

# List all containers managed by this compose file
docker-compose ps

# Print container logs
docker-compose logs -f

# Stop and remove containers, networks, and volumes
docker-compose down
```

---

## 2. Kubernetes Deployment (`deployment.yaml`)

A Deployment resource declares the desired state for a stateless application, managing ReplicaSets to ensure pods are scaled and updated without downtime.

### Configuration Template
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  labels:
    app: nginx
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
        image: nginx:1.25-alpine
        ports:
        - containerPort: 80
        resources:
          requests:
            cpu: "100m"
            memory: "64Mi"
          limits:
            cpu: "200m"
            memory: "128Mi"
```

### Key Field Explanations
* **`apiVersion`**: The API endpoint version hosting this resource type (`apps/v1`).
* **`kind`**: The resource type (`Deployment`).
* **`metadata`**: Houses name, namespace, and labels identifying the Deployment.
* **`spec`**: Declares the desired configuration state.
* **`replicas`**: The target count of identical Pods to run concurrently.
* **`selector`**: Tells the controller which Pods to manage by matching labels.
* **`template`**: The blueprint used to spawn new Pods.
* **`containers`**: The array of containers executing inside the Pod.
* **`resources`**: Limits CPU and Memory to prevent nodes from running out of RAM.

### Core Commands
```bash
# Apply (deploy) the configuration
kubectl apply -f deployment.yaml

# Check deployment scaling status
kubectl get deployments

# List all active pods
kubectl get pods -o wide
```

---

## 3. Kubernetes Service (`service.yaml`)

A Service defines a stable entrypoint (IP address and DNS name) to route incoming traffic to a dynamic group of Pods matching selectors.

### Configuration Template
```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  ports:
    - protocol: TCP
      port: 80
      targetPort: 80
      nodePort: 30080
  type: NodePort
```

### Key Field Explanations
* **`apiVersion`**: Core resource group endpoint (`v1`).
* **`kind`**: Resource type (`Service`).
* **`selector`**: Routes traffic to Pods containing matching labels (`app: nginx`).
* **`port`**: The port number exposed by the service internally.
* **`targetPort`**: The port number the application container is listening on.
* **`nodePort`**: The port exposed on all cluster VMs (valid range: `30000-32767`).
* **`type`**: Service routing type (`NodePort` exposes the port on host IPs).

### Core Commands
```bash
# Apply the service routing rule
kubectl apply -f service.yaml

# List services and their allocated IPs
kubectl get svc
```

---

## 4. Kubernetes ConfigMap (`configmap.yaml`)

ConfigMaps separate configuration parameters from container images, injecting environment variables or files into Pod runtimes dynamically.

### Configuration Template
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  APP_NAME: MyApp
  ENVIRONMENT: Production
```

### Key Field Explanations
* **`kind`**: Resource type (`ConfigMap`).
* **`data`**: Key-value pairs containing configurations.
* **`APP_NAME`**: Custom variable key mapping to values.

### Core Commands
```bash
# Create the ConfigMap
kubectl apply -f configmap.yaml

# List ConfigMaps
kubectl get configmaps
```

---

## 5. Kubernetes Secret (`secret.yaml`)

Secrets store sensitive configuration values (passwords, tokens, SSH keys) securely, obfuscating values using Base64 coding.

### Configuration Template
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secret
type: Opaque
data:
  username: YWRtaW4=
  password: cGFzc3dvcmQ=
```

### Key Field Explanations
* **`type`**: Secret schema type (`Opaque` represents raw arbitrary byte data).
* **`data`**: Key-value pairs containing values encoded in Base64 (e.g. `YWRtaW4=` is `admin`).
* *Security Note*: Always encode values using Base64 before writing them to the YAML file:
  `echo -n "admin" | base64`

### Core Commands
```bash
# Apply secret to cluster
kubectl apply -f secret.yaml

# Check secret metadata
kubectl get secrets
```

---

## 6. GitHub Actions Workflow (`ci.yml`)

GitHub Actions compiles code, runs tests, and pushes images dynamically on version control updates.

### Configuration Template
```yaml
name: CI Pipeline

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

      - name: Build Docker Image
        run: docker build -t myapp:${{ github.sha }} .

      - name: Log Status
        run: echo "Build Successful"
```

### Key Field Explanations
* **`name`**: The pipeline name displayed in GitHub portal checks.
* **`on`**: Event triggers (`push` on branch `main`).
* **`jobs`**: Pipelines chunks of work executed in parallel.
* **`runs-on`**: The runner machine host image OS (`ubuntu-latest`).
* **`steps`**: Predefined tasks executed sequentially.
* **`uses`**: Runs pre-built actions plugins.
* **`run`**: Runs shell CLI commands directly.

---

## 7. Ansible Playbook (`install-nginx.yml`)

Ansible provides agentless configuration management, configuring VM environments remotely over SSH.

### Configuration Template
```yaml
- name: Install and Start Nginx
  hosts: webservers
  become: true
  tasks:
    - name: Install Nginx Package
      apt:
        name: nginx
        state: present
        update_cache: yes

    - name: Ensure Nginx Service is Running
      service:
        name: nginx
        state: started
        enabled: yes
```

### Key Field Explanations
* **`hosts`**: Target servers list declared in your inventory file.
* **`become`**: Escalates privileges to execute commands as root (`sudo`).
* **`tasks`**: Sequence of operations to execute.
* **`apt`**: Package manager module configuration.
* **`service`**: Daemon state controller configuration.

### Core Commands
```bash
# Run the playbook across inventory servers
ansible-playbook -i inventory.ini install-nginx.yml
```

---

## 8. Helm Values Configuration (`values.yaml`)

Helm charts package Kubernetes YAML templates, using a central `values.yaml` file to inject customization variables dynamically.

### Configuration Template
```yaml
replicaCount: 2

image:
  repository: nginx
  tag: 1.25-alpine
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: 80

resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 100m
    memory: 128Mi
```

### Key Field Explanations
* **`replicaCount`**: Variable mapping to template scaling fields.
* **`image.repository`**: The target docker image name template parameter.
* **`service.type`**: Service type configuration option.
* **`resources.limits`**: Enforces strict container resource caps.

### Core Commands
```bash
# Install chart using local directory variables
helm install myapp ./chart-directory

# Upgrade release with new value parameters
helm upgrade myapp ./chart-directory
```

---

## 9. ArgoCD Application (`application.yaml`)

ArgoCD Application manifests define GitOps loops, mapping a Git repository configuration directory directly to a target Kubernetes namespace.

### Configuration Template
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: my-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/example/repo.git
    targetRevision: HEAD
    path: kubernetes
  destination:
    server: https://kubernetes.default.svc
    namespace: default
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

### Key Field Explanations
* **`apiVersion`**: ArgoCD custom API group endpoint (`argoproj.io/v1alpha1`).
* **`source.repoURL`**: The Git repository location containing the Kubernetes manifests.
* **`source.path`**: Folder path inside the repository to sync.
* **`destination.server`**: Target cluster api endpoint.
* **`destination.namespace`**: Target namespace inside the cluster to apply changes to.
* **`syncPolicy.automated`**: Enables GitOps loops:
  * `prune`: Automatically deletes K8s resources if they are deleted from Git.
  * `selfHeal`: Re-applies configuration if drift occurs in the cluster.

### Core Commands
```bash
# Create the ArgoCD Application pipeline
kubectl apply -f application.yaml
```
