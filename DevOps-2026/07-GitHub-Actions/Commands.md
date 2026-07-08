# 💻 GitHub Actions CLI Commands & Configuration Files

This document details GitHub Actions configuration structures, explains production workflow YAML files line-by-line, and covers managing runs using the GitHub CLI (`gh`).

---

## 1. Repository Structure: `.github/workflows/`

GitHub Actions looks for workflow definitions specifically under the `.github/` folder in the root directory:

```text
.github/ (GitHub Metadata Directory)
├── ISSUE_TEMPLATE/       -> Standard templates for bug reports and feature requests
├── PULL_REQUEST_TEMPLATE.md -> Default text shown when developers create PRs
└── workflows/            -> Storage folder for workflow YAML files
    ├── ci.yml            -> Continuous Integration workflow (tests, linter)
    └── deploy.yml        -> Continuous Deployment workflow (publishes to cloud)
```

---

## 2. Configuration Files: Multi-Job CI/CD Workflow (`ci.yml`)

This file configures a two-job workflow: Job 1 runs test suites, and Job 2 builds and pushes a container image if the tests pass.

```yaml
name: Production CI-CD Pipeline
# Line Explanation: Defines the user-friendly name of the workflow displayed in the Actions dashboard.

on:
  push:
    branches:
      - main
  pull_request:
    branches:
      - main
  workflow_dispatch:
# Line Explanation: Specifies the events triggering the workflow: pushes or pull requests to the "main" branch, or manual triggers (workflow_dispatch).

permissions:
  contents: read
  packages: write
# Line Explanation: Configures fine-grained access permissions for the automatic GITHUB_TOKEN security credentials.

jobs:
  test:
    runs-on: ubuntu-latest
    # Line Explanation: Schedules the job to run on GitHub's hosted virtual machine pool running the latest stable Ubuntu OS.

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4
        # Line Explanation: Imports a community action to clone the repository code into the runner's workspace directory.

      - name: Setup Node.js Environment
        uses: actions/setup-node@v4
        with:
          node-version: '18'
          cache: 'npm'
        # Line Explanation: Installs Node.js v18 and enables automatic caching for npm dependencies to speed up subsequent runs.

      - name: Install dependencies
        run: npm ci

      - name: Execute Test Suite
        run: npm test

  build-and-push:
    needs: test
    # Line Explanation: Configures a dependency gate. This job only runs if the 'test' job completes successfully.

    runs-on: ubuntu-latest
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    # Line Explanation: Conditional execution. Only runs if the trigger event was a push to the main branch (skips on pull requests).

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Login to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKER_USER }}
          password: ${{ secrets.DOCKER_TOKEN }}
        # Line Explanation: Decrypts secrets configured in the repository Settings and logs into the container registry.

      - name: Compile and Push Container
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ secrets.DOCKER_USER }}/node-api:latest
        # Line Explanation: Compiles the Dockerfile and pushes the final container image to Docker Hub.
```

---

## 3. Command Reference Guide: GitHub CLI (`gh`)

The GitHub CLI tool (`gh`) allows you to monitor, trigger, and debug GitHub Actions workflows directly from your server command-line terminal.

---

### A. Managing Workflow Runs

#### 1. Listing Workflow Runs (`gh run list`)
* **Syntax**: `gh run list [options]`
* **Common Options**:
  * `-w <workflow>`: Filter runs by a specific workflow file name.
  * `-L <limit>`: Limit the count of runs to display (default 20).
* **Command Example**:
  ```bash
  gh run list -w "Production CI-CD Pipeline" -L 5
  ```
* **Output**:
  ```text
  STATUS  TITLE                     WORKFLOW                BRANCH  EVENT  ID
  ✓       ci: add test logic        Production CI-CD...    main    push   9876543
  ✗       docs: fix typo            Production CI-CD...    main    push   9876500
  ```
* **Production Use Case**: Checking pipeline run statuses without opening the web browser.

#### 2. Triggering a Workflow manually (`gh workflow run`)
* **Syntax**: `gh workflow run <workflow_file> [options]`
* **Common Options**:
  * `-r <branch>`: Target Git branch ref.
  * `-f <key>=<value>`: Pass custom input parameters.
* **Command Example**:
  ```bash
  gh workflow run deploy.yml -r main -f env=staging
  ```
* **Production Use Case**: Programmatically triggering production deployments from release scripts.

---

### B. Secrets & Diagnostics

#### 3. Viewing Run Logs (`gh run view`)
* **Syntax**: `gh run view <run_id> [options]`
* **Common Options**:
  * `--log`: Print the entire raw console log output.
  * `--failed`: Print logs only for failed steps.
* **Command Example**:
  ```bash
  gh run view 9876500 --failed
  ```
* **Production Use Case**: Fetching failure messages to troubleshoot pipeline issues directly from the server CLI.

#### 4. Setting Secrets (`gh secret set`)
* **Syntax**: `gh secret set <name> [options]`
* **Common Options**:
  * `-b <value>`: Set the secret value directly on the command line.
* **Command Example**:
  ```bash
  gh secret set DOCKER_TOKEN -b "dckr_pat_A1B2C3"
  ```
* **Production Use Case**: Updating expired API tokens or credentials across multiple repositories using automation scripts.
```
