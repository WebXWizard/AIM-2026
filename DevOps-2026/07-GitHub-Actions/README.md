# 🐙 Chapter 7: GitHub Actions & Workflow Orchestration

Welcome to Chapter 7 of the **DevOps Master Handbook**. This chapter introduces modern cloud-native CI/CD using GitHub Actions, event-driven triggers, jobs, runners, and custom action development.

---

## 1. Introduction

**GitHub Actions** is an event-driven automation platform built directly into GitHub. It enables developers to orchestrate software workflows (such as running test suites on pull requests, publishing container images to registries, or triggering production deployments) in response to repository events.

---

## 2. Why do we need this?

Compared to legacy self-hosted CI engines (like Jenkins):
1. **GitHub Native**: Fully integrated into the repository GUI. Pull Request reviews, status checks, and logs reside under a single pane of glass.
2. **Zero Maintenance Overhead**: GitHub hosts the controller engine and offers free cloud-hosted runner instances, removing server backup and OS patch fatigue.
3. **Rich Ecosystem (Marketplace)**: Thousands of pre-authored, community-audited Actions (like AWS logins, Docker builds, and Slack alerts) can be imported with a single line of config code.
4. **Declarative YAML Syntax**: Workflows are declared using structured YAML files located directly in the codebase directory structure.

---

## 3. Problem it solves

Before native cloud-integrated CI/CD engines like GitHub Actions:
* **High Infrastructure Costs**: Teams had to pay to keep heavy CI masters and build agents running 24/7, even when no builds were executing.
* **Complex Upgrades & Patching**: Maintaining Java versions, OS packages, and plugin dependencies on self-hosted Jenkins controllers consumed SRE time.
* **Separation of Code and CI**: Pipelines were configured in external web GUIs. If a GUI configuration got corrupted, the pipeline broke without a clear historical audit trail.

GitHub Actions solved this by introducing **Configuration-as-Code** (YAML files checked into the repository) and offering ephemeral, on-demand cloud runners that scale to zero when idle.

---

## 4. Real-World Analogy

Think of GitHub Actions as a **Smart Home Automation System**:
* **The Repository Event** is the **Sensor/Trigger**:
  * Opening the door (Creating a Pull Request).
  * Pressing a button (Pushing code to `main`).
* **The Workflow (YAML file)** is the **Automation Rule Book**: "When the front door is opened, execute these actions."
* **The Runner** is the **Smart Hub execution device** that runs the tasks.
* **The Steps** are the **Individual commands**:
  * Step 1: Turn on the hallway light (Initialize workspace).
  * Step 2: Set thermostat to 72°F (Install Node.js).
  * Step 3: Speak greeting (Execute test suite).
* **The Marketplace Actions** are **Pre-configured smart home integrations** (e.g. hooking up a Philips Hue bulb is as easy as adding `uses: philips/hue-action`).

---

## 5. GitHub Actions Architecture & Flow Diagrams

### Event-Driven Topology
```text
 +-------------------------------------------------------------------------+
 |                            GitHub Cloud                                 |
 |                                                                         |
 |   [Event Trigger] ──> [Triggers Workflow] ──> [Allocates Runner Job]    |
 |    (e.g., Pull Request)   (.github/workflows/)                         |
 +----------------------------------+--------------------------------------+
                                    │ https (Port 443)
                                    ▼
                     +--------------+--------------+
                     |        GitHub Runner        |
                     |  - Runs Ubuntu/Windows/macOS|
                     |  - Executes steps in job    |
                     +-----------------------------+
```

### Flow Diagram: GitHub Actions CI/CD Pipeline Execution
```mermaid
sequenceDiagram
    autonumber
    Developer->>GitHub: Create Pull Request to main
    GitHub->>Workflow Parser: Trigger pull_request event
    Workflow Parser->>Workflow Parser: Parse .github/workflows/ci.yml
    Workflow Parser->>Runner Manager: Allocate ephemeral Ubuntu runner
    Runner Manager->>Runner: Start job
    Runner->>Runner: Step 1: actions/checkout@v4 (Clone repo)
    Runner->>Runner: Step 2: actions/setup-node@v4 (Install Node.js)
    Runner->>Runner: Step 3: Run Linter (npm run lint)
    Runner->>Runner: Step 4: Run Tests (npm test)
    alt Tests Succeed
        Runner-->>GitHub: Post green checkmark (Status: Success)
        GitHub->>Developer: Allow Merge
    else Tests Fail
        Runner-->>GitHub: Post red cross (Status: Failure)
        GitHub->>Developer: Block Merge & display logs
    end
    Runner Manager->>Runner: Destroy ephemeral runner instance
```

---

## 6. Internal Working

1. **Event Interception**: The GitHub events engine listens to all Git repository actions (pushes, pull requests, issue creations, or manual triggers).
2. **Runner Allocation**: GitHub assigns the job to a runner pool. By default, it allocates an ephemeral VM hosted in GitHub's cloud environment. If configured, it assigns the job to a **Self-Hosted Runner** running on your own servers.
3. **Execution & Log Streaming**: The runner executes the steps defined in the YAML file. It connects back to GitHub using secure HTTPS WebSockets to stream console logs and build metrics in real-time.
4. **Runner Destruction**: For cloud-hosted runners, the VM is destroyed immediately after the job finishes, guaranteeing that no data or credentials persist between runs.

---

## 7. Core Components & Concepts

1. **Workflow**: An automated procedure added to your repository. Defined in a YAML file under `.github/workflows/`.
2. **Event**: A specific activity that triggers a workflow run (e.g. `push`, `pull_request`, `schedule`).
3. **Job**: A set of steps executed sequentially on the same runner. Jobs run in parallel by default, but can be configured to depend on each other.
4. **Step**: An individual task that can run commands or reference a pre-built Action.
5. **Action**: Reusable extensions (packaged as JavaScript scripts or Docker containers) that simplify steps.
6. **Runner**: A server instance running the GitHub Actions runner application.

---

## 8. Installation & Setup: Bootstrapping a Self-Hosted Runner

If you need custom compilers, access to private cloud subnets, or larger compute nodes, you can bootstrap a **Self-Hosted Runner** on your own Linux server:

1. **Navigate to GitHub GUI**: Go to your repository -> **Settings** -> **Actions** -> **Runners** -> **New self-hosted runner**.
2. **Download the runner package**:
   ```bash
   mkdir -p actions-runner && cd actions-runner
   curl -o actions-runner-linux-x64.tar.gz -L \
     https://github.com/actions/runner/releases/download/v2.316.1/actions-runner-linux-x64-2.316.1.tar.gz
   tar xzf ./actions-runner-linux-x64.tar.gz
   ```
3. **Configure the runner**:
   Run the config script, pasting the registration token provided by the GitHub GUI:
   ```bash
   ./config.sh --url https://github.com/my-org/my-repo --token A1B2C3D4E5
   ```
4. **Install and start the runner as a systemd service**:
   ```bash
   sudo ./svc.sh install
   sudo ./svc.sh start
   ```
   *Verify the runner displays an "Idle" status in the GitHub dashboard.*
