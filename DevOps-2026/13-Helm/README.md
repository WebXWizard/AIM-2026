# ⛵ Chapter 13: Helm - Kubernetes Package Manager & Templating

Welcome to Chapter 13 of the **DevOps Master Handbook**. This chapter introduces Helm, detailing its architecture, chart structures, Jinja-like Go templating engine, release lifecycles, and package management parameters.

---

## 1. Introduction

**Helm** is the official package manager for Kubernetes. It simplifies the definition, installation, upgrade, and rollback of complex applications on Kubernetes clusters by packaging resources into single, version-controlled units called **Charts**.

---

## 2. Why do we need this?

In production Kubernetes environments, applications require many manifests (Deployments, Services, ConfigMaps, Secrets, Ingresses, RBAC Roles):
1. **Dynamic Templating**: Avoid hardcoding parameters (like namespace, domains, or replica counts) inside static YAML manifests. Use template variables instead.
2. **Package Lifecycle Management**: Install, upgrade, status-check, or roll back complete application stacks using single command lines.
3. **DRY Principle**: Avoid copy-pasting identical manifests for separate environments (dev, staging, prod). Share a single template and customize values using environment files.
4. **Dependency Resolution**: Automatically pull and install child charts required by your application (e.g. database engines required by your API).

---

## 3. Problem it solves

Before Helm package managers:
* **Manifest Sprawl**: Deploying a single application required managing 10+ separate static YAML files, resulting in configuration drift.
* **Complex Upgrades**: Upgrading an application version required running manual `sed` commands on static files or updating images inline, risking errors.
* **No Rolling Back**: If an upgrade crashed, there was no built-in system to roll back the entire resource stack to its previous state. SREs had to manually delete and recreate manifests.

Helm solved this by introducing **Charts** (templates parameterized by a single `values.yaml` file) and tracking execution states in Kubernetes secrets, enabling automated upgrades and rollbacks.

---

## 4. Real-World Analogy

Think of Helm as the **App Store (or Google Play Store) for Kubernetes**:
* **The Kubernetes Cluster** is your **Smart Phone**.
* **The Helm Chart** is the **App Package (e.g., .apk or .app file)**: It contains all the blueprints, dependencies, and configuration templates needed to run the app.
* **The `values.yaml` file** is the **App Settings Panel**: When you download a game, you toggle settings (e.g., music volume, graphics quality). The game code remains identical, but the settings customize the experience.
* **The Helm CLI** is the **Package Manager (like `apt` or `brew`)**:
  * Running `helm install` installs the app and its database dependencies.
  * Running `helm upgrade` updates the version.
  * Running `helm rollback` restores the previous app version instantly if the update bugs out.

---

## 5. Helm Architecture & Flow Diagrams

### Client-Only Architecture (Helm v3)
Helm v3 communicates directly with the Kubernetes API Server, using the user's local `kubeconfig` security permissions. This removes the legacy Tiller server-side agent, enhancing security.

```text
 +-------------------------------------------------------------------------+
 |                            Local Workstation                            |
 |                                                                         |
 |   +---------------+  Templates Compile  +-------------------+           |
 |   | Helm Chart    | ------------------> | Helm Engine (CLI) |           |
 |   | (HCL/YAML/Val)|                     +---------+---------+           |
 +---+---------------+                                   |                 |
                                                         | HTTPS (Port 443)|
                                                         v                 |
 +-------------------------------------------------------+-----------------+
 |                            Kubernetes Cluster                           |
 |                                                                         |
 |                        +---------------------+                          |
 |                        |  kube-apiserver     |                          |
 |                        +----------+----------+                          |
 |                                   | Deploy                              |
 |                                   v                                     |
 |                        +----------+----------+                          |
 |                        | App Pods & Services |                          |
 |                        +---------------------+                          |
 +-------------------------------------------------------------------------+
```

### Flow Diagram: Chart Compilation and Release Lifecycle
```mermaid
sequenceDiagram
    autonumber
    Developer->>Helm CLI: Run: helm install prod-web ./mychart -f values-prod.yaml
    Helm CLI->>Helm CLI: Load template files from templates/
    Helm CLI->>Helm CLI: Merge variables from values.yaml & values-prod.yaml
    Helm CLI->>Helm CLI: Compile template files into standard Kubernetes YAML
    Helm CLI->>kube-apiserver: Send HTTP POST manifest payload
    kube-apiserver->>etcd: Commit resource metadata state
    kube-apiserver->>kube-apiserver: Store Helm Release State as a Kubernetes Secret
    kube-apiserver-->>Helm CLI: Return resource success status
    Helm CLI-->>Developer: Output: Release "prod-web" has been deployed (Status: Deployed)
```

---

## 6. Internal Working

1. **Client-Side Templating**: When you trigger a command, Helm loads the files inside `templates/` and parses the Go template structures (e.g. `{{ .Values.replicaCount }}`). It replaces these placeholders with values resolved from the hierarchical `values.yaml` files, producing standard Kubernetes manifests.
2. **Release Tracking**: Helm tracks deployment history by creating secure Kubernetes **Secrets** inside the deployment namespace. The secret name is prefixed with `sh.helm.release.v1.<release-name>.<version>`. It stores the gzipped, base64-encoded state of the release, enabling metadata auditing and rollback checks.

---

## 7. Core Components & Subsystems

1. **Chart**: The packaging format containing templates, helper scripts, dependencies, and default variables.
2. **Release**: A running instance of a chart deployed to a Kubernetes cluster. You can run multiple releases of the same chart in different namespaces.
3. **Values File (`values.yaml`)**: The configuration parameters used to customize chart templates.
4. **Templates Directory (`templates/`)**: The YAML templates containing Go template placeholder codes.
5. **Charts Directory (`charts/`)**: Subfolder containing dependency charts.

---

## 8. Installation & Setup: Helm CLI Bootstrap

Bootstrap the Helm CLI on your workstation or administrator node:

1. **Install Helm via Script**:
   ```bash
   curl -fsSL -o get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3
   chmod 700 get_helm.sh
   ./get_helm.sh
   ```
2. **Verify Installation**:
   ```bash
   helm version
   # Returns client version metadata details
   ```
3. **Add Community Helm Repositories**:
   Add the Bitnami repository (houses popular database and web stack charts):
   ```bash
   helm repo add bitnami https://charts.bitnami.com/bitnami
   helm repo update
   ```
4. **Search for available packages**:
   ```bash
   helm search repo nginx
   # Lists available Nginx chart versions and descriptions
   ```
