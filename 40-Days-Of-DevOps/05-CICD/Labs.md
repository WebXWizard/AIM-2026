# 🧪 Phase 5 Labs: Pipeline Automation & CI/CD Integrations

Hands-on exercises to build a Jenkins Declarative Pipeline and write a GitHub Actions workflow that compiles, tests, and publishes a Docker image.

---

## 🛠️ Lab 1: Jenkins Declarative Pipeline as Code

### Goal
Configure a multi-stage `Jenkinsfile` that automates checkout, test runs, quality gate analysis, Docker compilation, and target cleanup.

### Jenkinsfile Configuration (`Jenkinsfile`)
Save this file at the root of your project:

```groovy
pipeline {
    agent any

    environment {
        DOCKER_REGISTRY = "docker.io"
        DOCKER_CREDS    = credentials('docker-hub-credentials-id')
        IMAGE_NAME      = "mycompany/node-app"
        IMAGE_TAG       = "${BUILD_NUMBER}"
    }

    options {
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '15'))
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout Source') {
            steps {
                echo 'Checking out code from Git...'
                checkout scm
            }
        }

        stage('Static Code Analysis') {
            steps {
                echo 'Running SonarQube quality checks...'
                // With SonarQube env:
                // withSonarQubeEnv('SonarQubeServer') {
                //     sh 'npm run lint'
                // }
                sh 'echo "SonarQube analysis passed"'
            }
        }

        stage('Run Tests') {
            steps {
                echo 'Running unit tests...'
                sh 'npm install && npm test'
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Compiling and building Docker Image...'
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Push to Registry') {
            steps {
                echo 'Logging in and pushing image...'
                sh "echo ${DOCKER_CREDS_PSW} | docker login -u ${DOCKER_CREDS_USR} --password-stdin ${DOCKER_REGISTRY}"
                sh "docker push ${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }
    }

    post {
        always {
            echo 'Pipeline execution complete.'
            cleanWs()
        }
        success {
            echo 'Pipeline completed successfully. Notifying Slack...'
        }
        failure {
            echo 'Pipeline failed. Alerting engineering team...'
        }
    }
}
```

---

## 🛠️ Lab 2: GitHub Actions Automated Build & Push

### Goal
Configure a GitHub Actions workflow that executes on pull requests and pushes to `main`.

### Workflow Configuration (`.github/workflows/ci.yml`)
Save this file in your project under `.github/workflows/ci.yml`:

```yaml
name: Continuous Integration

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build-and-test:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout Code
      uses: actions/checkout@v3

    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18.x'
        cache: 'npm'

    - name: Install Dependencies & Run Tests
      run: |
        npm ci
        npm test

    - name: Set up QEMU (Multi-platform builds)
      uses: docker/setup-qemu-action@v2

    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2

    - name: Log in to Docker Hub
      if: github.event_name != 'pull_request'
      uses: docker/login-action@v2
      with:
        username: ${{ secrets.DOCKERHUB_USERNAME }}
        password: ${{ secrets.DOCKERHUB_TOKEN }}

    - name: Build and Push Docker Image
      uses: docker/build-push-action@v4
      with:
        context: .
        push: ${{ github.event_name != 'pull_request' }}
        tags: |
          mycompany/node-app:latest
          mycompany/node-app:${{ github.sha }}
        cache-from: type=gha
        cache-to: type=gha,mode=max
```

---

## 📝 Assignments

### Assignment 1: Jenkins Agent Setup
- Write a Docker Compose file to spin up a Jenkins Master container and a Jenkins SSH Agent container. Configure the master to run builds on the agent container instead of the master node.

### Assignment 2: Slack Notifications Integration
- Update the GitHub Actions workflow script using a marketplace Slack action to send pipeline status alerts (Success/Failure) to a Slack channel using a Slack Webhook URL.
