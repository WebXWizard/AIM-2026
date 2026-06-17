# 🛠️ Module 05: CI/CD & Pipeline Automation (1-Year Mastery)

---

## 1. Concept Explanation
CI/CD (Continuous Integration and Continuous Deployment/Delivery) is the practice of automating the building, testing, and deployment of software changes. **Continuous Integration** focuses on automatically building and testing code on every commit. **Continuous Deployment** automates releasing those validated changes to production servers.

---

## 2. Architecture
Jenkins operates on a distributed Controller-Agent model:

```
                  +---------------------------+
                  |    Jenkins Controller     |
                  |  - Web UI  - Configs      |
                  |  - Build Scheduling       |
                  +-------------+-------------+
                                |
                   Communicates | over SSH or JNLP
                                v
         +----------------------+----------------------+
         |                                             |
         v                                             v
  +------+------+                               +------+------+
  | Build Agent |                               | Build Agent |
  |  (VM Node)  |                               | (Docker Pod) |
  +-------------+                               +-------------+
```

---

## 3. Hands-on Practical
### Declarative Pipeline Example (`Jenkinsfile`)
```groovy
pipeline {
    agent any

    environment {
        APP_ENV = 'production'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Build & Test') {
            steps {
                sh 'npm install && npm test'
            }
        }
    }
}
```

---

## 4. Production Scenario
### Incident: "Jenkins Server disk space is 100% full, halting all active pipelines."
* **Investigation & Resolution:**
  1. SSH into the Jenkins host machine.
  2. Find space hogs: `du -sh /var/lib/jenkins/* | sort -h`.
  3. Clean up the Jenkins workspaces folder: `/var/lib/jenkins/workspace/`.
  4. Run cleanups: `docker system prune -af` if Docker is installed on the agent.
  5. Configure build discarder settings inside Jenkins jobs to keep only the last 5-10 builds.
  6. Enable clean Workspace post actions in pipelines using `cleanWs()`.

---

## 5. Interview Preparation
### Q1: Difference between Declarative and Scripted Pipelines?
* **Declarative Pipeline:** Uses a modern, structured, and opinionated syntax. It requires a specific layout (`pipeline {}`, `agent`, `stages`, `steps`) which makes it easier to read and maintain. It includes built-in error checking.
* **Scripted Pipeline:** The legacy syntax based on Apache Groovy scripting. It runs inside a `node {}` block, offers maximum flexibility, but is harder to write and maintain due to loose rules.

### Q2: What is a Webhook?
* A webhook is an HTTP POST notification triggered by an event (like a push or pull request). It is sent from Git providers (like GitHub) to automation servers (like Jenkins) to trigger pipelines instantly, avoiding the overhead of polling.

---

## 6. Resume Preparation
* **Resume Point:** "Designed and built end-to-end declarative CI/CD pipelines in Jenkins and GitHub Actions, reducing release cycles from 3 hours to 5 minutes."
* **Project Idea:** Pipeline automatically building a Docker image, running Trivy security scans, pushing to Docker Hub, and deploying to EC2.

---

## 7. Common Mistakes
* **Hardcoding Secrets:** Storing API keys or passwords inside the pipeline code. Use Jenkins Credentials Manager or GitHub Secrets and reference them dynamically.
* **Running builds on Controller:** Running heavy compile tasks on the Jenkins Controller. Always run builds on remote agents to protect controller availability.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Monitor Jenkins server health (CPU, RAM, disk space) and job queues using Prometheus and Grafana.
* **Security:** Use role-based access control (RBAC) to restrict project permissions.
* **Scalability & HA:** Run Jenkins agents in dynamic Kubernetes pods that scale up on demand and terminate after build completion.

---

## 9. Mini Project: E2E Pipeline to Docker Hub
Deploy a GitHub Actions workflow that:
1. Checks out repository files.
2. Authenticates to Docker Hub using secrets.
3. Builds the Docker image.
4. Pushes the image tagged with the Git commit hash:
```yaml
name: Publish Docker Image

on:
  push:
    branches: [ main ]

jobs:
  push_to_registry:
    name: Push Docker image to Docker Hub
    runs-on: ubuntu-latest
    steps:
      - name: Check out the repo
        uses: actions/checkout@v4

      - name: Log in to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      - name: Build and push Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ secrets.DOCKER_USERNAME }}/intern-app:latest
```

---

## 10. Cheat Sheet
* `cleanWs()`: Pipeline step to clean workspace files.
* `${{ secrets.MY_SECRET }}`: Read secrets in GitHub Actions.
* `agent { label 'docker-runner' }`: Run pipeline on specific agent labels.
