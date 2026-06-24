# DevOps Interview Prep: CI/CD Pipelines

This module covers Continuous Integration, continuous delivery workflows, GitHub Actions workflow structures, runner models, pipeline triggers, secrets management, and caching.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is the difference between CI and CD?
- **Answer**:
  - **CI (Continuous Integration)**: The practice of automating the integration of code changes from multiple contributors into a single shared repository. It runs automated builds and test suites on every pull request.
  - **CD (Continuous Delivery / Deployment)**: 
    - **Continuous Delivery**: Automates packaging code and deploying it to staging/QA, ready to be deployed to production with a manual button click.
    - **Continuous Deployment**: Automatically deploys every validated code change that passes the CI/CD pipeline directly to production, requiring no human intervention.

### Q2: What are Github Actions Workflows, Jobs, and Steps?
- **Answer**:
  - **Workflow**: A configuration file (written in YAML inside `.github/workflows/`) that defines your automation pipeline.
  - **Job**: A set of steps that execute on the same runner machine. Jobs run in parallel by default unless configured otherwise.
  - **Step**: An individual task that runs sequentially inside a job (like checkout code, running shell commands, or calling predefined actions).

### Q3: How do you trigger a GitHub Actions workflow?
- **Answer**: You define triggers in the `on` block of your workflow file. Common triggers include code actions (like `push` or `pull_request` to specific branches), schedules (`cron` triggers), or manual dispatches (`workflow_dispatch`).

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q4: How do you handle database passwords or API keys inside a CI/CD pipeline?
- **Answer**: Never hardcode credentials in your code or workflow YAML. In GitHub, store sensitive values in **GitHub Secrets** (under Repository Settings). In the workflow YAML, reference these secrets using the secrets context:
```yaml
env:
  DATABASE_PASSWORD: ${{ secrets.DB_PROD_PASSWORD }}
```
GitHub automatically masks these values, replacing them with asterisks (`***`) in console logs if printed.

### Q5: What are GitHub self-hosted runners vs. GitHub-hosted runners?
- **Answer**:
  - **GitHub-hosted runners**: Virtual machines managed, maintained, and scaled entirely by GitHub (runs clean environments on every execution, but has CPU/time limits).
  - **GitHub self-hosted runners**: Virtual machines or containers that you provision and maintain yourself (e.g. EC2 instances). You install the runner agent. This is cheaper for high-frequency builds, runs faster due to persistent caching, and allows access to resources inside private subnets safely.

### Q6: How does dependency caching optimize CI/CD pipeline speeds?
- **Answer**: Installing dependencies (like `npm install` or `pip install`) takes up to 70% of build times. By configuring a cache action (like `actions/cache`), GitHub stores these directories. During future runs, if your package lock file hasn't changed, the pipeline skips downloading packages from public package servers, restoring the cached directory instantly.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A GitHub Actions workflow fails on the Docker build step because it runs out of disk space on the runner. How do you solve this?
- **Answer**:
  - GitHub-hosted runners have a disk space limit of ~14GB.
  - **Fixes**:
    1. **Optimize layers**: Combine RUN lines in your Dockerfiles to clean up package downloads.
    2. **Prune cache**: Add a step in your workflow to prune old Docker cache layers before building: `docker builder prune -af`.
    3. **Disk cleaning steps**: Use community actions like `easimon/maximize-build-space` in the first step of your job to remove pre-installed software (like Android SDK, .NET, Haskell compilers) that you don't need, freeing up over 30GB of space.

### Scenario 2: You want a deployment job to run only after code has successfully compiled and tests have passed. How do you configure this in a pipeline?
- **Answer**:
  - By default, jobs run in parallel. To enforce order, configure the **`needs`** attribute inside the deployment job.
  - Example workflow configuration:
```yaml
jobs:
  test-suite:
    runs-on: ubuntu-latest
    steps:
      - run: npm test

  deploy:
    needs: test-suite  # Ensures deploy runs only if test-suite passes
    runs-on: ubuntu-latest
    steps:
      - run: ./deploy.sh
```
