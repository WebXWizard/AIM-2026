# Module 7: CI/CD - 01: GitHub Actions & Jenkins

This module covers Continuous Integration and Continuous Delivery (CI/CD) pipelines, workflow runners, GitHub Actions syntax, declarative Jenkins pipelines, and automated artifact delivery.

---

## STEP 1: THEORY

### 1. What is CI/CD, GitHub Actions, and Jenkins?
- **Continuous Integration (CI)**: The practice of automatically building and testing code changes every time a developer merges code back to the main branch.
- **Continuous Delivery / Deployment (CD)**: The process of automatically releasing and deploying verified code changes to staging or production environments.
- **GitHub Actions**: A cloud-native CI/CD automation runner built directly into GitHub repositories.
- **Jenkins**: An open-source self-hosted automation server widely used for orchestrating complex legacy and enterprise pipeline tasks.

### 2. Why Was It Created?
Before CI/CD, developers integrated code manually. Every few weeks, engineers merged branches together, resulting in major code conflicts and integration bugs. Testing was manual and slow. Deployment meant physically copying files to servers via FTP.

### 3. What Problem Does It Solve?
CI/CD eliminates integration conflicts and manual verification errors. The pipeline verifies that the code builds and passes unit tests on every single push. This prevents broken applications from reaching staging or production.

### 4. Real-World Example
When a developer saves code changes for a payment feature, a GitHub Actions workflow immediately boots a container runner, installs packages, runs security checks, and deploys the feature automatically.

### 5. Interview Explanation
> *"CI/CD pipelines automate the build, test, and release cycle. Continuous Integration merges code changes into a shared branch and runs automated checks. Continuous Deployment moves that code directly to production once tests pass. We use GitHub Actions for repository-native automation, and Jenkins for highly customized, self-hosted enterprise orchestration."*

---

## STEP 2: ARCHITECTURE

Here is the comparison between GitHub Actions (event-driven cloud runners) and Jenkins (master-agent self-hosted topology):

```text
  GITHUB ACTIONS ARCHITECTURE:
  [ Developer Push ] ───> [ GitHub Event Trigger ] ───> [ GitHub Actions Runner ]
                                                              │ (Builds container)
                                                              ▼
                                                        [ Docker Hub / Cloud ]

  JENKINS MASTER-AGENT ARCHITECTURE:
  [ Developer Push ] ───> [ Webhook ] ───> [ Jenkins Master Node ]
                                                     │ (Orchestrates pipeline)
                                                     ├───> [ Jenkins Agent 1 (VM) ]
                                                     └───> [ Jenkins Agent 2 (Docker) ]
```

---

## STEP 3: HANDS-ON LAB

### 1. Create a Basic GitHub Actions CI Pipeline

Create a workflow file in your workspace: `.github/workflows/verify.yml` (inside your local git repo):
```yaml
name: Verify Node Code

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  build-and-test:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Source Code
        uses: actions/checkout@v4

      - name: Setup Node.js Environment
        uses: actions/setup-node@v4
        with:
          node-version: 18
          cache: 'npm'

      - name: Install Project Dependencies
        run: npm ci

      - name: Run Build Test
        run: npm run build --if-present

      - name: Run Test Suite
        run: npm test --if-present
```

### 2. Configure a Declarative Jenkinsfile
For servers running Jenkins, save a file named `Jenkinsfile` in the root of your repository:
```groovy
pipeline {
    agent any

    environment {
        APP_ENV = 'production'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from Git...'
                checkout scm
            }
        }
        stage('Install Dependencies') {
            steps {
                echo 'Installing node package libraries...'
                sh 'npm ci'
            }
        }
        stage('Build & Verify') {
            steps {
                echo 'Compiling codebase...'
                sh 'npm run build --if-present'
            }
        }
        stage('Deploy') {
            steps {
                echo 'Deploying to target host environment...'
                sh 'echo "Deployment succeeded!"'
            }
        }
    }
    
    post {
        always {
            echo 'Pipeline executed. Cleaning workspaces...'
            cleanWs()
        }
    }
}
```

---

## STEP 4: DEEP DIVE

### 1. Trigger Types in GitHub Actions
Workflows can execute on various events:
- **Webhook events**: Code push (`push`), Pull Requests (`pull_request`), release publishes.
- **Scheduled events**: Cron syntax schedules (`schedule: - cron: '0 0 * * *'`).
- **Manual events**: Trigger manually from GitHub UI using `workflow_dispatch`.

### 2. Self-Hosted Runners vs. GitHub-Hosted Runners
- **GitHub-Hosted**: Ephemeral virtual machines managed by GitHub. Safe, clean, and pre-packaged with developer tools, but you pay per build minute.
- **Self-Hosted**: Virtual machines or containers you provision and host in your own private network. Useful for access to private AWS VPCs, custom hardware acceleration, or zero run-time fees, but you are responsible for maintenance and security.

---

## STEP 5: TROUBLESHOOTING

### 1. Jenkins Workspace Out of Disk Space
- **Error**: `No space left on device` inside build execution logs.
- **Cause**: Jenkins does not delete past build files from workspace folders automatically. Over time, workspace directories accumulate gigabytes of packages.
- **Fix**: Add a cleanup step at the end of your pipeline using `cleanWs()` in the post block, or schedule a cron clean script on the server.

### 2. Pipeline Action Permission Denied
- **Error**: `Error: Resource not accessible by integration` during GitHub Actions run.
- **Cause**: The GitHub Actions runner token lacks permission to perform specific tasks (like creating a release tag or writing to PR threads).
- **Fix**: Update the `permissions` block in your workflow file:
  ```yaml
  permissions:
    contents: write
    pull-requests: write
  ```

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is a Pipeline Stage in Jenkins?
  - **A**: A logical block grouping related tasks (e.g. Build, Test, Deploy) to make the pipeline output easy to trace.
- **Q**: What is the difference between CI and CD?
  - **A**: CI is the automated validation of code changes via builds and tests. CD is the automated delivery/deployment of those verified builds to servers.

### 2. Intermediate Questions
- **Q**: Explain the role of Jenkins Agents (Slaves).
  - **A**: They are execution machines coordinated by the Jenkins Master. The Master parses pipeline code and schedules build execution jobs to the agents, preventing the Master from running out of memory.
- **Q**: What does the `uses:` keyword do in GitHub Actions?
  - **A**: It imports a pre-built reusable action (like setting up Node or checking out code) created by the open-source community, saving you from writing custom scripts.

### 3. Advanced Questions
- **Q**: How do you share files or build artifacts between different jobs in a GitHub Actions workflow?
  - **A**: Use the `actions/upload-artifact` action in the first job to save the file, and then import it in subsequent jobs using `actions/download-artifact`. Jobs run on separate virtual hosts by default, so they do not share disk space.
- **Q**: What are the differences between Scripted and Declarative pipelines in Jenkins?
  - **A**: Declarative pipelines use a strict, clean syntax (`pipeline {}`) with predefined blocks, making them easy to read. Scripted pipelines use raw Apache Groovy code (`node {}`), offering higher flexibility but being harder to maintain.

### 4. Scenario-Based Questions
- **Q**: *"Our production deployment workflow requires authorization from a manager before releasing to servers. How do you implement this in GitHub Actions?"*
  - **A**: Configure **GitHub Environments** for your production branch. Inside repository settings, configure "Required reviewers" under the target environment. When the workflow hits the deployment job mapped to that environment, it halts and sends an email notification to the reviewer, waiting for approval before executing.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Swiggy (Automating Canary Deployments)
Swiggy implements continuous delivery pipelines. If a new version of the delivery dispatch API passes all CI checks, the CD pipeline automatically deploys it as a canary (routing only 5% of customer traffic to it). It queries monitoring systems, and if no errors occur, rolls it out to 100% of hosts automatically.

---

## STEP 8: PROJECT

Let's write a GitHub Actions workflow that executes linting, runs test coverage, and uploads a zip artifact of build output:

```yaml
name: Production Release Packager

on:
  push:
    tags:
      - 'v*.*.*'

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - name: Get Code
        uses: actions/checkout@v4

      - name: Build Assets
        run: |
          mkdir -p dist
          echo "Release: ${GITHUB_REF_NAME}" > dist/version.txt
          tar -czf release-assets.tar.gz dist/

      - name: Upload Artifact
        uses: actions/upload-artifact@v4
        with:
          name: compiled-assets
          path: release-assets.tar.gz
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a GitHub Actions script that runs only when files in the `docs/` folder are modified.
2. Setup a Slack or Email notification alert step inside your Jenkinsfile.
3. Configure a manual parameter selection input step inside a Jenkins pipeline.
4. Pass a dynamically generated variable from one step to another in GitHub Actions.
5. Create a cron scheduled trigger inside your workflow file.

### Debugging Tasks (5)
1. **Scenario**: You get `No such file or directory` when running a script inside a GitHub Actions step. *Fix*: Ensure you ran `actions/checkout` as the first step to fetch the repository files.
2. **Scenario**: Jenkins returns `groovy.lang.MissingMethodException`. *Fix*: Check your pipeline syntax; this is typically caused by misspelling a directive or placing a block outside the `steps` wrapper.
3. **Scenario**: Secrets are printed in build logs. *Fix*: In GitHub, register credentials inside Action Secrets. GitHub Actions automatically masks values registered as secrets in logs.
4. **Scenario**: A build step hangs indefinitely on a prompt. *Fix*: Disable interactive prompts for commands inside pipelines (e.g., use `apt-get install -y` or `npm ci` which run non-interactively).
5. **Scenario**: The runner fails with `Docker not found` when executing a container build step. *Fix*: Ensure the runner virtual host has the Docker runtime installed and running.

---

## STEP 10: REVISION NOTES

### GitHub Actions Core Keys
- `on`: The event trigger configuration block.
- `jobs`: List of execution tasks that can run in parallel or sequentially.
- `runs-on`: Sizing/Operating system selection for the runner.
- `steps`: Sequential tasks executed within the job context.
- `env`: Environment variables.

### Jenkinsfile Declarative Reference
- `pipeline`: The wrapper containing the configuration.
- `agent`: Defines where the build runs.
- `stages`: Structural grouping of stages.
- `stage`: Individual execution blocks.
- `steps`: Actions executed inside the stage.
- `post`: Runs checks depending on status (success, failure, always).
