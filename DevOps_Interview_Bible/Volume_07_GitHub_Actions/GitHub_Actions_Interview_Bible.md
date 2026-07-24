# 📘 DevOps Interview Bible - Volume 7: GitHub Actions (70 Questions)

> **Domain:** CI/CD Automation, Workflows, Self-Hosted Runners, OIDC, Security Hardening & Production Pipelines  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** 70 Questions, Syntax Snippets, Workflows & Best Practices

---

## 📑 Table of Contents
- [Section 1: Core Concepts & Workflow Syntax (Q1 - Q15)](#section-1-core-concepts--workflow-syntax-q1---q15)
- [Section 2: Triggers, Events & Matrix Builds (Q16 - Q28)](#section-2-triggers-events--matrix-builds-q16---q28)
- [Section 3: Runners, Self-Hosted Runners & Security (Q29 - Q40)](#section-3-runners-self-hosted-runners--security-q29---q40)
- [Section 4: Secrets, OIDC & Cloud Deployments (Q41 - Q52)](#section-4-secrets-oidc--cloud-deployments-q41---q52)
- [Section 5: Advanced Optimization, Caching & Troubleshooting (Q53 - Q70)](#section-5-advanced-optimization-caching--troubleshooting-q53---q70)

---

## Section 1: Core Concepts & Workflow Syntax (Q1 - Q15)

### Q1: What is GitHub Actions and why is it replacing legacy CI/CD tools like Jenkins?
**Answer:**
GitHub Actions is a cloud-native Continuous Integration and Continuous Deployment (CI/CD) platform built directly into GitHub.
* **Why it's replacing Jenkins:** Zero server maintenance, native GitHub event integration, reusable action marketplace, simple YAML syntax, free GitHub-hosted runners, and no complex plugin management vulnerabilities.

---

### Q2: Explain the hierarchy of GitHub Actions: Workflow, Job, Step, and Action.
**Answer:**

```text
[ Workflow (.github/workflows/deploy.yml) ]
    ├── Job 1: Build & Test (runs-on: ubuntu-latest)
    │     ├── Step 1: Checkout Code (uses: actions/checkout@v3)
    │     └── Step 2: Run Tests (run: npm test)
    └── Job 2: Deploy to Production (needs: [Job 1])
          └── Step 1: Deploy (run: ./deploy.sh)
```

1. **Workflow:** Automated process defined in a `.github/workflows/*.yml` file.
2. **Job:** A set of steps that execute on the same runner instance. Jobs run in **parallel** by default.
3. **Step:** An individual task executed sequentially inside a job (a shell command or an action).
4. **Action:** Standalone reusable command block (from GitHub Marketplace or custom code).

---

### Q3: Where must workflow YAML files be stored in a Git repository?
**Answer:**
In `.github/workflows/` directory (e.g. `.github/workflows/ci.yml`).

---

### Q4: Write a minimal working GitHub Actions workflow YAML file for Node.js.
**Answer:**

```yaml
name: Node.js CI Pipeline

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

      - name: Setup Node.js 18
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'

      - name: Install Dependencies
        run: npm ci

      - name: Run Unit Tests
        run: npm test
```

---

### Q5: What is the difference between `run` and `uses` in a workflow step?
**Answer:**
* `run`: Executes raw command-line shell commands (e.g. `run: npm build` or `run: ./test.sh`).
* `uses`: Invokes a reusable **Action** module (e.g. `uses: actions/checkout@v4`).

---

### Q6: How do Jobs run in GitHub Actions by default? How do you create Job dependencies?
**Answer:**
* By default, jobs run in **Parallel**.
* Use **`needs`** keyword to create sequential dependency chains:

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps: ...

  deploy:
    needs: test  # Executes ONLY after 'test' job succeeds!
    runs-on: ubuntu-latest
    steps: ...
```

---

### Q7: What is `GITHUB_TOKEN` and how is it used safely?
**Answer:**
`GITHUB_TOKEN` is an automatically generated short-lived secret token passed to each workflow run for authenticating against GitHub APIs (e.g. creating PR comments, pushing tags, releasing packages).

**Security Best Practice:** Enforce least privilege permissions at job level:
```yaml
permissions:
  contents: read
  pull-requests: write
```

---

### Q8: What is the difference between `npm install` and `npm ci` in CI/CD scripts?
**Answer:**
* `npm install`: Can update `package-lock.json` dependencies dynamically.
* `npm ci` (Clean Install): Installs EXACT versions specified in `package-lock.json` and wipes existing `node_modules`. **Mandatory for reproducible CI/CD pipelines.**

---

### Q9: How do you set Environment Variables at Workflow, Job, and Step levels?
**Answer:**

```yaml
env:
  GLOBAL_VAR: "prod"  # Available everywhere

jobs:
  job1:
    env:
      JOB_VAR: "staging"  # Available inside job1
    steps:
      - name: Step 1
        env:
          STEP_VAR: "secret"  # Available ONLY in Step 1
        run: echo "$STEP_VAR"
```

---

### Q10: How do you pass outputs between different steps in the same Job?
**Answer:**
Write to `$GITHUB_OUTPUT` environment file:

```yaml
steps:
  - name: Generate Output
    id: step1
    run: echo "app_version=1.2.0" >> $GITHUB_OUTPUT

  - name: Read Output
    run: echo "Version is ${{ steps.step1.outputs.app_version }}"
```

---

### Q11: How do you pass data/outputs between different Jobs?
**Answer:**
Declare job-level `outputs`:

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    outputs:
      artifact_id: ${{ steps.gen.outputs.art_id }}
    steps:
      - id: gen
        run: echo "art_id=99" >> $GITHUB_OUTPUT

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - run: echo "Deploying artifact ${{ needs.build.outputs.artifact_id }}"
```

---

### Q12: What is `actions/checkout@v4` and why is it needed in almost every workflow?
**Answer:**
By default, a GitHub Actions runner starts in an empty workspace directory. `actions/checkout` clones your repository source code onto the runner host so steps can access files.

---

### Q13: What is `actions/upload-artifact` and `actions/download-artifact`?
**Answer:**
* `upload-artifact`: Saves files generated during a job (e.g. compiled binary `.jar`, code coverage report) to GitHub storage.
* `download-artifact`: Downloads previously saved artifacts into a subsequent job or manual workflow run.

---

### Q14: How do you configure step conditional execution (`if` condition)?
**Answer:**
```yaml
steps:
  - name: Notify Slack on Failure
    if: failure()
    run: ./notify_slack.sh
```
*Built-in functions:* `always()`, `success()`, `cancelled()`, `failure()`.

---

### Q15: What is `continue-on-error: true`?
**Answer:**
Allows a job or step to fail without causing the overall workflow run to fail (e.g., non-blocking linter checks).

---

## Section 2: Triggers, Events & Matrix Builds (Q16 - Q28)

### Q16: What are common Event Triggers (`on:`) in GitHub Actions?
**Answer:**
* `push`: Triggered on code push to specific branches or tags.
* `pull_request`: Triggered when a PR is opened, updated, or synchronized.
* `workflow_dispatch`: Manual trigger button from GitHub UI / CLI.
* `schedule`: Cron-based automated triggers.
* `release`: Triggered when a new GitHub Release is published.
* `repository_dispatch`: Webhook API trigger from external services.

---

### Q17: How do you configure a Cron Scheduled workflow?
**Answer:**
Uses standard 5-field cron syntax in UTC time:

```yaml
on:
  schedule:
    # Run every night at 2:30 AM UTC
    - cron: '30 2 * * *'
```

---

### Q18: What is `workflow_dispatch` and how do you accept user inputs?
**Answer:**

```yaml
on:
  workflow_dispatch:
    inputs:
      environment:
        description: 'Deployment Target Environment'
        required: true
        default: 'staging'
        type: choice
        options:
          - staging
          - production
```

Access input via: `${{ inputs.environment }}`.

---

### Q19: What is Matrix Build Strategy (`strategy.matrix`)?
**Answer:**
Runs parallel job executions across multiple combinations of OS, language versions, or browser environments simultaneously.

```yaml
jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest]
        node: [16, 18, 20]

    steps:
      - uses: actions/setup-node@v3
        with:
          node-version: ${{ matrix.node }}
```
*This generates $2 \times 3 = 6$ parallel test jobs!*

---

### Q20: How do you filter workflows by specific file path changes?
**Answer:**
```yaml
on:
  push:
    paths:
      - 'src/**'
      - '!src/**/*.md'  # Exclude markdown files
```

---

### Q21: What is `concurrency` keyword and why is it vital for Terraform / Deployments?
**Answer:**
Cancels in-progress workflow runs or queues concurrent runs for the same branch/environment to prevent deployment race conditions!

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

---

### Q22: What is `workflow_run` event trigger?
**Answer:**
Triggers a workflow automatically upon completion or failure of another separate workflow (e.g. run Security Scan workflow whenever Build workflow completes).

---

### Q23: How do you trigger a workflow on release tag creation (e.g., `v1.0.0`)?
**Answer:**
```yaml
on:
  push:
    tags:
      - 'v*.*.*'
```

---

### Q24: What is `fail-fast` in Matrix builds?
**Answer:**
By default (`fail-fast: true`), if any single job in a matrix fails, GitHub instantly cancels all other running matrix jobs. Set `fail-fast: false` to allow all matrix jobs to complete regardless of individual failures.

---

### Q25: How do you exclude or include specific combinations in a Matrix build?
**Answer:**
```yaml
strategy:
  matrix:
    os: [ubuntu-latest, windows-latest]
    node: [16, 18]
    exclude:
      - os: windows-latest
        node: 16
```

---

### Q26: What is `github.event_name` context variable?
**Answer:**
Evaluates to the event string that triggered the workflow (e.g. `'push'`, `'pull_request'`, `'workflow_dispatch'`).

---

### Q27: How do you prevent a workflow from running when typing `[skip ci]` in a commit message?
**Answer:**
GitHub Actions automatically skips workflow execution if commit message contains `[skip ci]`, `[ci skip]`, or `[no ci]`.

---

### Q28: How do you run steps ONLY on pull request creation?
**Answer:**
```yaml
if: github.event_name == 'pull_request'
```

---

## Section 3: Runners, Self-Hosted Runners & Security (Q29 - Q40)

### Q29: What is a GitHub-Hosted Runner vs Self-Hosted Runner?
**Answer:**
* **GitHub-Hosted Runner:** Fresh, clean VM managed by GitHub (Ubuntu, Windows, macOS). Pre-installed with tools, automatically wiped after single job.
* **Self-Hosted Runner:** A server (EC2 instance, Kubernetes Pod, On-Prem machine) managed by you that executes workflow jobs locally.

---

### Q30: When should you use Self-Hosted Runners?
**Answer:**
1. **Private Network Access:** Need to deploy directly into AWS Private VPCs without public exposure.
2. **Custom Hardware:** Require specialized GPUs, ARM CPUs, or huge RAM/Disk space.
3. **Cost Optimization:** High-volume CI builds exceeding free GitHub organization minutes.
4. **Security & Compliance:** Strict data residency regulations.

---

### Q31: How do you install and register a Self-Hosted Runner on Linux?
**Answer:**
```bash
# 1. Download runner package
mkdir actions-runner && cd actions-runner
curl -o actions-runner-linux-x64.tar.gz -L https://github.com/actions/runner/releases/download/v2.305.0/actions-runner-linux-x64-2.305.0.tar.gz
tar xzf ./actions-runner-linux-x64.tar.gz

# 2. Configure runner with registration token from GitHub UI
./config.sh --url https://github.com/myorg/myrepo --token <REGISTRATION_TOKEN>

# 3. Install and start background service
sudo ./svc.sh install
sudo ./svc.sh start
```

---

### Q32: What are the Security Risks of Self-Hosted Runners on Public Repositories?
**Answer:**
**CRITICAL RISK:** Anyone can open a Pull Request against a public repo containing malicious code step execution (e.g. `run: cat /etc/shadow` or crypto mining) that runs directly on your private internal network server!
* *Rule:* NEVER use self-hosted runners on public repositories!

---

### Q33: What is Actions Runner Controller (ARC) for Kubernetes?
**Answer:**
A Kubernetes operator that automatically provisions and scales ephemeral self-hosted GitHub Actions runner pods dynamically inside a K8s cluster based on job demand.

---

### Q34: What are Ephemeral Runners?
**Answer:**
Runners configured with `--ephemeral` flag that execute **exactly one job** and self-destruct immediately, ensuring complete state isolation between CI runs.

---

### Q35: How do you route jobs to specific Self-Hosted Runners using Labels?
**Answer:**
```yaml
runs-on: [self-hosted, linux, gpu-instance]
```

---

### Q36: What is runner group?
**Answer:**
An organizational grouping used to manage access control for sets of self-hosted runners across enterprise organizations.

---

### Q37: How do you inspect runner environment specifications?
**Answer:**
Check `runner.os`, `runner.arch`, `runner.name`, and `runner.temp` context variables.

---

### Q38: How do you restrict workflow execution to specific GitHub Environments?
**Answer:**
Use `environment:` configuration coupled with GitHub Environment protection rules (Requiring human approval before job starts).

---

### Q39: What is `actions/setup-aws` or `aws-actions/configure-aws-credentials`?
**Answer:**
Official AWS action used to configure AWS CLI credentials in runner workspace.

---

### Q40: What is the default time limit for a GitHub Actions job execution?
**Answer:**
Each job can run for up to **6 hours**.

---

## Section 4: Secrets, OIDC & Cloud Deployments (Q41 - Q52)

### Q41: How do you store and reference Secrets in GitHub Actions?
**Answer:**
Store secrets in GitHub Repository / Organization Settings under **Secrets and variables $\rightarrow$ Actions**.

Reference in YAML:
```yaml
env:
  AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
```

---

### Q42: What is OpenID Connect (OIDC) authentication in GitHub Actions and why is it superior to long-lived Access Keys?
**Answer:**

```text
[ GitHub Actions Runner ] ===1. Requests Short-lived OIDC JWT Token===> [ GitHub OIDC Provider ]
           |                                                                     |
           +===2. Presents JWT Token to AWS STS (AssumeRoleWithWebIdentity)=====>+
           |                                                                     |
           v                                                                     v
   [ AWS STS ] ===3. Validates Token & Issues Short-lived 1-Hour Credentials===> [ AWS Access ]
```

* **Why Superior:** Completely **eliminates storing hardcoded AWS Access Key / Secret Keys** inside GitHub secrets! If keys leak, attackers gain zero access.

---

### Q43: Write complete OIDC AWS Authentication action step.
**Answer:**

```yaml
name: Deploy to AWS via OIDC

on:
  push:
    branches: [ "main" ]

permissions:
  id-token: write  # Mandatory for requesting OIDC JWT token!
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Configure AWS Credentials using OIDC
        uses: aws-actions/configure-aws-credentials@v3
        with:
          role-to-assume: arn:aws:iam::123456789012:role/GitHubActionsECRDeployRole
          aws-region: us-east-1

      - name: Test AWS Connection
        run: aws s3 ls
```

---

### Q44: What is GitHub Environments and Required Reviewers?
**Answer:**
GitHub Environments (`environment: production`) allow enforcing manual approval gates. When a workflow reaches a deployment step, execution pauses and sends a notification to designated reviewers until approved in GitHub UI.

---

### Q45: How do you build and push a Docker image to AWS ECR using GitHub Actions?
**Answer:**

```yaml
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v3
        with:
          role-to-assume: arn:aws:iam::123456789012:role/DeployRole
          aws-region: us-east-1

      - name: Log in to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v2

      - name: Build, Tag, and Push Image to ECR
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: my-web-app
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
```

---

### Q46: How do you handle Secret Masking in log outputs?
**Answer:**
GitHub Actions automatically redacts secrets registered in `${{ secrets.NAME }}` from log outputs, displaying `***`.
To mask custom dynamic variables generated in scripts, run: `echo "::add-mask::$DYNAMIC_SECRET"`.

---

### Q47: What is the difference between Repository Secrets, Environment Secrets, and Organization Secrets?
**Answer:**
* **Repository Secrets:** Available ONLY to workflows in that specific repo.
* **Environment Secrets:** Available ONLY when a job references that specific `environment:` (e.g. Prod secrets vs Staging secrets).
* **Organization Secrets:** Shared centrally across multiple repositories in an enterprise organization.

---

### Q48: How do you run Terraform `plan` and `apply` safely in GitHub Actions PR workflows?
**Answer:**
1. On PR creation: Run `terraform plan` and comment plan output back to PR using `marvinpinto/action-automatic-rebase` or custom script.
2. On PR merge to `main`: Run `terraform apply` using OIDC AWS roles.

---

### Q49: What is `actions/deploy-pages`?
**Answer:**
Official action to publish static sites directly to GitHub Pages.

---

### Q50: How do you pass secrets safely into Docker build steps?
**Answer:**
Use BuildKit secret mounting or action `docker/build-push-action` parameters (`secrets: | "MY_SECRET=${{ secrets.MY_SECRET }}"`).

---

### Q51: What is Dependabot Security Updates workflow?
**Answer:**
Automated workflow managed by GitHub that periodically checks dependencies for CVEs and opens ready-to-merge PRs.

---

### Q52: How do you deploy a Kubernetes manifest using GitHub Actions?
**Answer:**
Use `azure/k8s-deploy@v4` action or run `kubectl apply -f deployment.yaml` after configuring cluster credentials (`aws eks update-kubeconfig`).

---

## Section 5: Advanced Optimization, Caching & Troubleshooting (Q53 - Q70)

### Q53: What is `actions/cache` and how does it speed up CI/CD builds?
**Answer:**
Caches expensive dependencies (npm modules, Maven packages, Docker layers) between workflow runs so they don't need to be downloaded from internet every time.

```yaml
- name: Cache Node Modules
  uses: actions/cache@v3
  with:
    path: ~/.npm
    key: ${{ runner.os }}-node-${{ hashFiles('**/package-lock.json') }}
    restore-keys: |
      ${{ runner.os }}-node-
```

---

### Q54: What is Reusable Workflows (`workflow_call`)?
**Answer:**
Allows creating centralized, standardized workflow templates in a security repository and calling them from multiple repositories, avoiding YAML duplication across microservices.

```yaml
# In reusable workflow (.github/workflows/reusable-build.yml):
on:
  workflow_call:
    inputs:
      node-version:
        type: string
        required: true

# In caller workflow:
jobs:
  call-build:
    uses: myorg/central-repo/.github/workflows/reusable-build.yml@v1
    with:
      node-version: '18'
```

---

### Q55: What is Composite Actions?
**Answer:**
Allows combining multiple workflow steps into a single custom action defined in a `action.yml` file, simplifying complex shell scripts.

---

### Q56: How do you enable Debug Logging in GitHub Actions?
**Answer:**
Add repository secrets:
* `ACTIONS_RUNNER_DEBUG = true`
* `ACTIONS_STEP_DEBUG = true`

---

### Q57: What is `docker/setup-buildx-action` and `docker/build-push-action`?
**Answer:**
Official Docker actions leveraging Docker BuildKit for multi-architecture builds (AMD64/ARM64) and advanced layer caching (S3 / GitHub Cache).

---

### Q58: How do you cache Docker layers inside GitHub Actions?
**Answer:**

```yaml
- name: Build and push Docker image
  uses: docker/build-push-action@v4
  with:
    context: .
    push: true
    tags: myrepo/app:latest
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

---

### Q59: What is `github` Context Object?
**Answer:**
Contains metadata about the workflow run:
* `${{ github.sha }}`: Commit SHA hash.
* `${{ github.actor }}`: User who triggered workflow.
* `${{ github.repository }}`: `owner/repo_name`.
* `${{ github.run_id }}`: Unique numeric ID of workflow run.

---

### Q60: How do you trigger workflow cancellation on new commits using action?
**Answer:**
Use `styfle/cancel-workflow-action` or native `concurrency` setting.

---

### Q61: What is `actions/stale` action?
**Answer:**
Automates house-cleaning by marking and closing inactive GitHub issues and PRs after a configured period.

---

### Q62: How do you timeout a specific long-running step?
**Answer:**
```yaml
steps:
  - name: Integration Test
    timeout-minutes: 10
    run: ./run_tests.sh
```

---

### Q63: What is GitHub Security Advisory / CodeQL scanning in Actions?
**Answer:**
CodeQL performs static application security testing (SAST) on source code, identifying SQL injection, XSS, and memory leaks before merging PRs.

---

### Q64: How do you run commands on Windows or macOS runners?
**Answer:**
Specify shell parameter:
```yaml
steps:
  - name: Run PowerShell Script
    shell: pwsh
    run: Get-Process
```

---

### Q65: What is `actions/github-script`?
**Answer:**
Allows writing inline JavaScript code directly inside workflow files to call GitHub REST APIs using pre-configured Octokit client.

---

### Q66: How do you debug a failing GitHub Actions runner interactively?
**Answer:**
Use **mxschmitt/action-tmate** action to pause workflow and spawn an interactive SSH session directly into the running runner VM!

```yaml
- name: Debug via SSH
  uses: mxschmitt/action-tmate@v3
  if: failure()
```

---

### Q67: How do you validate YAML syntax before pushing to GitHub?
**Answer:**
Use `actionlint` static checker CLI tool locally.

---

### Q68: What is GitHub Artifact storage quota limit?
**Answer:**
Free accounts get 500MB; Team accounts get 2GB. Artifact retention defaults to 90 days (configurable down to 1 day to save storage).

---

### Q69: What is the difference between `github.ref` and `github.sha`?
**Answer:**
* `github.ref`: The branch or tag ref that triggered the run (e.g. `refs/heads/main` or `refs/tags/v1.0.0`).
* `github.sha`: The exact 40-character commit SHA hash.

---

### Q70: Top 10 GitHub Actions Best Practices Summary.
**Answer:**
1. **Pin Action versions to full commit SHA** (`uses: actions/checkout@8f4b7f...`) to prevent supply chain attacks.
2. **Use OIDC** instead of static cloud access keys.
3. **Set Minimal Job Permissions** (`permissions: read-all`).
4. **Use `npm ci`** instead of `npm install`.
5. **Enable Action Caching** (`actions/cache`).
6. **Use Concurrency Cancellation** to drop obsolete PR builds.
7. **Use Multi-Stage Docker Builds** with BuildKit cache (`type=gha`).
8. **Enforce Required Status Checks** on `main` branch.
9. **Use Reusable Workflows** for microservices standardizations.
10. **Set explicit `timeout-minutes`** on long steps to avoid wasted billing minutes.
