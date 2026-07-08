# 📋 Jenkins Revision Notes & Cheat Sheet

A concise quick-reference resource containing Jenkins directories, CLI commands, and declarative Jenkinsfile structures.

---

## 1. Quick Revision Notes

* **CI/CD Goal**: Automate test verification on commits (CI) and package artifact delivery to production registries (CD).
* **Distributed Nodes**: The Controller schedules builds and serves the GUI; Agent nodes execute compile tasks.
* **Workspace Isolation**: Workspaces reside under `/var/lib/jenkins/workspace/` on the worker nodes.
* **Declarative Pipeline**: Structured blocks using `pipeline { agent any; stages { ... } }`.
* **Shared Libraries**: Groovy repository libraries containing code reused across multiple pipelines (prefixed with `@Library`).

---

## 2. Declarative Jenkinsfile Syntax Template

```groovy
pipeline {
    agent { label 'node-label' }
    
    triggers {
        cron('H/15 * * * *') // Trigger every 15 minutes
        githubPush()         // Trigger on git push
    }
    
    parameters {
        string(name: 'DEPLOY_ENV', defaultValue: 'dev', description: 'Target Env')
        booleanParam(name: 'CLEAN_BUILD', defaultValue: true, description: 'Force Clean')
    }
    
    stages {
        stage('Initialize') {
            steps {
                echo "Deploying to env: ${params.DEPLOY_ENV}"
            }
        }
    }
    
    post {
        always {
            cleanWs()
        }
    }
}
```

---

## 3. CLI Commands Reference

* **Trigger Build**:
  ```bash
  java -jar jenkins-cli.jar -s <url> -auth <user>:<token> build <job-name> -s
  ```
* **List Jobs**:
  ```bash
  java -jar jenkins-cli.jar -s <url> -auth <user>:<token> list-jobs
  ```
* **Install Plugin**:
  ```bash
  java -jar jenkins-cli.jar -s <url> -auth <user>:<token> install-plugin <name> -restart
  ```
* **Safe Restart**:
  ```bash
  java -jar jenkins-cli.jar -s <url> -auth <user>:<token> safe-restart
  ```

---

## 4. Summary

Jenkins is the leading automation server for orchestrating software delivery pipelines. Its rich plugin ecosystem, distributed executor agents, and declarative Pipeline-as-Code definitions make it highly scalable for enterprise deployments.
