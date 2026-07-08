# 🚀 Phase 5: CI/CD Pipelines & Deployment (Days 16–20)

This phase covers Continuous Integration and Continuous Deployment (CI/CD) pipelines, webhook triggers, orchestrators like Jenkins and GitHub Actions, and deployment patterns.

---

## 🏗️ CI/CD Core Lifecycle

Continuous Integration (CI) and Continuous Delivery/Deployment (CD) automate the transition from source code commits to live production releases.

```mermaid
graph LR
    Code["Code Commit"] --> Build["Build & Compile"]
    Build --> Test["Unit & Integration Tests"]
    Test --> Quality["Quality Gates (SonarQube)"]
    Quality --> Security["Security Scanning (Trivy)"]
    Security --> Package["Publish Artifact (Nexus/ECR)"]
    Package --> Deploy["Deploy to Target (K8s/EC2)"]
    
    style Code fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Test fill:#aec7e8,stroke:#333,stroke-width:2px
    style Quality fill:#ffbb78,stroke:#333,stroke-width:2px
    style Package fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style Deploy fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

* **Continuous Integration**: The practice of automating the compilation, building, and testing of code changes as soon as developers commit them to a shared branch.
* **Continuous Delivery**: Automates the build and test process, staging the final package for manual approval before production deployment.
* **Continuous Deployment**: Fully automates the lifecycle; every change that passes build/test phases is automatically released to production without manual gatekeepers.

---

## 🔀 Orchestrators: Jenkins vs. GitHub Actions

| Feature | Jenkins | GitHub Actions |
| :--- | :--- | :--- |
| **Hosting Model** | Self-hosted (requires dedicated server management). | SaaS / Cloud-hosted by GitHub (supports self-hosted runners too). |
| **Pipeline Definition**| Jenkinsfile (Groovy syntax: Declarative or Scripted). | Workflow YAML file (`.github/workflows/*.yml`). |
| **Plugin Ecosystem** | Massive, community-driven database of 1,800+ plugins. | Marketplace of pre-packaged, community-reusable Actions. |
| **Kubernetes Integration**| Strong agent support via Jenkins Kubernetes plugin. | Supported using standard Kubernetes CLI Actions. |

---

## 📡 Webhook Automations

Webhooks are automated HTTP requests sent from a source system (like GitHub) to a target system (like Jenkins) when an event occurs (e.g., `git push` or `pull_request`).

```mermaid
sequenceDiagram
    autonumber
    Developer->>GitHub: Push Commits
    GitHub->>GitHub: Trigger Event Hooks
    GitHub->>Jenkins: HTTP POST (Payload: commit hash, repository URL)
    Jenkins->>Jenkins: Verify payload, trigger Pipeline build
    Jenkins-->>GitHub: Return HTTP 200 OK
```

---

## 🎨 Production Deployment Strategies

### Blue-Green Deployments
Two identical physical environments are maintained: **Blue** (active traffic) and **Green** (idle environment where the new release is deployed and tested).

```mermaid
graph TD
    Router["Traffic Router (load balancer)"] -->|Active Traffic| Blue["Blue Environment (v1.0.0)"]
    Router -.->|Idle / Test Traffic| Green["Green Environment (v2.0.0)"]
    
    style Blue fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Green fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

*When Green tests pass, the router switches target paths, instantly routing live traffic to the Green environment. Allows near-zero downtime and immediate rollback.*

### Canary Deployments
Gradually roll out the new version to a small subset of servers or users (e.g., 5% of traffic) before rolling it out to the entire infrastructure.

```text
               ┌─── [ Router ] ───┐
               │                  │
         (90% Traffic)       (10% Traffic)
               │                  │
               ▼                  ▼
      [ Stable Pool (v1.0) ]  [ Canary Pool (v2.0) ]
```

---

## 🐞 Pipeline Troubleshooting Guide

### 1. Webhook Payload Authentication Failures
**Symptom**: GitHub logs indicate `403 Forbidden` or `401 Unauthorized` responses from the Jenkins URL hook.
```text
Fix Steps:
1. Ensure the Jenkins User API Token is correct.
2. In GitHub settings, verify that the Secret Token matches the hash expected by the Jenkins plugin.
3. If Jenkins is behind a firewall, ensure you whitelist GitHub's webhook IP ranges.
```

### 2. Jenkins Agent Out-Of-Disk Crashes
**Symptom**: Builds freeze or crash outputting `No space left on device` during workspace checkout.
```bash
# 1. Clean up unused workspace folders on the agent node
rm -rf /var/lib/jenkins/workspace/*@tmp

# 2. Configure Jenkins discarder settings in Jenkinsfile
# Add options block to discard old builds:
# options { buildDiscarder(logRotator(numToKeepStr: '10')) }
```
