# 👷 Chapter 6: Jenkins CI/CD Architecture & Pipelines

Welcome to Chapter 6 of the **DevOps Master Handbook**. This chapter introduces Continuous Integration (CI), Jenkins distributed master-agent architecture, build triggers, and pipeline compilation schemas.

---

## 1. Introduction

**Jenkins** is an open-source automation server written in Java. It is the industry standard for orchestrating **Continuous Integration and Continuous Deployment (CI/CD)** pipelines, enabling development teams to automate building, testing, and deploying software projects reliably at scale.

---

## 2. Why do we need this?

In modern agile development cycles:
1. **Automate Compilation**: Automatically pull source code changes and trigger compilation builds whenever developers commit.
2. **Enforce Test Gates**: Run unit, integration, and security checks on every code change, preventing bugs from reaching staging.
3. **Orchestrate Pipelines-as-Code**: Declare execution stages using code definitions (Jenkinsfile) checkable into version control.
4. **Distribute Build Load**: Outsource heavy compilation loads from the controller server to distributed executor agents.

---

## 3. Problem it solves

Before automated CI servers like Jenkins:
* **Manual Build Fatigue**: Software compilation was done manually by release engineers. It took hours and was highly error-prone.
* **Late-Stage Integration Failures**: Developers worked in isolation for weeks. Merging code back to the main branch resulted in massive, hard-to-debug compilation errors (known as "Integration Hell").
* **Slow Feedback Loops**: Developers only learned if their code broke other modules days or weeks later during QA cycles.

Jenkins solves this by running integration pipelines on *every single commit*, providing feedback to developers within minutes.

---

## 4. Real-World Analogy

Think of Jenkins as an **Automated Car Assembly Factory**:
* **The Controller (Master Server)** is the **Factory Control Room**: It schedules tasks, directs parts, hosts the blueprints (Jenkinsfile), and monitors metrics. It does not perform the heavy assembly.
* **The Agents (Worker Nodes)** are the **Assembly Line Robots**: They execute the actual tasks (welding, painting) as commanded by the control room.
* **The Git Commit** is the **Arrival of Raw Metal**: It triggers the control room to start the assembly line.
* **The Jenkins Pipeline** is the **Step-by-Step Assembly Process**:
  * Step 1: Weld chassis (Compile code).
  * Step 2: Quality check (Execute tests).
  * Step 3: Paint (Package image).
  * Step 4: Drive out to dealership (Deploy to production).
  * If a quality check fails, the assembly line immediately halts (**Red Build**), and sirens ring (Slack alert).

---

## 5. Jenkins Architecture & Flow Diagrams

### Distributed Controller-Agent Architecture
The Controller coordinates jobs while Agents execute the shell processes, ensuring the Controller is not overloaded.

```text
 +-------------------------------------------------------------------------+
 |                            Jenkins Controller                           |
 |  - Schedules builds                                                     |
 |  - Manages Plugins                                                      |
 |  - Serves User Interface / Web Console                                  |
 +-------------------+--------------------------------+--------------------+
                     │ SSH (Port 22)                  │ SSH (Port 22)
                     ▼                                ▼
 +-------------------+------------+      +------------+--------------------+
 |           Agent 01             |      |           Agent 02             |
 |  - Node.js compiler environment|      |  - Docker daemon, CLI tools    |
 |  - Spawns build executors      |      |  - Compiles packaging targets  |
 +--------------------------------+      +--------------------------------+
```

### Flow Diagram: Git Webhook-Triggered Pipeline Lifecycle
```mermaid
sequenceDiagram
    autonumber
    Developer->>GitHub: Git push feature branch
    GitHub->>Jenkins Controller: Webhook notification (POST request)
    Jenkins Controller->>Queue: Enqueue build job
    Jenkins Controller->>Agent 02: Allocate execution node & checkout repository
    Note over Agent 02: Clone code to workspace/
    Agent 02->>Agent 02: Execute Stage 1: Build & Compile (e.g. npm run build)
    Agent 02->>Agent 02: Execute Stage 2: Test (e.g. npm test)
    alt Tests Pass
        Agent 02->>Artifact Registry: Upload package artifact (Stage 3: Deploy)
        Jenkins Controller-->>Developer: Status check: SUCCESS (Green Build)
    else Tests Fail
        Agent 02-->>Jenkins Controller: Build failed
        Jenkins Controller-->>Slack/Developer: Email alert: FAILED (Red Build)
    end
```

---

## 6. Internal Working

1. **Webhook Polling/Listening**: When a repository changes, GitHub calls the Jenkins controller API endpoint. Alternatively, Jenkins can poll the git daemon at regular intervals to detect updates.
2. **Master-Agent Communication**: The Controller connects to Agent nodes using SSH or Java Web Start (JNLP) ports. The controller transfers a tiny executable (`remoting.jar`) to the agent, creating a bi-directional command channel.
3. **Workspace Isolation**: Each build allocates a unique workspace subdirectory path on the agent node. Commands run isolated, and files are cleaned up upon build conclusion.

---

## 7. Core Subsystems & Components

1. **Controller (Master)**: The central dashboard, plugin engine, and scheduler.
2. **Agent (Node)**: A machine configured to execute build tasks scheduled by the controller.
3. **Executor**: A computational thread slot on an agent. An agent can host multiple parallel executors.
4. **Plugins**: Extensions that integrate Jenkins with other tools (Git, Slack, Docker, AWS, SonarQube).
5. **Jenkinsfile**: The configuration script defining the CI/CD pipeline steps.

---

## 8. Installation & Setup: Jenkins Bootstrap

Bootstrap Jenkins on an Ubuntu server instance:

1. **Install Java JDK** (Jenkins requires Java):
   ```bash
   sudo apt-get update
   sudo apt-get install -y openjdk-17-jdk
   ```
2. **Import Jenkins Repository Keys**:
   ```bash
   sudo wget -O /usr/share/keyrings/jenkins-keyring.asc \
     https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key
   echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] \
     https://pkg.jenkins.io/debian-stable binary/" | sudo tee \
     /etc/apt/sources.list.d/jenkins.list > /dev/null
   ```
3. **Install Jenkins**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y jenkins
   ```
4. **Start and enable the service**:
   ```bash
   sudo systemctl start jenkins
   sudo systemctl enable jenkins
   ```
5. **Fetch initial unlock password**:
   ```bash
   sudo cat /var/lib/jenkins/secrets/initialAdminPassword
   ```
   *Paste this key into the web interface at `http://<server-ip>:8080` to initialize setup.*
