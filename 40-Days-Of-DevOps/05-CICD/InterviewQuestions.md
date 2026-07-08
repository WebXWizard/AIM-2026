# ❓ Phase 5 Interview Questions: CI/CD Pipelines (50+ Questions)

This compilation contains 50+ CI/CD interview questions and answers, covering pipeline patterns, runner management, webhooks, and deployment strategies.

---

## 📂 Section 1: Pipelines & Orchestration (1–25)

#### 1. What is CI/CD and why is it used?
CI/CD stands for Continuous Integration and Continuous Delivery/Deployment. It is a set of practices used to automate the software release lifecycle, enabling teams to build, test, and release code faster and more reliably.

#### 2. Explain the difference between Continuous Delivery and Continuous Deployment.
* **Continuous Delivery**: Code changes are automatically built, tested, and staged, but require a manual approval step (clicking a button) to deploy to production.
* **Continuous Deployment**: Every change that passes the automated pipeline is deployed to production automatically without manual intervention.

#### 3. What is Continuous Integration (CI)?
The practice of merging developer code changes into a central repository frequently (ideally daily). Each check-in triggers an automated build and test sequence to detect integration issues early.

#### 4. What is a Jenkinsfile?
A text file that contains the definition of a Jenkins Pipeline and is committed to source control. This enables "Pipeline as Code" configurations.

#### 5. Explain the difference between Declarative and Scripted Pipelines in Jenkins.
* **Declarative Pipeline**: Uses a structured, user-friendly, and opinionated syntax. It is easier to write, integrates with blue ocean UI, and is the modern standard.
* **Scripted Pipeline**: Uses Groovy code directly, providing maximum flexibility and programming logic, but is harder to write and maintain.

#### 6. What is a Jenkins Agent (or Slave)?
A machine (VM, physical server, or Docker container) that connects to the Jenkins Master and runs the actual build steps delegated to it, offloading CPU execution from the master.

#### 7. How do you secure secrets (like API keys) in a Jenkins Pipeline?
Store secrets in the Jenkins Credential Store, then bind them to environment variables inside the `Jenkinsfile` using the `credentials('credential-id')` helper method.

#### 8. What is a GitHub Actions Workflow?
A configurable automated process that runs one or more jobs, defined by a YAML file in the `.github/workflows/` directory of a repository.

#### 9. What is a Runner in GitHub Actions?
A virtual machine or server that runs the jobs defined in a GitHub Actions workflow. Runners can be hosted by GitHub or self-hosted on your own infrastructure.

#### 10. Explain what a GitHub Actions "Action" is.
A reusable, modular block of code that performs a specific step (e.g., checking out code, setting up Python, logging in to AWS). You can write custom actions or pull them from the GitHub Marketplace.

#### 11. What is a Webhook?
An HTTP POST request triggered by an event in a source system (like pushing code to GitHub) that sends real-time payloads to a target system (like Jenkins) to trigger an action (like running a build).

#### 12. How do you configure a webhook to trigger a Jenkins build on a Git push?
1. Generate an API token for a Jenkins user.
2. In GitHub repository settings under "Webhooks," add the Jenkins webhook URL (e.g., `http://jenkins-url/github-webhook/`).
3. Set the payload type to JSON and select the "push" event.

#### 13. What is a Build Artifact?
A file generated during the pipeline build phase (e.g., a `.war` file, `.jar` file, or Docker image) that is packaged, tested, and ready for deployment.

#### 14. Where should build artifacts be stored?
In an Artifact Repository Manager (e.g., Sonatype Nexus, JFrog Artifactory) or a cloud registry (AWS ECR, Docker Hub), not inside Git version control.

#### 15. What is a Build Cache and how does it speed up pipelines?
A mechanism that stores dependencies (e.g., `node_modules`, Maven `.m2` folder) or Docker layers from previous builds, preventing the pipeline from downloading or compiling them from scratch each run.

#### 16. What is Static Code Analysis?
An automated process that examines code without executing it, checking for syntax errors, style formatting, security vulnerabilities, and code quality issues (e.g., using SonarQube or ESLint).

#### 17. What is a Quality Gate in a pipeline?
A set of thresholds (e.g., >80% code coverage, 0 critical security issues) that a build must pass during static code analysis to proceed to the next pipeline stage.

#### 18. What is the difference between a self-hosted runner and a GitHub-hosted runner?
* **GitHub-hosted Runner**: Managed by GitHub, runs in clean VM environments, and is billed per minute.
* **Self-hosted Runner**: Managed by the user on their own hardware or cloud servers, providing custom configurations, persistence, and local network access.

#### 19. Explain what a matrix build is in GitHub Actions.
A configuration that allows you to run a single job across multiple combinations of OS, language versions, or environment configurations simultaneously (e.g., testing on Node 16, 18, and 20).

#### 20. What is the purpose of the `post` block in a Jenkinsfile?
A block that runs at the end of the pipeline execution. It supports conditional blocks (e.g., `always`, `success`, `failure`) to run cleanup steps or send alerts.

#### 21. How do you run stages in parallel in a Jenkinsfile?
Use the `parallel` directive inside a stage to run nested sub-stages simultaneously.

#### 22. What does `disableConcurrentBuilds()` option do?
Prevents Jenkins from running multiple builds of the same pipeline simultaneously, which is useful for preventing database or deployment conflicts.

#### 23. What is the role of SonarQube in CI/CD?
Acts as a code quality and security gatekeeper by analyzing code for bugs, code smells, vulnerabilities, and coverage metrics.

#### 24. What is the purpose of the `environment` block in a Jenkinsfile?
Defines environment variables that are available to all stages or specific steps inside the pipeline.

#### 25. Explain the concept of "Build once, deploy many."
The practice of compiling and packaging the code once at the beginning of the pipeline (creating an artifact/image) and deploying that *exact same* artifact to Dev, QA, and Prod environments, ensuring consistency.

---

## 🛠️ Section 2: Deployments & Webhook Operations (26–50+)

#### 26. Explain the Blue-Green Deployment strategy.
Two identical physical environments are maintained: Blue (active production) and Green (new release). The new release is deployed and tested in Green. Once verified, traffic is dynamically routed to Green (making it the new active environment), reducing downtime to zero.

#### 27. How does a Canary Deployment strategy work?
The new release is deployed to a small subset of servers or users (e.g. 5%) while the remaining traffic goes to the stable version. If metrics (errors, latency) are good, the release is rolled out to the rest of the infrastructure.

#### 28. What is a Rolling Deployment?
A deployment strategy where instances of the old version are replaced with the new version sequentially in small batches (e.g., 25% at a time), keeping the service available during updates but resulting in a temporary version mix.

#### 29. How do you handle database migrations during Blue-Green or Canary deployments?
Ensure database changes are backward-compatible. Run migrations in a way that allows both the old and new versions of the application to run against the database simultaneously.

#### 30. What is a "Rollback" and how is it automated?
The process of reverting to the previous stable release when a new deployment fails. It is automated by monitoring metrics (like HTTP 5xx errors) and triggering a router or target deployment revert if thresholds are crossed.

#### 31. Explain the difference between scripted pipeline and declarative pipeline syntax in Jenkins.
Declarative uses rigid, structured DSL starting with `pipeline { }`. Scripted uses imperative Groovy code starting with `node { }`.

#### 32. What is the Jenkins workspace?
A directory on the agent node where Jenkins checks out the repository source files and executes the build scripts.

#### 33. How does Git version control integrate with a CI/CD orchestrator?
The orchestrator polls the Git repository or listens for webhook events. When a commit occurs, the orchestrator pulls the revision and triggers the pipeline.

#### 34. What is the purpose of a Jenkins API token?
Allows external systems (like scripts or GitHub webhooks) to authenticate and trigger builds in Jenkins without exposing the user's password.

#### 35. Explain how GitHub Action Secrets work.
Encrypted variables created in GitHub repository settings. They are hidden in the log outputs and are injected as environment variables in workflows using `${{ secrets.SECRET_NAME }}` syntax.

#### 36. What is a Jenkins shared library?
A reusable repository of Groovy scripts that can be imported into multiple `Jenkinsfiles` to share helper functions and standardize pipeline steps across a company.

#### 37. What does the `npm ci` command do and why is it preferred over `npm install` in CI pipelines?
`npm ci` (clean install) is designed for automated environments. It deletes `node_modules` and installs dependencies exactly as specified in the `package-lock.json` file. It is faster and guarantees reproducible builds.

#### 38. What is a clean workspace step?
A build step (or post-action) that deletes files inside the pipeline workspace directory after a run, preventing disk space accumulation and caching stale files.

#### 39. What is a staging environment?
An environment that mimics production as closely as possible, used to test code integration and deployment processes before final release.

#### 40. How do you trigger a GitHub Actions workflow manually?
Add the `workflow_dispatch` trigger configuration to the `on` block in the workflow YAML file.

#### 41. What is an ephemeral runner?
A runner that runs a single job and is then immediately destroyed and recreated. This ensures each job executes in a clean, secure environment.

#### 42. Explain what a build pipeline gate is.
An automated or manual check that blocks progress to subsequent stages (e.g., requiring a senior engineer to click "Approve" before deploying to production).

#### 43. What is Trivy and where is it used in CI/CD?
Trivy is a vulnerability scanner for containers and filesystems. It is run during the build stage to scan Docker layers for OS-level CVEs and secrets leaks.

#### 44. What does the `depends_on` flag do in GitHub Actions?
Specifies that a job must wait for another job to complete successfully before starting.

#### 45. What is the role of a deployment pipeline?
To orchestrate the automated steps needed to deliver a tested software release package to target hosting environments.

#### 46. What is a webhook delivery payload?
The JSON or XML object sent by a source server containing details about the trigger event (e.g., author name, commit hash, branch name).

#### 47. Explain rolling back a deployment using Git.
Reverting the latest commit on the main branch (creating a revert commit) and pushing it, which triggers the pipeline to rebuild and redeploy the previous stable state.

#### 48. What is the difference between active-passive and active-active setups in high availability?
* Active-Passive: One system handles traffic while a secondary system is standby.
* Active-Active: Both systems process traffic simultaneously, sharing the load.

#### 49. What is Git subversion?
An older version control system (SVN) that is centralized, unlike Git which is distributed.

#### 50. How does a pull request status check work?
GitHub blocks the "Merge" button on a PR until the associated CI pipeline run reports a "Success" status code back to GitHub.
