# 💻 Jenkins CLI Commands & Pipeline Configuration Files

This document details Jenkins CLI commands (with syntax, options, and production examples), Jenkins filesystem structures under `/var/lib/jenkins/`, and explains declarative Jenkinsfiles line-by-line.

---

## 1. Directory Structure: `/var/lib/jenkins/`

Jenkins stores all configurations, jobs, workspaces, and secrets locally on the controller host filesystem:

```text
/var/lib/jenkins/ (Jenkins Home Directory)
├── config.xml             -> Main system-wide configurations (nodes, ports)
├── plugins/               -> Installed plugin binaries (.hpi files)
├── secrets/               -> System encryption keys (initialAdminPassword)
├── fingerpints/           -> File hash records tracking artifact origins
├── users/                 -> Local user database records
├── workspace/             -> Temporary workspace directories allocated for jobs
└── jobs/                  -> Job definition structures and build histories
    └── prod-api-pipeline/
        ├── config.xml     -> Job configuration settings
        └── builds/        -> Build numbers history and console output logs
```

---

## 2. Configuration Files: Declarative Jenkinsfile

This configuration file defines a multi-stage production pipeline for compiling, testing, and packaging a Node.js application inside a container.

```groovy
pipeline {
    agent { label 'docker-executor' }
    // Line Explanation: Directs Jenkins to schedule this pipeline execution on an agent matching the label 'docker-executor'.

    environment {
        REGISTRY = "myregistry.com"
        APP_NAME = "backend-api"
        IMAGE_TAG = "build-${BUILD_NUMBER}"
    }
    // Line Explanation: Declares environment variables accessible across all stages. ${BUILD_NUMBER} is a built-in variable.

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main', url: 'https://github.com/my-org/repo.git'
            }
        }
        // Line Explanation: Pulls the latest code modifications from the main branch.

        stage('Install Dependencies') {
            steps {
                sh 'npm ci'
            }
        }
        // Line Explanation: Runs a shell command on the agent to install dependencies cleanly.

        stage('Run Unit Tests') {
            steps {
                sh 'npm test'
            }
        }

        stage('Build Image') {
            steps {
                sh "docker build -t ${REGISTRY}/${APP_NAME}:${IMAGE_TAG} ."
            }
        }
        // Line Explanation: Compiles and tags the Docker container image.

        stage('Push to Registry') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'registry-creds', usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
                    sh "echo ${REG_PASS} | docker login ${REGISTRY} -u ${REG_USER} --password-stdin"
                    sh "docker push ${REGISTRY}/${APP_NAME}:${IMAGE_TAG}"
                }
            }
        }
        // Line Explanation: Decrypts registry-creds securely, logs into the registry, and pushes the container image.
    }

    post {
        always {
            cleanWs()
        }
        // Line Explanation: Cleans up the agent node workspace directory after the build concludes, regardless of success or failure.

        success {
            slackSend channel: '#deployments', message: "SUCCESSFUL: Job ${JOB_NAME} Build #${BUILD_NUMBER}"
        }
        // Line Explanation: Sends a notification to Slack if all pipeline stages execute successfully.
    }
}
```

---

## 3. Command Reference Guide: Jenkins CLI

Jenkins features a command-line interface (`jenkins-cli.jar`) to run operations programmatically from script environments.

* **Downloading the CLI jar**:
  ```bash
  wget http://<jenkins-url>:8080/jnlpJars/jenkins-cli.jar
  ```

---

### A. Authentication & Job Controls

#### 1. Running CLI Commands (Basic Syntax)
* **Syntax**: `java -jar jenkins-cli.jar -s <jenkins-url> -auth <user>:<token> <command>`
* **Production Tip**: Authenticate using a Personal Access Token (API Token) instead of raw account passwords.

#### 2. Triggering Build Jobs (`build`)
* **Syntax**: `java -jar jenkins-cli.jar -s <url> -auth <auth> build <job-name> [options]`
* **Common Options**:
  * `-s`: Wait for the build to complete, returning the exit status.
  * `-p <key>=<value>`: Pass build parameters.
* **Command Example**:
  ```bash
  java -jar jenkins-cli.jar -s http://localhost:8080 -auth admin:1122ab33cd build prod-api-pipeline -s -p BRANCH=main
  ```
* **Production Use Case**: Triggering upstream builds from automated scripts.

---

### B. Node & Plugin Administration

#### 3. Listing Active Build Jobs (`list-jobs`)
* **Syntax**: `java -jar jenkins-cli.jar -s <url> -auth <auth> list-jobs`
* **Command Example**:
  ```bash
  java -jar jenkins-cli.jar -s http://localhost:8080 -auth admin:1122ab33cd list-jobs
  ```

#### 4. Installing Plugins (`install-plugin`)
* **Syntax**: `java -jar jenkins-cli.jar -s <url> -auth <auth> install-plugin <plugin-name> [options]`
* **Common Options**:
  * `-restart`: Restart Jenkins automatically after installation completes.
* **Command Example**:
  ```bash
  java -jar jenkins-cli.jar -s http://localhost:8080 -auth admin:1122ab33cd install-plugin git-parameter -restart
  ```
* **Production Use Case**: Automating plugin installations when provisioning new Jenkins controller instances.
