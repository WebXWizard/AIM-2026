# DevOps Intern Study Guide: Core YAML Mastery

For a DevOps Intern, you don't need to memorize hundreds of YAML files. Mastering these 4 core configurations covers around **80% of real-world DevOps workflows**:

1. **GitHub Actions** (Continuous Integration & Delivery)
2. **Docker Compose** (Local Multi-Container Orchestration)
3. **Kubernetes Deployment + Service** (Production Workloads & Routing)
4. **Ansible Playbook** (Automated Host Configuration Management)

---

## ⚡ 1. GitHub Actions YAML (Most Important CI/CD File)

This configuration automates code pulls, dependency installations, test execution, and deployment packaging.

### The Template (`.github/workflows/deploy.yml`)
```yaml
# .github/workflows/deploy.yml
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

### 🔍 Section-by-Section Explanations
* **`name`**: The user-friendly identifier for the pipeline shown in the GitHub repository Actions dashboard.
* **`on`**: The trigger event. Tells GitHub when to execute this workflow (e.g. on code pushes to the `main` branch).
* **`jobs`**: The grouping block of operations to perform.
* **`runs-on`**: The virtual machine OS template (runner) that hosts execution (e.g. `ubuntu-latest`).
* **`steps`**: The list of tasks to run sequentially within the job.
* **`uses`**: Calls a pre-built, community-approved task script from the GitHub marketplace (like checking out code or setting up Node).
* **`run`**: Runs a direct terminal command inside the runner's shell script path.

### 🎙️ Expected Interview Questions
1. **What is GitHub Actions?**
   - *Answer*: It is an automated software workflow platform built into GitHub that allows you to automate continuous integration (CI) and continuous deployment (CD) pipelines.
2. **What is the difference between `uses` and `run`?**
   - *Answer*: `uses` executes a pre-built, reusable package of action code created by the community. `run` executes direct command-line shell scripts (like `npm install`) on the runner host.
3. **What triggers a workflow?**
   - *Answer*: Workflows are triggered by events defined in the `on:` block, such as pushing code, opening pull requests, running on cron schedules, or manual dispatches.
4. **How do you deploy using GitHub Actions?**
   - *Answer*: After validation steps finish, you append steps using provider actions (like `aws-actions` or SSH plugins) to log into your production host and run container updates.

---

## 🐳 2. Docker Compose YAML (Multi-Container Environments)

This configuration orchestrates a multi-tier local stack (frontend, backend, database) with persistent volumes and port mapping.

### The Template (`docker-compose.yml`)
```yaml
version: '3.8'

services:
  frontend:
    image: nginx
    ports:
      - "80:80"

  backend:
    image: node:22
    ports:
      - "3000:3000"

  database:
    image: mysql:8
    environment:
      MYSQL_ROOT_PASSWORD: root123
    ports:
      - "3306:3306"
    volumes:
      - mysql-data:/var/lib/mysql

volumes:
  mysql-data:
```

### 🔍 Section-by-Section Explanations
* **`services`**: Containers start definition block.
* **`image`**: Specifies the container registry image to pull (like `nginx` or `mysql:8`).
* **`ports`**: Maps host ports to internal container ports (`Host Port : Container Port`).
* **`environment`**: Declares environment variables passed to the container at launch (e.g. database credentials).
* **`volumes`**: Persistent storage mapping ensuring database records survive container deletion.

### 🛠️ Useful Commands
* `docker compose up -d`: Starts all services in the background (detached mode).
* `docker compose ps`: Lists running containers and their port mapping health.
* `docker compose down`: Stops and removes all containers and networks.

### 🎙️ Expected Interview Questions
1. **What is the difference between a Dockerfile and a Docker Compose file?**
   - *Answer*: A Dockerfile is a blueprint script used to build a *single* container image. A Docker Compose file is an orchestrator used to declare and run *multiple* containers, networks, and volumes as a unified service stack.
2. **Why are Volumes used?**
   - *Answer*: Containers are ephemeral; any files written inside them are lost when they are stopped or deleted. Volumes mount a directory on the host storage disk into the container to persist data.
3. **Why are Environment Variables used?**
   - *Answer*: They allow us to customize container parameters (database URLs, passwords, API keys) at runtime without hardcoding them in the application source code or building new images.

---

## ☸️ 3. Kubernetes Deployment YAML (Container Scheduling)

This file instructs Kubernetes on how to scale, deploy, and verify workloads across multiple worker nodes.

### The Template (`deployment.yaml`)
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
          image: nginx
          ports:
            - containerPort: 80
```

### 🔍 Section-by-Section Explanations
* **`apiVersion`**: The API endpoint endpoint group to query (e.g. `apps/v1`).
* **`kind`**: The resource type being declared (`Deployment`).
* **`metadata`**: Name, labels, and namespaces identifying this specific deployment.
* **`replicas`**: The desired number of simultaneous Pod instances to keep running.
* **`selector`**: Defines how the deployment controller identifies which Pods to manage using match labels.
* **`template`**: The pod creation blueprint containing container configuration specs.

### 🛠️ Useful Commands
* `kubectl apply -f deployment.yaml`: Deploy the configuration to the cluster.
* `kubectl get deployments`: Check deployment scaling status.
* `kubectl get pods`: List all running Pods and their node scheduling state.
* `kubectl describe deployment nginx-deployment`: Read detail logs and events.

---

## 🔌 4. Kubernetes Service YAML (Workload Routing)

Without a Service, your scheduled Pods remain unreachable because their internal IPs change constantly.

### The Template (`service.yaml`)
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
  type: NodePort
```

### 🔍 Key Service Types
* **`ClusterIP`**: Default type. Exposes the service on a stable, internal IP address inside the cluster (unreachable from outside).
* **`NodePort`**: Exposes the service on each node’s IP at a static port (between `30000-32767`). Allows external traffic to hit the app via `<Node-IP>:<NodePort>`.
* **`LoadBalancer`**: Integrates with cloud providers to automatically spin up a managed load balancer (like AWS ALB/NLB) pointing to your pods.

### 🎙️ Expected Interview Questions
1. **What is the difference between a Deployment and a Service?**
   - *Answer*: A Deployment manages the lifecycle and replication scaling of Pods. A Service provides a stable network endpoint (IP and DNS) and load balancing to route traffic to those dynamic Pods.
2. **What is NodePort?**
   - *Answer*: A service type that opens a high port range (30000-32767) on all cluster nodes, allowing external clients to reach the service by querying any worker node's public IP on that port.

---

## 📦 5. Ansible Playbook YAML (Config Management)

This file automates software installations and configurations across remote servers over SSH.

### The Template (`install-nginx.yml`)
```yaml
---
- name: Install Nginx
  hosts: webservers
  become: yes

  tasks:
    - name: Update Apt Cache
      apt:
        update_cache: yes

    - name: Install Nginx
      apt:
        name: nginx
        state: present

    - name: Start Nginx
      service:
        name: nginx
        state: started
```

### 🔍 Section-by-Section Explanations
* **`hosts`**: The server target groups defined in your inventory file to configure.
* **`become`**: Set to `yes` to execute commands with elevated root/sudo privileges.
* **`tasks`**: The list of modules and inputs executed on the target.
* **`modules`**: Pre-written execution scripts (like `apt` to manage packages or `service` to start daemons).

### 🛠️ Useful Commands
* `ansible-playbook install-nginx.yml`: Runs the configuration playbook.

### 🎙️ Expected Interview Questions
1. **What is Ansible?**
   - *Answer*: It is an open-source, agentless configuration management and automation tool that runs tasks over SSH.
2. **Is it Agentless or Agent-based?**
   - *Answer*: Agentless. It requires no agent client daemon on target nodes; it communicates over standard SSH protocols.
3. **What is an Inventory file?**
   - *Answer*: A file listing the IP addresses or hostnames of the remote target hosts, organized into groups.

---

## 🗓️ How to Master These in 7 Days

* **Day 1: YAML Syntax Basics**
  - Learn basic formatting (key-value structure, list representations, space indents, no tabs). Practice writing files for 2 hours.
* **Day 2: Docker Compose**
  - Create a compose file spinning up React frontend, Node backend, and MySQL database, mapping ports and volumes.
* **Day 3: GitHub Actions**
  - Create a pipeline that runs tests, builds an asset pack, and prints a success output on code pushing.
* **Day 4: Kubernetes Deployment**
  - Write a deployment manifest, run it inside Minikube, and scale replicas using CLI commands.
* **Day 5: Kubernetes Service**
  - Write NodePort and ClusterIP Service manifests, bind them to your deployments, and test service endpoint requests.
* **Day 6: Ansible Playbooks**
  - Write playbooks to install Docker and Git on remote targets, testing task execution logs.
* **Day 7: Integration Project**
  - Connect the flow: Push code to Git ➔ GitHub Actions builds and pushes Docker image to Docker Hub ➔ Kubernetes deploys it ➔ Service exposes it.
