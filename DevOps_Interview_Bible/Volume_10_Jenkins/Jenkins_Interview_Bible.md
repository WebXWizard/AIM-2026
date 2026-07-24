# 📘 DevOps Interview Bible - Volume 10: Jenkins (60 Questions)

> **Domain:** Jenkins Automation Server, Declarative Pipelines, Shared Libraries, Distributed Architecture & Security  
> **Target Audience:** Junior to Lead DevOps / CI/CD Engineers / SREs  
> **Contents:** 60 Questions, Jenkinsfile Snippets, Architecture Diagrams & Best Practices

---

## 📑 Table of Contents
- [Section 1: Jenkins Architecture & Distributed Build Nodes (Q1 - Q12)](#section-1-jenkins-architecture--distributed-build-nodes-q1---q12)
- [Section 2: Declarative vs Scripted Pipelines & Syntax (Q13 - Q28)](#section-2-declarative-vs-scripted-pipelines--syntax-q13---q28)
- [Section 3: Shared Libraries, Plugins & Credentials (Q29 - Q40)](#section-3-shared-libraries-plugins--credentials-q29---q40)
- [Section 4: Multibranch Pipelines, Webhooks & Docker Integration (Q41 - Q50)](#section-4-multibranch-pipelines-webhooks--docker-integration-q41---q50)
- [Section 5: Production Hardening, Performance & Troubleshooting (Q51 - Q60)](#section-5-production-hardening-performance--troubleshooting-q51---q60)

---

## Section 1: Jenkins Architecture & Distributed Build Nodes (Q1 - Q12)

### Q1: What is Jenkins and why is it used in DevOps CI/CD?
**Answer:**
Jenkins is an open-source automation server written in Java. It automates building, testing, scanning, and deploying software projects across continuous integration and continuous delivery (CI/CD) pipelines.

---

### Q2: Explain Jenkins Controller (Master) vs Agent (Slave) Architecture.
**Answer:**

```text
[ Jenkins Controller (Master) ] ---> Stores Config, Manages UI, Schedules Builds, Dispatches Jobs
              |
              +---(SSH / Inbound JNLP Agent)---> [ Agent 1 (Linux Worker) ]
              +---(SSH / Inbound JNLP Agent)---> [ Agent 2 (Windows Worker) ]
              +---(Kubernetes Plugin) ---------> [ Agent 3 (K8s Dynamic Pod) ]
```

* **Jenkins Controller (Master):** Serves the web UI, parses `Jenkinsfile` definitions, manages build configurations, stores credentials, and dispatches build jobs. **Never execute heavy build jobs directly on the Controller!**
* **Jenkins Agent (Worker/Slave):** Executes actual build steps (compiling code, running unit tests, building Docker images) and reports progress back to Controller.

---

### Q3: What are connection protocols between Controller and Agents (SSH vs Inbound JNLP)?
**Answer:**
* **SSH Launch Agent:** Controller initiates an SSH connection to target agent host and starts `agent.jar`.
* **Inbound Agent (JNLP/TCP):** Agent host initiates outbound TCP/JNLP connection to Controller (Used when agents reside behind firewalls or in private VPCs).

---

### Q4: What is Dynamic Kubernetes Cloud Agents in Jenkins?
**Answer:**
Uses the **Jenkins Kubernetes Plugin**. When a build job triggers, Jenkins automatically provisions an ephemeral Kubernetes Pod as a build agent, runs the job, and destroys the pod immediately upon completion!

```groovy
pipeline {
    agent {
        kubernetes {
            yaml '''
apiVersion: v1
kind: Pod
spec:
  containers:
  - name: maven
    image: maven:3.8-openjdk-11
    command: ['cat']
    tty: true
'''
        }
    }
    stages {
        stage('Build') {
            steps {
                container('maven') {
                    sh 'mvn clean package'
                }
            }
        }
    }
}
```

---

### Q5: What is Executors in Jenkins?
**Answer:**
An Executor is a computational slot for execution of a build job on a node. Number of executors per node usually matches available CPU cores.

---

### Q6: What is JENKINS_HOME directory?
**Answer:**
The central directory on the Controller storing all Jenkins configurations, build logs, plugin binaries, user accounts, and secret stores (default: `/var/jenkins_home`).

---

### Q7: How do you back up a Jenkins Controller server?
**Answer:**
Back up the `/var/jenkins_home` directory (specifically `config.xml`, `jobs/`, `plugins/`, `secrets/`, `users/`).
*Tools:* Use ThinBackup plugin or automated S3 backup scripts.

---

### Q8: What is Jenkins Configuration as Code (JCasC)?
**Answer:**
Allows defining the entire Jenkins Controller configuration (plugins, security, cloud agents, credentials) declaratively in a YAML file (`jenkins.yaml`), eliminating manual GUI configuration.

---

### Q9: What is `agent { label 'docker-runner' }`?
**Answer:**
Directs Jenkins to route execution of a job to an agent node tagged with the label `docker-runner`.

---

### Q10: What is Jenkins Pipeline Plugin?
**Answer:**
A suite of plugins allowing users to write continuous delivery pipelines as code stored directly in Git repositories via a `Jenkinsfile`.

---

### Q11: What is `JENKINS_URL` and why must it be configured correctly?
**Answer:**
The primary URL of the Jenkins Controller instance used by agents, webhooks, and email notifications to link back to the server.

---

### Q12: Why shouldn't you run build jobs on the Jenkins Controller node?
**Answer:**
Executing un-sandboxed code on the Controller allows malicious or buggy builds to access `/var/jenkins_home`, read plaintext credentials, or exhaust Controller CPU/RAM, crashing the entire CI/CD infrastructure!

---

## Section 2: Declarative vs Scripted Pipelines & Syntax (Q13 - Q28)

### Q13: Compare Declarative vs Scripted Pipelines in Jenkins.
**Answer:**

```text
Declarative: Strict, structured, easy-to-read syntax (RECOMMENDED).
Scripted:    Groovy-based procedural code offering maximum flexibility.
```

| Feature | Declarative Pipeline | Scripted Pipeline |
| :--- | :--- | :--- |
| **Syntax Block** | Starts with `pipeline { ... }` | Starts with `node { ... }` |
| **Structure** | Strict, structured layout | Free-form Apache Groovy code |
| **Error Handling** | Built-in `post` blocks | Groovy `try-catch-finally` blocks |
| **Learning Curve**| Low (Standardized) | High (Requires Groovy knowledge) |

---

### Q14: Write a complete production Declarative `Jenkinsfile`.
**Answer:**

```groovy
pipeline {
    agent any

    options {
        timeout(time: 1, unit: 'HOURS')
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
    }

    environment {
        APP_NAME = 'my-web-app'
        REGISTRY = '123456789012.dkr.ecr.us-east-1.amazonaws.com'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build & Test') {
            steps {
                sh 'npm ci'
                sh 'npm test'
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    dockerImage = docker.build("${REGISTRY}/${APP_NAME}:${BUILD_NUMBER}")
                }
            }
        }

        stage('Deploy to Staging') {
            steps {
                sh './deploy.sh staging'
            }
        }
    }

    post {
        always {
            cleanWs()
        }
        success {
            echo 'Pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed!'
        }
    }
}
```

---

### Q15: Explain the main directives inside a Declarative Pipeline.
**Answer:**
* `agent`: Defines where the pipeline or stage executes.
* `stages`: Encloses one or more `stage` steps.
* `steps`: Encloses individual bash commands or actions.
* `post`: Executed after stages complete (`always`, `success`, `failure`, `changed`).
* `environment`: Sets key-value environment variables.
* `options`: Configures pipeline-level settings (`timeout`, `retry`, `buildDiscarder`).

---

### Q16: What is the `post` block in Declarative Pipelines?
**Answer:**
Defines cleanup or notification actions that run automatically at the end of a pipeline execution:
* `always`: Executes regardless of build outcome.
* `success`: Executes ONLY if build succeeds.
* `failure`: Executes ONLY if build fails.
* `cleanup`: Runs last after all other post conditions.

---

### Q17: How do you configure a Manual Approval step in Jenkins?
**Answer:**
Use the `input` step:

```groovy
stage('Deploy to Production') {
    steps {
        input message: 'Approve deployment to Production?', ok: 'Deploy'
        sh './deploy.sh production'
    }
}
```

---

### Q18: How do you handle Parallel Execution in Jenkinsfile?
**Answer:**

```groovy
stage('Parallel Testing') {
    parallel {
        stage('Unit Tests') {
            steps { sh 'npm run test:unit' }
        }
        stage('Integration Tests') {
            steps { sh 'npm run test:integration' }
        }
    }
}
```

---

### Q19: How do you set Parameterized Builds in a Jenkinsfile?
**Answer:**

```groovy
pipeline {
    agent any
    parameters {
        string(name: 'ENVIRONMENT', defaultValue: 'staging', description: 'Deployment Target')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Execute Tests?')
        choice(name: 'REGION', choices: ['us-east-1', 'eu-west-1'], description: 'AWS Region')
    }
    stages {
        stage('Deploy') {
            steps {
                echo "Deploying to ${params.ENVIRONMENT} in ${params.REGION}"
            }
        }
    }
}
```

---

### Q20: What is `script` block inside a Declarative Pipeline?
**Answer:**
Allows embedding procedural Groovy code (loops, `if-else` logic, try-catch) inside a Declarative `steps` block.

---

### Q21: What is `stash` and `unstash` in Jenkins Pipelines?
**Answer:**
* `stash`: Saves workspace files from one agent node.
* `unstash`: Restores stashed files to another agent node later in the pipeline.

---

### Q22: What is `cleanWs()`?
**Answer:**
Wipes the workspace directory on the build agent host to ensure subsequent builds start with a clean slate.

---

### Q23: How do you configure build timeouts in Jenkins?
**Answer:**
```groovy
options {
    timeout(time: 30, unit: 'MINUTES')
}
```

---

### Q24: What is `when` directive in Declarative Pipelines?
**Answer:**
Controls conditional stage execution:

```groovy
stage('Deploy to Prod') {
    when {
        branch 'main'
    }
    steps {
        sh './deploy_prod.sh'
    }
}
```

---

### Q25: What is `buildDiscarder` and why is it mandatory?
**Answer:**
Configures automatic log and artifact deletion (e.g. `buildDiscarder(logRotator(numToKeepStr: '20'))`) to prevent `/var/jenkins_home` disk filling up!

---

### Q26: How do you trigger another Jenkins job from a pipeline?
**Answer:**
```groovy
build job: 'downstream-deploy-job', parameters: [string(name: 'TAG', value: 'v1.0.0')]
```

---

### Q27: How do you execute steps inside a custom Docker container in a Jenkinsfile?
**Answer:**
```groovy
agent {
    docker {
        image 'node:18-alpine'
    }
}
```

---

### Q28: What is `checkout scm`?
**Answer:**
Automatically checks out the exact source code revision and branch that triggered the pipeline.

---

## Section 3: Shared Libraries, Plugins & Credentials (Q29 - Q40)

### Q29: What is a Jenkins Shared Library?
**Answer:**
A reusable repository of Groovy code shared across multiple team `Jenkinsfiles` to enforce standard pipeline steps and eliminate duplicate code across microservices.

---

### Q30: Directory structure of a Jenkins Shared Library repository.
**Answer:**

```text
my-shared-library/
├── src/                # Object-Oriented Groovy class code (org/mycompany/Utils.groovy)
├── vars/               # Custom global step functions (buildDockerImage.groovy)
└── resources/          # Static template files (JSON/YAML)
```

---

### Q31: How do you load and call a Shared Library in a `Jenkinsfile`?
**Answer:**

```groovy
@Library('my-shared-library@v1.0') _

pipeline {
    agent any
    stages {
        stage('Build') {
            steps {
                // Call custom global step defined in vars/buildDocker.groovy:
                buildDocker(imageName: 'my-app', tag: 'v1.0')
            }
        }
    }
}
```

---

### Q32: How does Jenkins securely manage Credentials?
**Answer:**
Credentials stored centrally in Jenkins Credentials Manager (encrypted on disk).
Types: Secret text, Username/Password, SSH Keys, Secret File, AWS Credentials.

---

### Q33: How do you bind Credentials inside a `Jenkinsfile` safely?
**Answer:**
Use `withCredentials` block or `credentials()` wrapper:

```groovy
environment {
    AWS_CREDS = credentials('aws-prod-secret-id')
}
steps {
    withCredentials([usernamePassword(credentialsId: 'db-creds', passwordVariable: 'DB_PASS', usernameVariable: 'DB_USER')]) {
        sh 'python3 db_migrate.py'
    }
}
```

---

### Q34: How do you install plugins in Jenkins?
**Answer:**
1. GUI: **Manage Jenkins $\rightarrow$ Plugins $\rightarrow$ Available Plugins**.
2. CLI / JCasC: List plugin IDs in `plugins.txt` and install via plugin manager tool.

---

### Q35: Top 10 Must-Have Jenkins Plugins for DevOps.
**Answer:**
1. **Pipeline Plugin:** Pipeline as code engine.
2. **Git / GitHub Plugin:** SCM integration.
3. **Docker Pipeline:** Container agent execution.
4. **Kubernetes Plugin:** Dynamic pod scaling agents.
5. **Credentials Binding:** Secure secret handling.
6. **Blue Ocean:** Modern visual pipeline UI.
7. **Slack Notification:** Team chat alerts.
8. **SonarQube Scanner:** Static code quality metrics.
9. **Role-based Authorization Strategy:** Granular RBAC.
10. **Configuration as Code (JCasC):** YAML controller config.

---

### Q36: How do you handle plugin dependency conflicts in Jenkins?
**Answer:**
Restart Jenkins, update core Jenkins WAR file, and update parent plugins first before updating dependent plugins.

---

### Q37: What is Blue Ocean in Jenkins?
**Answer:**
A modernized visual user interface for Jenkins Pipelines that simplifies visual pipeline debugging and stage execution tracing.

---

### Q38: How do you pass AWS temporary IAM roles to Jenkins agents without long-lived keys?
**Answer:**
Attach an **IAM Role** directly to the EC2 host / K8s service account running the Jenkins agent (using `aws-adfs` or instance profiles).

---

### Q39: What is `vars/` directory in Shared Libraries used for?
**Answer:**
Contains `.groovy` scripts exposing global custom steps callable directly inside pipelines (e.g. `vars/sendSlackNotification.groovy`).

---

### Q40: What is `@NonCPS` annotation in Groovy code for Jenkins?
**Answer:**
Tells Jenkins pipeline engine NOT to persist state for a specific method execution, allowing complex Groovy loops and regex methods to execute fast without serialization errors.

---

## Section 4: Multibranch Pipelines, Webhooks & Docker Integration (Q41 - Q50)

### Q41: What is a Multibranch Pipeline in Jenkins?
**Answer:**
Automatically scans a Git repository, discovers all branches containing a `Jenkinsfile`, and automatically provisions a dedicated pipeline job for each branch!

---

### Q42: How does GitHub Webhook trigger a Jenkins Job automatically?
**Answer:**
1. Configure GitHub Webhook URL: `https://jenkins.example.com/github-webhook/`.
2. Developer pushes code to GitHub.
3. GitHub sends HTTP POST payload to Jenkins.
4. Jenkins triggers matching job / Multibranch Pipeline scan instantly.

---

### Q43: How do you build and push Docker images natively inside a `Jenkinsfile`?
**Answer:**

```groovy
stage('Build & Push Docker') {
    steps {
        script {
            docker.withRegistry('https://123456.dkr.ecr.us-east-1.amazonaws.com', 'ecr:us-east-1:aws-creds') {
                def customImage = docker.build("my-app:${BUILD_NUMBER}")
                customImage.push()
            }
        }
    }
}
```

---

### Q44: What is Docker-in-Docker (DinD) vs Mounting Docker Socket (`docker.sock`) in Jenkins agents?
**Answer:**
* **DinD:** Runs isolated Docker daemon inside a container. Requires `--privileged` mode.
* **Docker Socket Mount:** Mounts host `/var/run/docker.sock` into agent container, allowing agent to spawn sibling containers on host.

---

### Q45: How do you build PR preview branches in Multibranch Pipelines?
**Answer:**
Configure GitHub Branch Source plugin to discover Pull Requests, building PR code and commenting build status back to GitHub.

---

### Q46: What is `Jenkinsfile` validation tool?
**Answer:**
Validate via CLI using SSH or HTTP API:
```bash
curl -X POST -F "jenkinsfile=<Jenkinsfile" https://jenkins.example.com/pipeline-model-converter/validate
```

---

### Q47: How do you handle SonarQube Code Quality Gates in a Jenkins Pipeline?
**Answer:**

```groovy
stage('SonarQube Analysis') {
    steps {
        withSonarQubeEnv('MySonarServer') {
            sh 'mvn sonar:sonar'
        }
    }
}

stage('Quality Gate') {
    steps {
        timeout(time: 5, unit: 'MINUTES') {
            waitForQualityGate abortPipeline: true
        }
    }
}
```

---

### Q48: What is `currentBuild.result` variable?
**Answer:**
Gets or sets current build status (`SUCCESS`, `UNSTABLE`, `FAILURE`, `ABORTED`).

---

### Q49: How do you send Slack notifications on pipeline failure?
**Answer:**
```groovy
post {
    failure {
        slackSend channel: '#devops-alerts', color: 'danger', message: "BUILD FAILED: Job ${env.JOB_NAME} [${env.BUILD_NUMBER}]"
    }
}
```

---

### Q50: How do you run steps on a specific branch only in Multibranch Pipelines?
**Answer:**
```groovy
when {
    branch 'main'
}
```

---

## Section 5: Production Hardening, Performance & Troubleshooting (Q51 - Q60)

### Q51: Top 6 Security Hardening Steps for Production Jenkins Controller.
**Answer:**
1. **Disable Anonymous Read Access:** Enforce authentication.
2. **Never Run Jobs on Controller:** Set Controller executors to `0`.
3. **Use Role-Based Access Control (RBAC):** Grant fine-grained permissions via Role-Strategy Plugin.
4. **Enforce HTTPS / TLS:** Put Nginx Reverse Proxy in front of Jenkins.
5. **Restrict Agent-to-Controller Access:** Enable Agent-to-Master Security Subsystem.
6. **Automate Security Patching:** Keep Jenkins core WAR and plugins updated.

---

### Q52: Production Outage 1: Jenkins Controller runs out of disk space (`JENKINS_HOME` full).
**Answer:**
* **Cause:** Retaining thousands of old build logs and binary artifacts (`.jar`, `.war`).
* **Fix:** Enforce `buildDiscarder` on all jobs, compress old logs, and store build artifacts in Nexus / JFrog Artifactory / S3 instead of Jenkins!

---

### Q53: Production Outage 2: Jenkins UI is unresponsive due to High Java Garbage Collection (GC) pauses.
**Answer:**
* **Cause:** Insufficient JVM Heap size memory.
* **Fix:** Tune Java Heap arguments in `/etc/default/jenkins`:
  `-Xms4g -Xmx8g -XX:+UseG1GC`

---

### Q54: Production Outage 3: Build hangs indefinitely on a step.
**Answer:**
* **Cause:** Script waiting for interactive terminal input (e.g. `sudo` password or `[y/n]` prompt).
* **Fix:** Pass non-interactive flags (`apt-get install -y`) and set strict pipeline `timeout(time: 30, unit: 'MINUTES')`.

---

### Q55: How do you tune Jenkins Garbage Collection for high scale?
**Answer:**
Use G1GC garbage collector with max pause time target:
`-XX:+UseG1GC -XX:MaxGCPauseMillis=100`

---

### Q56: What is Jenkins Matrix Authorization Strategy?
**Answer:**
Assigns specific permissions (Job Read, Job Build, Credentials View) per user or group across individual views and matrix tables.

---

### Q57: How do you migrate a Jenkins Controller to a new server?
**Answer:**
1. Install identical Jenkins WAR version on new host.
2. Copy `/var/jenkins_home` (including `secrets/` and `config.xml`) to new host.
3. Start Jenkins service on new host.

---

### Q58: What is `org.jenkinsci.plugins.scriptsecurity.sandbox.RejectedAccessException` error?
**Answer:**
Script Security plugin blocked an unapproved Groovy method invocation in a script.
* Fix: Go to **Manage Jenkins $\rightarrow$ In-process Script Approval** and approve the method signature.

---

### Q59: How do you check active threads and thread dumps on Jenkins Controller?
**Answer:**
Navigate to `https://jenkins.example.com/threadDump` to inspect hanging threads.

---

### Q60: Top 10 Master Commands Cheatsheet for Jenkins.
**Answer:**

```bash
# 1. Restart Jenkins Service
sudo systemctl restart jenkins

# 2. Check Service Status
sudo systemctl status jenkins

# 3. View System Log
sudo tail -f /var/log/jenkins/jenkins.log

# 4. Run Jenkins CLI
java -jar jenkins-cli.jar -s https://jenkins.example.com/ -auth admin:pass list-jobs

# 5. Safe Restart (Waits for builds to complete)
# Access URL: https://jenkins.example.com/safeRestart

# 6. Quiet Down (Block new builds from starting)
# Access URL: https://jenkins.example.com/quietDown

# 7. Cancel Quiet Down
# Access URL: https://jenkins.example.com/cancelQuietDown

# 8. Check Jenkins Home Disk Space
df -h /var/jenkins_home

# 9. Dump Controller Threads
# Access URL: https://jenkins.example.com/threadDump

# 10. Generate Secret Encryption Key (Jenkins CLI)
# Access via Credentials Store Settings
```
