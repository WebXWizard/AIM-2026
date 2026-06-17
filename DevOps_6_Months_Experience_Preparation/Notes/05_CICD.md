# 🛠️ Module 05: CI/CD & Pipeline Automation (Jenkins Focus)

---

## 1. Concept
CI/CD (Continuous Integration and Continuous Deployment) is the practice of automating the building, testing, and deployment of software changes. **Continuous Integration** focuses on automatically building and testing code on every commit. **Continuous Deployment** automates releasing those validated changes to production servers.

```
+-------------+      +-------------+      +-------------+      +-------------+
|  Code Commit| ---> | Build & Lint| ---> | Run Tests   | ---> | Deploy Prod |
|  (Git Push) |      | (Dockerize) |      | (Unit/Integ)|      | (Automated) |
+-------------+      +-------------+      +-------------+      +-------------+
```

---

## 2. Why Companies Use It
* **Rapid Delivery:** Reduces release timelines from months to minutes, enabling faster feature rollouts.
* **Consistency:** Eliminates manual configuration discrepancies on servers.
* **Quality Gates:** Catches bugs and code regressions automatically before they reach staging or production.
* **Audit Logs:** Tracks every release version to specific commits, facilitating easy rollbacks.

---

## 3. Real-world Examples
* **Auto-testing:** A developer merges code to `develop`. A Jenkins webhook automatically triggers unit tests. If they fail, the build turns red and alerts the developer.
* **Auto-packaging:** When code is merged to `main`, the pipeline compiles it, builds a Docker image, tags it with the Git SHA, and pushes it to an image registry.

---

## 4. Important Jenkins Concepts & Syntax
### Jenkins Architecture
Jenkins operates on a **Controller-Agent** model:
* **Controller (Master):** Serves the web dashboard, manages job configurations, monitors execution logs, and coordinates build distributions.
* **Agent:** Lightweight client executables running on separate virtual machines or Docker containers that execute the actual build steps assigned by the controller.

### Jenkinsfile Syntax Example (Declarative)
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
        stage('Build') {
            steps {
                echo "Building application for ${APP_ENV}..."
                sh 'npm install'
            }
        }
        stage('Test') {
            steps {
                sh 'npm test'
            }
        }
    }
}
```

---

## 5. Common Interview Questions
### Q1: Difference between Declarative and Scripted Pipelines?
* **Declarative Pipeline:** Uses a modern, structured, and opinionated syntax. It requires a specific layout (`pipeline {}`, `agent`, `stages`, `steps`) which makes it easier to read and maintain. It includes built-in error checking.
* **Scripted Pipeline:** The legacy syntax based on Apache Groovy scripting. It runs inside a `node {}` block, offers maximum flexibility, but is harder to write and maintain due to loose rules.

### Q2: What are Jenkins Agents, and how do they communicate?
* Agents are machines that run build steps. They communicate with the Jenkins controller using TCP port 50000 (JNLP) or over SSH. Agents allow Jenkins to distribute workloads and run build tasks in isolated environments (such as specific operating systems or Docker containers).

### Q3: How does Jenkins trigger a build automatically when code is pushed to GitHub?
* **Webhooks:** GitHub sends an HTTP POST request payload to the Jenkins endpoint (`http://<jenkins_ip>/github-webhook/`) on a push event. Jenkins parses this payload and starts the configured job.

### Q4: What is a Jenkins Shared Library?
* A Shared Library is a collection of reusable Groovy scripts stored in a separate Git repository. It allows teams to share common pipeline functions and logic across multiple project Jenkinsfiles, keeping individual pipeline code clean and DRY (Don't Repeat Yourself).

---

## 6. Scenario-based Questions
### Scenario 1: Jenkins build failed after a code push. How will you troubleshoot?
1. **Open Console Output:** Navigate to the failed build and check the console logs.
2. **Isolate Failure Stage:** Identify if the failure occurred during compilation, linting, testing, or deployment.
3. **Analyze Exit Codes:**
   * If a test failed, it's a code regression. Report it back to the developers.
   * If it failed with a permission error (e.g. `docker: command not found`), verify that the Jenkins agent has the required tools installed and the `jenkins` user has permissions to run them.

### Scenario 2: Pipeline is stuck in queue. What will you check?
1. **Check Agent Availability:** Go to Jenkins dashboard under "Build Executor Status". Check if agents are offline or busy.
2. **Verify Agent Labels:** Check the pipeline `agent { label 'build-runner' }` directive. Ensure there is an active agent matching that label.
3. **System Resources:** Check if the controller or agents are out of disk space or RAM, causing execution freezes.

---

## 7. Troubleshooting Steps
1. **Diagnose Agent Disconnects:** Inspect agent launch logs under **Manage Jenkins > Nodes**.
2. **Audit Webhook payload:** In GitHub, go to **Repository Settings > Webhooks > Recent Deliveries** to see if payload delivery returned an HTTP 200 success or failed (e.g. 503 Gateway Timeout).
3. **Clean workspace:** If build caches cause compile failures, configure the step to wipe the workspace: `cleanWs()`.

---

## 8. Hands-on Project: CI Build Pipeline
Write a `Jenkinsfile` that builds a NodeJS app and pushes a container:
```groovy
pipeline {
    agent { label 'docker-node' }
    
    stages {
        stage('Prepare') {
            steps {
                cleanWs()
                checkout scm
            }
        }
        stage('Test') {
            steps {
                sh 'npm install'
                sh 'npm test'
            }
        }
        stage('Docker Release') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'docker-hub', usernameVariable: 'USER', passwordVariable: 'PASS')]) {
                    sh "docker build -t ${USER}/my-node-app:${BUILD_NUMBER} ."
                    sh "echo ${PASS} | docker login -u ${USER} --password-stdin"
                    sh "docker push ${USER}/my-node-app:${BUILD_NUMBER}"
                }
            }
        }
    }
}
```

---

## 9. Resume Points
* "Configured automated CI/CD pipelines using Jenkins Declarative syntax, reducing manual release steps and human error."
* "Configured Jenkins distributed build nodes (Agents) over SSH, enabling parallel build task execution."

---

## 10. Common Mistakes
* **Hardcoding API Keys:** Placing plain-text credentials in the Jenkinsfile code. Always store secrets in Jenkins Credentials Manager and access them via `withCredentials`.
* **Running builds on Controller:** Running heavy compilations directly on the Jenkins Controller. If a build crashes or consumes all resources, it takes down the entire Jenkins server. Always delegate builds to agents.
