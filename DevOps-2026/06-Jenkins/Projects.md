# 💻 Chapter 6 Projects: Docker Integrations & Shared Libraries

This document details a mini project (Dockerized Build Pipeline) and an assignment (Jenkins Shared Libraries creation).

---

## 🚀 Mini Project: Docker-in-Jenkins Build Pipeline

### Objective
Create a declarative Jenkinsfile that runs a complete containerized compilation pipeline:
1.  Pulls code from a Git repository.
2.  Launches a temporary Docker container to run test suites.
3.  Builds the final Nginx container image.
4.  Pushes the compiled image to a private docker registry.

### Project Files

#### 1. Setup the project files
1. Create a workspace:
   ```bash
   mkdir -p /tmp/jenkins-docker-project
   cd /tmp/jenkins-docker-project
   ```
2. Create Nginx index placeholder:
   ```html
   <!-- index.html -->
   <h1>Production Stack</h1>
   ```
3. Create `Dockerfile`:
   ```dockerfile
   FROM nginx:alpine
   COPY index.html /usr/share/nginx/html/
   ```

#### 2. Create the pipeline (`Jenkinsfile`)
```groovy
pipeline {
    agent { label 'docker-node' }

    environment {
        REGISTRY = "localhost:5000"
        IMAGE_NAME = "prod-web"
        IMAGE_TAG = "v${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout Code') {
            steps {
                checkout scm
            }
        }

        stage('Linter Analysis') {
            steps {
                // Run Dockerfile linting using temporary container
                sh 'docker run --rm -v $(pwd):/apps hadolint/hadolint hadolint /apps/Dockerfile || true'
            }
        }

        stage('Compile & Tag') {
            steps {
                sh "docker build -t ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Publish Image') {
            steps {
                sh "docker push ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }
    }

    post {
        always {
            sh "docker rmi ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG} || true"
            cleanWs()
        }
    }
}
```

---

## 📝 Assignment: Reusable Shared Library Creation

### Task Description
Configure a custom Shared Library repository `jenkins-shared-library` to standardize slack notifications:

1.  Create a folder structure:
    ```text
    jenkins-shared-library/
    └── vars/
        └── notifySlack.groovy
    ```
2.  Write `vars/notifySlack.groovy` script:
    ```groovy
    def call(String status) {
        def color = (status == 'SUCCESS') ? '#00FF00' : '#FF0000'
        slackSend channel: '#ci-alerts',
                  color: color,
                  message: "BUILD ${status}: Job '${env.JOB_NAME}' Build #${env.BUILD_NUMBER} (${env.BUILD_URL})"
    }
    ```
3.  Register the library in Jenkins GUI under Global Pipelines.
4.  Write a test `Jenkinsfile` calling this library:
    ```groovy
    @Library('my-shared-library') _
    pipeline {
        agent any
        stages {
            stage('Execution') {
                steps {
                    echo "Deploying..."
                }
            }
        }
        post {
            always {
                notifySlack(currentBuild.currentResult)
            }
        }
    }
    ```

### Submission Guidelines
Submit your shared library Groovy script code and a screenshot or console log output showing the library load path during pipeline execution.
