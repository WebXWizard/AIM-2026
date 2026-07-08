# 🧪 Chapter 6 Labs: CI/CD Pipelines & Jenkinsfile Automation

Hands-on exercises to build declarative pipelines, automate testing gates, and manage workspace cleanup schedules.

---

## 🛠️ Lab 1: Writing a Multi-Stage Declarative Pipeline

### Goal
Configure a declarative Jenkinsfile that pulls code from a repository, simulates a test suite, compiles build artifacts, and handles execution status notifications.

---

### Step-by-Step Instructions

#### Step 1: Create a mock Git repository locally
1. Initialize a test repository:
   ```bash
   mkdir -p /tmp/jenkins-git-lab
   cd /tmp/jenkins-git-lab
   git init
   ```
2. Create a basic index file:
   ```html
   <!-- index.html -->
   <h1>Build #1.0.0</h1>
   ```
3. Commit the file:
   ```bash
   git add index.html
   git commit -m "initial: add website index"
   ```

#### Step 2: Write the Jenkinsfile
Create a file named `Jenkinsfile` in the root of `/tmp/jenkins-git-lab/`:
```groovy
pipeline {
    agent any

    environment {
        DEPLOY_TARGET = "staging"
    }

    stages {
        stage('Initialize') {
            steps {
                echo "Starting build lifecycle for target: ${DEPLOY_TARGET}"
                sh 'printenv'
            }
        }

        stage('Simulate Tests') {
            steps {
                echo "Running unit test suites..."
                // Simulate test commands
                sh 'sleep 3'
                echo "All tests passed successfully!"
            }
        }

        stage('Build & Package') {
            steps {
                echo "Compiling build archives..."
                sh 'tar -czf website.tar.gz index.html'
                archiveArtifacts artifacts: 'website.tar.gz', followSymlinks: false
            }
        }
    }

    post {
        always {
            echo "Pipeline run completed."
        }
        success {
            echo "BUILD SUCCESSFUL! Notifying release streams..."
        }
        failure {
            echo "BUILD FAILED! Alerting developers..."
        }
    }
}
```
Commit the Jenkinsfile:
```bash
git add Jenkinsfile
git commit -m "ci: add declarative jenkinsfile pipeline"
```

#### Step 3: Configure the Pipeline Job in Jenkins GUI
1. Open Jenkins Console (`http://localhost:8080`).
2. Click **New Item** -> Name it `test-pipeline` -> Select **Pipeline** -> Click **OK**.
3. Scroll down to **Pipeline** section:
   * Definition: Select **Pipeline script from SCM**.
   * SCM: Select **Git**.
   * Repository URL: Enter `/tmp/jenkins-git-lab` (points to your local git folder).
   * Branch Specifier: `*/master` or `*/main` (check your git branch).
4. Click **Save**.
5. Click **Build Now** to trigger the run!
6. Open **Console Output** to verify execution.

---

## 🛠️ Lab 2: Setting up Credentials and Secured API Integrations

### Goal
Configure SSH Credentials in Jenkins and decrypt them securely during build execution.

---

### Step-by-Step Instructions

#### Step 1: Add Credentials in Jenkins GUI
1. From Jenkins home, click **Manage Jenkins** -> **Credentials** -> **System** -> **Global credentials**.
2. Click **Add Credentials**.
3. Kind: Select **Secret text**.
4. Scope: Global.
5. Secret: Enter `my_super_secret_api_token_123`.
6. ID: Enter `api-auth-token`.
7. Click **Create**.

#### Step 2: Use Credentials in a Pipeline
Update your Jenkinsfile to bind this token securely:
```groovy
pipeline {
    agent any
    stages {
        stage('Authenticate API') {
            steps {
                withCredentials([string(credentialsId: 'api-auth-token', variable: 'API_TOKEN')]) {
                    // Safe execution
                    sh 'echo "API Token is loaded securely"'
                    // Jenkins masks the output automatically
                    sh 'echo "Token: ${API_TOKEN}"' 
                }
            }
        }
    }
}
```
*Run the job and confirm the console output prints `Token: ****` instead of the raw value.*
