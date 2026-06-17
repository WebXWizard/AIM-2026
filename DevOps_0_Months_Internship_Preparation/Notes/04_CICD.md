# 🛠️ Module 04: CI/CD & Pipeline Automation

---

## 1. What is it?
* **CI/CD** stands for Continuous Integration and Continuous Deployment/Delivery. It represents a set of operating principles and practices that enable application development teams to deliver code changes frequently, reliably, and automatically.
* **Jenkins**: A self-hosted open-source automation server configured via a `Jenkinsfile` (using Groovy).
* **GitHub Actions**: A cloud-hosted CI/CD runner service integrated natively into GitHub repositories, configured via YAML.

---

## 2. Why is it used?
* **Automated Quality Controls:** Automatically triggers tests and security scans on every commit, preventing regressions.
* **Eliminates Human Error:** Replaces complex manual server configuration and deployment operations with reliable scripts.
* **Rapid Feedback Loop:** Tells developers immediately if their change broke compilation or integration tests.
* **Fast Release Cycles:** Allows pushing small, vetted updates to production multiple times a day.

---

## 3. Real-world Examples
* **GitHub Actions Flow:**
  1. A developer pushes a change to `main`.
  2. The runner triggers a job to run unit tests.
  3. A security step scans dependencies for vulnerabilities.
  4. If checks pass, it compiles the code, builds a Docker image, pushes it to Docker Hub, and pulls it onto AWS.

---

## 4. Important Pipeline Syntax
### GitHub Actions (`.github/workflows/deploy.yml`)
```yaml
name: Deploy App
on:
  push:
    branches: [ main ]
jobs:
  test-and-build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v4
      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: 18
      - name: Install & Test
        run: |
          npm install
          npm test
```

### Jenkins Declarative Pipeline (`Jenkinsfile`)
```groovy
pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Test') {
            steps {
                sh 'npm install && npm test'
            }
        }
    }
}
```

---

## 5. Interview Questions
### Q1: What is the difference between Continuous Delivery and Continuous Deployment?
* **Continuous Delivery**: Automates the build and test process, pushing artifacts to a repository or staging site. The final deployment to production requires manual human approval (e.g., clicking a button).
* **Continuous Deployment**: Fully automates the process all the way to production. Every code change that passes the automated tests is deployed to customers instantly without human intervention.

### Q2: What is a Webhook, and how is it used in CI/CD?
* A Webhook is an HTTP POST callback trigger. When an event occurs in a Git provider (like a push or pull request), Git sends a payload to the CI/CD server (Jenkins/GitHub Actions) telling it that code has updated. This triggers the build automatically, rather than the build server polling Git constantly.

### Q3: What are Jenkins Agents (or Runners in GitHub Actions)?
* They are helper machines (virtual servers, physical systems, or Docker containers) that run the actual commands specified in pipeline steps. The Jenkins master orchestrates, schedules jobs, and logs output, while the agents do the heavy execution work.

---

## 6. Hands-on Lab: GitHub Actions Lint & Test
1. Create a local project with a simple tests setup:
   ```json
   // package.json
   {
     "name": "cicd-demo",
     "version": "1.0.0",
     "scripts": {
       "test": "echo 'Testing complete. 100% passed!' && exit 0"
     }
   }
   ```
2. Write a GitHub Actions YAML in `.github/workflows/ci.yml`:
   ```yaml
   name: NodeJS CI
   on: [push, pull_request]
   jobs:
     build:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - name: Install dependencies
           run: npm install
         - name: Run unit test
           run: npm test
   ```
3. Commit and push. Observe the pipeline execute under the "Actions" tab on GitHub.

---

## 7. Common Mistakes
* **Hardcoded Secret Tokens:** Putting raw passwords or API keys inside code or pipeline files. Always use **GitHub Actions Secrets** or **Jenkins Credentials Manager**.
* **Missing Build Cache:** Downloading `node_modules` or dependencies from scratch on every run, slowing build times. Use standard actions cache wrappers.

---

## 8. Troubleshooting: Failed Build Pipeline
If your pipeline fails:
1. Examine the raw execution logs. Identify the specific step that exited with a non-zero status.
2. If it is a credential error (e.g. `401 Unauthorized`), check if the credential ID matches the key configured in the pipeline settings.
3. Check the Runner environment. If a tool (like `docker` or `aws`) is missing, ensure it is installed on the build runner or that you are using a Docker agent with that CLI pre-installed.

---

## 9. Mini Project: E2E Pipeline to Docker Hub
Deploy a GitHub Actions workflow that:
1. Checks out repository files.
2. Authenticates to Docker Hub using secrets.
3. Builds the Docker image.
4. Pushes the image tagged with the Git commit hash:
```yaml
name: Build & Release Container

on:
  push:
    branches: [ main ]

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Log in to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
      - name: Build and Push
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ secrets.DOCKER_USERNAME }}/intern-app:${{ github.sha }}
```

---

## 10. Resume Points
* "Designed and built automated CI/CD pipelines using GitHub Actions, reducing application build-to-deploy cycles from 3 hours to 6 minutes."
* "Integrated automated quality gates, including unit tests, into code check-in workflows, boosting deployment reliability."
