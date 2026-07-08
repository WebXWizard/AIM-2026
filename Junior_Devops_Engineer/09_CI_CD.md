# DevOps Master Curriculum: Module 09 - CI/CD Automation

This module provides a production-grade, deep-dive guide to CI/CD and Pipeline Automation for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Continuous Integration (CI) and Continuous Delivery/Deployment (CD) represent a set of operating principles and practices that enable software development teams to deliver code changes frequently and reliably.

### Why is it used?
In traditional setups, compiling code, running tests, building Docker images, and uploading assets to servers was done manually. This was slow, inconsistent, and often resulted in "broken builds" in production. CI/CD automates this entire lifecycle, executing automated validation checks on every code change.

### What problem does it solve?
1. **Integration Debt**: Catching conflicts and integration bugs late. CI runs tests on every single push.
2. **Manual Deployment Friction**: Eliminates manual server SSH updates, reducing human deployment mistakes.
3. **Slow Feedback Loops**: Developers learn immediately if a code change broke tests or build schemas.

### Real-World Analogy
Think of CI/CD as an automated quality control inspection belt in a car factory. Instead of workers assembling a car manually and only checking if the engine starts at the very end of the line (manual deployment), the automated belt scans parts at every single station: validating engine specs, checking paint quality, and test-driving the car on rollers. If any check fails, the belt stops immediately and alerts the engineers.

### Basic Architecture

```text
  [ Code Push ] ➔ [ Git Repository ]
                         │
                         ▼ (triggers webhook)
             [ CI/CD Engine (GitHub Actions) ]
                         │
         ┌───────────────┼───────────────┐
         ▼ (Job 1)       ▼ (Job 2)       ▼ (Job 3)
     [ Test ]        [ Compile ]     [ Containerize ]
   (unit tests)     (build binary)    (Docker image)
                         │
                         ▼ (Deployment trigger)
             [ Production Environments ]
               (EKS, ECS, VM Cluster)
```

---

## 2. Internal Working

### Pipeline Execution Engine
When an event (e.g. `push` or `pull_request`) triggers a pipeline:
1. **Event Webhook**: GitHub sends an HTTP POST payload to the runner system database.
2. **Runner Allocation**: The CI server allocates a runner (virtual machine or container execution environment) to execute the workflow.
3. **Dependency Caching**: The runner downloads caches to speed up task steps.
4. **Execution Steps**: Runner executes the steps sequentially, halting if any step returns a non-zero exit status code.

### Parallel vs. Sequential Jobs
* **Jobs**: Run in parallel by default on separate runner nodes.
* **Dependencies (`needs`)**: Configure sequential execution (e.g., compile must succeed before testing, and testing must succeed before deploying).

---

## 3. Production Usage

### Enterprise GitHub Actions Architecture
For enterprise workloads, organizations construct pipelines incorporating:
* **Self-Hosted Runners**: Dedicated VMs running inside private subnets to isolate build workloads.
* **Matrix Builds**: Running builds concurrently across multiple OS platforms and language versions.
* **Environments and Gates**: Requiring explicit approval from SRE leads before deploying to production environments.

---

## 4. Hands-On Labs

### Beginner Lab: Lint and Test Pipeline
Create a basic automation check for a Node app.

Create `.github/workflows/verify.yml`:
```yaml
name: Verify Application

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
    - name: Checkout Code
      uses: actions/checkout@v4

    - name: Set up Node.js
      uses: actions/setup-node@v4
      with:
        node-version: 22

    - name: Install dependencies
      run: npm ci

    - name: Run Tests
      run: npm test
```

### Intermediate Lab: Docker Build & ECR Push Pipeline
Build a container image and push it to AWS ECR using OpenID Connect (OIDC) instead of static keys.

Create `.github/workflows/publish.yml`:
```yaml
name: Publish Image

on:
  push:
    tags:
      - 'v*.*.*'

permissions:
  id-token: write
  contents: read

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    steps:
    - name: Checkout Code
      uses: actions/checkout@v4

    - name: Configure AWS Credentials (OIDC)
      uses: aws-actions/configure-aws-credentials@v4
      with:
        role-to-assume: arn:aws:iam::123456789012:role/GithubActionsOIDC
        aws-region: us-east-1

    - name: Login to ECR
      id: login-ecr
      uses: aws-actions/amazon-ecr-login@v2

    - name: Build Docker Image
      run: |
        docker build -t ${{ steps.login-ecr.outputs.registry }}/app:${{ github.sha }} .
        docker push ${{ steps.login-ecr.outputs.registry }}/app:${{ github.sha }}
```

### Advanced Lab: Deployment Gates and Rollbacks
Define environment deployment restrictions.

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy Stack

on:
  push:
    branches: [ main ]

jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    steps:
    - name: Deploy to Staging VM
      run: echo "Deploying to Staging..."

  deploy-production:
    runs-on: ubuntu-latest
    needs: deploy-staging
    environment:
      name: production
      url: https://api.production.com
    steps:
    - name: Deploy to Production VM
      run: echo "Deploying to Production..."
```

---

## 5. DevOps Perspective

* **Continuous Delivery vs. Continuous Deployment**:
  * Continuous Delivery: Builds are validated and staged, but deploying to production requires a manual confirmation.
  * Continuous Deployment: Every commit that passes the pipeline automatically deploys directly to production.
* **GitOps Alignment**: In GitOps pipelines, CI builds the container and writes the new image tag back to the Git configuration repo, which triggers ArgoCD to apply changes to Kubernetes.

---

## 6. Troubleshooting

### Real-World Incident: Pipeline Fails due to Missing Secret
* **Symptom**: Step execution throws `Error: Parameter db-password cannot be null` or network authentication timeouts.
* **Root Cause**: The secret was created in GitHub, but is not passed to the workflow environment, or a pull request triggered from a fork has restricted access to secrets.
* **Recovery & Debugging Steps**:
  1. Verify the secret name in GitHub Repository Settings.
  2. Inspect the YAML configuration, ensuring the secret is explicitly mapped to environment variables:
     ```yaml
     env:
       DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
     ```
  3. SREs configure PR checks to prevent security vulnerabilities on forks.

### Triage Commands Cheat Sheet
* `act`: A CLI utility that allows you to run GitHub Actions locally on your machine for debugging.
* `gh run list`: List pipeline executions from the command line.

---

## 7. Best Practices

* **Pin Action Versions**: Do not use mutable tags (like `@v4`). Pin them to specific commit hashes to prevent supply chain attacks:
  ```yaml
  uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11 # v4.1.1
  ```
* **Step Timeouts**: Always configure timeouts on steps to prevent runner jobs from hanging indefinitely and costing money:
  ```yaml
  timeout-minutes: 10
  ```
* **Mask Secrets**: Ensure values are masked so they are automatically starred out (`***`) in pipeline logs.

---

## 8. Security

### Least Privilege Permissions
Explicitly configure GITHUB_TOKEN permissions at the top of workflows:
```yaml
permissions:
  contents: read
  issues: write
```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the difference between CI and CD?**
   - *Answer*: Continuous Integration (CI) automates code building and testing. Continuous Delivery/Deployment (CD) automates deploying the tested code to production.

2. **What is a Runner in CI/CD?**
   - *Answer*: A server virtual machine or container that downloads your code and executes the steps defined in the pipeline configuration.

3. **What is a Webhook?**
   - *Answer*: An HTTP POST callback sent from Git hosting servers to external services (like CI/CD servers) to notify them of events (pushes, pull requests) immediately.

4. **What does the `on` block do in GitHub Actions?**
   - *Answer*: Defines the event triggers (e.g. push, pull_request, schedule) that initiate the workflow execution.

5. **How do you pass secrets to a pipeline safely?**
   - *Answer*: Save secrets in GitHub Secrets settings, and reference them in YAML using context expansion: `${{ secrets.MY_SECRET }}`.

6. **What is a Step in a pipeline?**
   - *Answer*: A single execution task (either running a CLI command or using a predefined Action plugin) inside a Job.

7. **What is the difference between a Step and a Job?**
   - *Answer*: A Step is an individual task. A Job is a collection of steps executed sequentially on the same runner node.

8. **How do you make a job depend on another job?**
   - *Answer*: Use the `needs` keyword:
     `needs: build-job`

9. **What does `runs-on` define?**
   - *Answer*: The operating system or environment of the runner machine (e.g. `ubuntu-latest`).

10. **What is a matrix build?**
    - *Answer*: A configuration that runs the same job across multiple variations of operating systems and language runtimes concurrently.

### Intermediate Questions (10)

11. **Explain the purpose of the `actions/checkout` step.**
    - *Answer*: Clones the git repository code into the runner's workspace directory, making it available for subsequent steps.

12. **How does dependency caching work in pipelines?**
    - *Answer*: Caches folders like `node_modules` or `.m2` based on a hash of lockfiles (e.g. `package-lock.json`). If the lockfile doesn't change, the runner restores the cached folder directly, saving download time.

13. **What is the difference between self-hosted runners and GitHub-hosted runners?**
    - *Answer*: GitHub-hosted runners are clean, temporary VMs managed by GitHub. Self-hosted runners are servers managed by your organization, allowing local network access and custom configurations.

14. **How do you configure a manual trigger for a workflow?**
    - *Answer*: Use the `workflow_dispatch` trigger configuration in the `on` block.

15. **Explain the risk of hardcoding secrets in YAML configurations.**
    - *Answer*: Anyone with read access to the repository can steal the secrets.
    - *Fix*: Store them in secrets managers and inject them at runtime.

16. **What is the purpose of GITHUB_TOKEN?**
   - *Answer*: A temporary security token generated by GitHub for each workflow run, allowing authentication to GitHub APIs (e.g. updating PR comments, pulling packages).

17. **How do you configure environment variables globally in a workflow?**
    - *Answer*: Define them in an `env` block at the top-level of the YAML file.

18. **Explain the difference between `run` and `uses` in workflow steps.**
    - *Answer*: `run` executes shell commands in the runner's terminal. `uses` calls a pre-built Action plugin (often hosted in GitHub Marketplace) to perform tasks.

19. **What is the purpose of an environment approval gate?**
    - *Answer*: Prevents deployments to production until specific SRE reviewers explicitly approve the pipeline execution in the web portal.

20. **How do you run a job only if a specific condition is met?**
    - *Answer*: Use the `if` conditional block in the job or step definition:
      `if: github.ref == 'refs/heads/main'`

### Advanced Questions (21-30)

21. **How do you authenticate pipelines to AWS securely without using static keys?**
    - *Answer*: Configure OpenID Connect (OIDC) trust between GitHub and AWS IAM, allowing the runner to assume temporary IAM roles dynamically.

22. **Explain how concurrency groups are used in deployment pipelines.**
    - *Answer*: Concurrency groups cancel in-progress runs of the same branch if a new commit is pushed, ensuring only the latest commit deploys to production and preventing race conditions.

23. **How do you share files (artifacts) between different jobs in a workflow?**
    - *Answer*: Use `actions/upload-artifact` in the builder job to save files to GitHub, and `actions/download-artifact` in the consumer job to download them on another runner.

24. **Explain how composite actions differ from standard actions.**
    - *Answer*: Composite actions package multiple workflow steps into a single reusable action, simplifying HCL/YAML duplication across repositories.

25. **What is the difference between reusable workflows and composite actions?**
    - *Answer*: Reusable workflows are complete YAML pipelines containing multiple jobs. Composite actions are nested collections of steps run within an existing job.

26. **Explain how GitHub Actions implements secrets masking.**
    - *Answer*: The runner process runs filter patterns over all stdout and stderr output streams, replacing any string matching a decrypted secret with stars (`***`).

27. **What is the risk of utilizing arbitrary user input in workflow step scripts?**
    - *Answer*: Code injection vulnerability. If a user sets a PR title to `foo; rm -rf /`, piping that title directly to a shell step will execute the malicious command on the runner.

28. **How do you configure a workflow to run on a scheduled timer?**
    - *Answer*: Use the `schedule` cron trigger in the `on` block:
      ```yaml
      on:
        schedule:
          - cron: '0 2 * * *'
      ```

29. **What is the difference between `github.event` and `github.env` contexts?**
    - *Answer*: `github.event` holds metadata about the trigger payload (e.g. PR details). `github.env` holds the environment variables configured in the active job.

30. **Explain how self-hosted runner auto-scaling works.**
    - *Answer*: Configure event listeners (webhooks) that spin up ephemeral runner VMs/containers dynamically on demand and terminate them immediately after job completion.

### Scenario-Based Questions (31-40)

31. **Your pipeline failed because a step timed out after 6 hours. How do you prevent this?**
    - *Answer*: Configure step-level timeouts.
    - *Fix*: Prepend the step with `timeout-minutes: 10` so it fails quickly if hung.

32. **A test fails, but subsequent deployment jobs still execute. Why?**
    - *Answer*: Missing dependency bindings.
    - *Fix*: Configure `needs` configurations to block deployment jobs if test jobs fail.

33. **You want to run a pipeline only when changes are made inside the `/src` directory. How?**
    - *Answer*: Configure path filtering:
      ```yaml
      on:
        push:
          paths:
            - 'src/**'
      ```

34. **Your docker build step fails due to "no space left on device". How do you clean the runner?**
    - *Answer*: Runner disks are saturated with old image layers and build caches.
    - *Fix*: Add cleanup steps, or use official cleanup actions before compilation:
      `docker system prune -a -f`.

35. **How do you configure a pipeline to notify a Slack channel on build failure?**
    - *Answer*: Use a Slack notification action in a step configured with a conditional run rule:
      `if: failure()`

36. **A pipeline fails with "resource limit exceeded" on GitHub hosted runners. How do you mitigate?**
    - *Answer*: Your jobs are running on too many parallel matrix threads or storage allocations are high.
    - *Fix*: Limit matrix allocations or migrate to self-hosted runners.

37. **How do you trigger a pipeline when another pipeline finishes?**
    - *Answer*: Use the `workflow_run` event trigger.

38. **Your pipeline checks out the wrong git commit hash during pull requests. Why?**
    - *Answer*: By default, PR triggers check out a virtual merge commit (`refs/pull/merge`).
    - *Fix*: Configure checkout to fetch the direct branch head if necessary.

39. **How do you keep Node dependencies updated automatically in pipelines?**
    - *Answer*: Configure Dependabot to scan and open pull requests for outdated libraries automatically.

40. **How do you download private packages from an internal registry inside a runner?**
    - *Answer*: Inject read tokens to package configuration files (like `.npmrc` or `pip.conf`) using secrets variables.

### Real Production Questions (41-50)

41. **How do you view pipeline execution logs via the GitHub CLI?**
    - *Answer*: Run: `gh run view <run-id> --log`.

42. **What does the command `actions/cache@v4` require to generate keys?**
    - *Answer*: A lookup key name based on files (e.g. `runner.os }}-node-${{ hashFiles('**/package-lock.json') }}`).

43. **How do you run jobs across multiple platforms in parallel?**
    - *Answer*: Configure matrix strategies:
      ```yaml
      strategy:
        matrix:
          os: [ubuntu-latest, windows-latest, macos-latest]
      ```

44. **What is a composite action?**
   - *Answer*: An action type that groups multiple workflow steps together into a single reusable block.

45. **How do you disable a workflow temporarily?**
    - *Answer*: Click the "Disable workflow" option in the GitHub Actions Actions tab.

46. **What is the default duration limit of GitHub Actions jobs?**
    - *Answer*: 6 hours.

47. **How do you trigger a job only if a previous step was skipped?**
    - *Answer*: Evaluate status functions:
      `if: steps.my-step.outcome == 'skipped'`

48. **What is the purpose of the `GITHUB_WORKSPACE` directory?**
    - *Answer*: The default folder where the code is cloned and steps execute.

49. **How do you verify if YAML files have syntax errors?**
    - *Answer*: Use online validators or linters like `yamllint`.

50. **How do you output variables from one step to be read by subsequent steps?**
    - *Answer*: Write the key-value pair to the `$GITHUB_OUTPUT` file:
      `echo "my_var=value" >> "$GITHUB_OUTPUT"`

---

## 10. Real-World Scenarios

### Playbook: Pipeline Optimization
1. Implement caching for dependencies.
2. Parallelize jobs using matrix configurations.
3. Limit clone depths: `fetch-depth: 1`.

---

## 11. Mini Projects

### Project: Production Release and Deployment Gateway
Build a pipeline that tests code, builds a docker image, and deploys it to a production environment only after manual approval.

*(Refer to the intermediate and advanced lab configurations for deployment examples).*

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `echo "key=val" >> $GITHUB_OUTPUT`: Set step output variable.

---

## 13. Documentation & Resources
* [GitHub Actions Quickstart](https://docs.github.com/en/actions/quickstart)
* Recommended Book: *Continuous Delivery* by Jez Humble.

---

## 14. Interviewer Mindset
* **Red Flags**: Hardcoding credentials, using mutable action tags, or running heavy compilation steps sequentially on a single job.

---

## 15. Resume Perspective
* **ATS Keywords**: CI/CD, Pipelines, GitHub Actions, Runners, Matrix Builds, Caching, OIDC, Webhooks.
* **Resume Bullet Points**:
  - *"Automated integration testing and container compilation using GitHub Actions pipelines, reducing build times by 50% via caching."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic workflow authorship, checking logs, and basic YAML edits.
* **Junior DevOps (1 Year)**: Configuring matrix builds, setting up remote credentials via OIDC, and debugging pipeline caching.

---

## 17. Final Assessment

### 25 MCQs
1. **Which block defines the event triggers in GitHub Actions?**
   - A) jobs
   - B) steps
   - C) on
   - D) env
   - *Answer*: C (on)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a complete GitHub Actions workflow YAML. Map it to trigger on pushes to branch `main`. Implement check steps: check out code, set up Python 3.11 environment, restore cache, install pip dependencies, execute pytest, build a docker image, and export build statistics.
