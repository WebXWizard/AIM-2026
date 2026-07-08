# ❓ Chapter 6 Interview Questions: Jenkins Mastery

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the difference between Declarative and Scripted Pipelines in Jenkins?
**Answer**:
* **Declarative Pipeline**: The modern syntax. It has a rigid, pre-defined structure starting with `pipeline {}`. It is easier to read, has built-in syntax validation, supports stages, post-actions, and agent declarations directly.
* **Scripted Pipeline**: The legacy syntax. It has a loose structure starting with `node {}` and executes like standard Groovy scripts. It offers more programming flexibility but is harder to read, maintain, and secure.

#### Q2. What is the difference between a Jenkins Controller (Master) and a Jenkins Agent (Slave)?
**Answer**:
* **Controller**: The central brain. It runs the Web GUI, processes user requests, triggers builds, manages plugins, schedules tasks, and coordinates agents. It does *not* execute build steps in production.
* **Agent**: Dedicated worker machines configured to run the actual build steps, shell commands, compile processes, and tests scheduled by the controller.

---

### B. Intermediate Level

#### Q3. Explain the difference between `sh` step options in pipelines, and how credentials are kept secure.
**Answer**:
We secure credentials using the `withCredentials` wrapper, which injects variables securely:
```groovy
withCredentials([string(credentialsId: 'my-token', variable: 'SECRET_TOKEN')]) {
    sh 'curl -H "Authorization: Bearer $SECRET_TOKEN" https://api.com'
}
```
* **Security Mechanics**: Jenkins binds the decrypted password value to the environment variable `SECRET_TOKEN` specifically for that step block, masking any console output matches with asterisks (`****`) to prevent exposure in logs.

#### Q4. Explain the difference between Polling SCM and Webhook triggers.
**Answer**:
* **Polling SCM (Source Control Management)**: Jenkins queries the Git repository at scheduled intervals (e.g. every 5 minutes) to check for new commits. This is resource-intensive and delays build triggers.
* **Webhook Triggers**: The preferred way. When a developer pushes code, GitHub sends an immediate HTTP POST request to Jenkins (`/github-webhook/`), triggering the pipeline instantly without server polling overhead.

---

### C. Advanced Level

#### Q5. What are Shared Libraries in Jenkins and why do we use them?
**Answer**: Shared Libraries allow teams to share reusable Groovy code across multiple Jenkinsfile pipelines:
1. **DRY Principle**: Avoid duplicating identical stages (like Trivy security scans or Docker login scripts) in 50 different microservice Jenkinsfiles.
2. **Centralized Updates**: If a deployment command changes, updating the shared library updates all pipelines instantly.
3. **Format**: Kept in a dedicated Git repository under `src/` and `vars/` directories, and loaded at the top of a Jenkinsfile using:
   ```groovy
   @Library('my-shared-library') _
   ```

#### Q6. How do you configure Jenkins for High Availability and horizontal scalability?
**Answer**: Jenkins is monolithic at the controller level (you cannot run multiple controllers in write mode against the same filesystem). We scale horizontally by:
1. **Separating Execution**: Offloading 100% of build work to dynamically provisioned agents (using Kubernetes agents or ephemeral AWS EC2 agents via the EC2 plugin).
2. **Controller Backups**: Automating backups of the `/var/lib/jenkins/` configuration (excluding workspaces and builds) to external NFS storage or AWS EFS.
3. **Deploying on Kubernetes**: Running the Jenkins Controller inside a StatefulSet in Kubernetes, enabling automatic rescheduling if the node fails.

---

### D. HR & Scenario Level

#### Q7. A build pipeline fails due to a network timeout during the 'npm install' stage. How do you secure the pipeline to handle transient failures?
**Answer**: I configure timeouts and retries at the step or stage level in the Jenkinsfile:
```groovy
stage('Install Dependencies') {
    steps {
        retry(3) {
            timeout(time: 10, unit: 'MINUTES') {
                sh 'npm ci'
            }
        }
    }
}
```
* **Explanation**: If a temporary network glitch drops the connection, Jenkins retries the step up to 3 times before failing the stage. The `timeout` ensures the build doesn't hang indefinitely if npm locks.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which tag serves as the root wrapper for Declarative Jenkinsfile pipelines?
   * A) `node`
   * B) `pipeline` (Correct)
   * C) `stages`
   * D) `agent`
2. How does a Jenkins Controller securely connect to standard Linux Agents?
   * A) JNLP
   * B) SSH (Correct)
   * C) HTTP
   * D) FTP
3. Which directory under `/var/lib/jenkins/` stores installed plugins?
   * A) `/workspace`
   * B) `/jobs`
   * C) `/plugins` (Correct)
   * D) `/secrets`
4. Which pipeline block executes cleanup actions regardless of build outcomes?
   * A) `always` (Correct)
   * B) `success`
   * C) `failure`
   * D) `cleanup`
5. How do you mask decrypted passwords in Jenkins console logs?
   * A) `echo pass`
   * B) `withCredentials` (Correct)
   * C) `set +x`
   * D) `secretText`
6. Which trigger method is most efficient for launching builds after commits?
   * A) Poll SCM
   * B) Webhook trigger (Correct)
   * C) Manual trigger
   * D) Scheduled cron
7. What is the binary CLI tool used to manage Jenkins programmatically?
   * A) `jenkins-daemon`
   * B) `jenkins-cli.jar` (Correct)
   * C) `dockerd`
   * D) `kubectl`
8. How do you import custom shared libraries into a Jenkinsfile?
   * A) `@Library` (Correct)
   * B) `import lib`
   * C) `include shared`
   * D) `load library`
9. What block defines where the build executor thread runs?
   * A) `stages`
   * B) `steps`
   * C) `agent` (Correct)
   * D) `environment`
10. Which directory contains build console output logs?
    * A) `/var/lib/jenkins/workspace/`
    * B) `/var/lib/jenkins/jobs/<job-name>/builds/` (Correct)
    * C) `/var/log/jenkins/`
    * D) `/etc/jenkins/`

### B. 10 Theory Questions
1. Describe the difference between Continuous Integration and Continuous Deployment.
2. Explain the purpose of the `agent { none }` setting in multi-stage builds.
3. What is the role of the `remoting.jar` file on agent nodes?
4. Explain how Jenkins plugins extend the platform's core features.
5. Describe how credentials are encrypted and stored in Jenkins.
6. What are Parameterized Builds and how are parameters passed?
7. Explain the difference between `success`, `failure`, and `unstable` build states.
8. Describe the benefits of running Jenkins agents inside Kubernetes pods.
9. Explain what the Jenkins script console is and how administrators use it.
10. How does the Jenkins Blue Ocean interface simplify pipeline visualization?

### C. 10 Practical Terminal Tasks
1. Download the Jenkins CLI jar from a running controller instance.
2. Trigger a build for job `api-deploy` using the CLI.
3. Fetch the initial admin unlock password file.
4. List all active build jobs via the Jenkins CLI.
5. Write a Jenkinsfile snippet using `sh` to print env variables.
6. Install the "blueocean" plugin using the CLI.
7. Safely restart the Jenkins controller using the CLI.
8. Locate console logs for build #12 of job `test-job`.
9. Set a global environment variable `DB_HOST` in a pipeline block.
10. Clean the workspace directory at the end of a pipeline step.

### D. 5 Scenario Questions
1. **Scenario**: A build job fails during checkout with a `Git authentication failed` error. How do you debug and resolve this?
2. **Scenario**: Your Jenkins controller node runs out of disk space due to historical logs. How do you limit build log retention?
3. **Scenario**: A developer complains that their pipeline is stuck in "Pending - waiting for next available executor". How do you troubleshoot agent allocations?
4. **Scenario**: You want to deploy a pipeline that requires manual approval from a QA lead before executing the deployment stage. How do you write this check?
5. **Scenario**: The Jenkins server is rebooted, and all credentials and jobs are gone. Why does this occur and how do you configure persistence?
