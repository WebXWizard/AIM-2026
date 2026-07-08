# 💻 Helm Commands & Chart Configurations

This document details Helm chart folder structures, explains package configuration manifests line-by-line, and covers cluster package administration using the `helm` CLI.

---

## 1. Directory Structure: Helm Chart Layout

A standard Helm chart organizes templates, default variables, metadata, and dependencies into a structured hierarchy:

```text
my-app-chart/
├── Chart.yaml         -> Metadata file defining chart name, version, and apiVersion
├── values.yaml        -> Default input variables and parameters for the templates
├── templates/         -> Folder housing Go-templated Kubernetes YAML manifests
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── _helpers.tpl   -> Helper templates and reusable named blocks definitions
│   └── NOTES.txt      -> Text displayed in console after installation completes
└── charts/            -> Directory housing dependency charts
```

---

## 2. Configuration Files Explained Line-by-Line

### A. The Chart Metadata Manifest (`Chart.yaml`)

This configuration registers metadata, versions, and application details.

```yaml
apiVersion: v2
# Line Explanation: Specifies the Helm chart API version. v2 is the standard for Helm v3.

name: production-web
# Line Explanation: The name of the package. Used during search and packaging operations.

description: A production Nginx web application chart for Kubernetes
type: application
# Line Explanation: Defines the chart type. "application" runs workload pods; "library" provides helper code.

version: 1.2.0
# Line Explanation: The version of the Chart package. Incremented during config adjustments.

appVersion: "1.25.3"
# Line Explanation: The version of the application code running inside the container (e.g. Nginx version).
```

### B. The Configuration Values File (`values.yaml`)

This file contains default values passed to the templates inside the `templates/` folder.

```yaml
replicaCount: 3
# Line Explanation: Default count of Pod replicas to scale.

image:
  repository: nginx
  tag: "1.25.3-alpine"
  pullPolicy: IfNotPresent
# Line Explanation: Configures image settings. IfNotPresent avoids downloading if the layer exists on the host.

service:
  type: ClusterIP
  port: 80
# Line Explanation: Sets the default Service type and listening port.

ingress:
  enabled: true
  hosts:
    - host: api.example.com
      paths:
        - path: /
          pathType: Prefix
# Line Explanation: Toggle switches for Ingress routing configurations.
```

---

## 3. Command Reference Guide: Helm CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Package Lifecycles

#### 1. `helm install` (Deploy a Chart Release)
* **Syntax**: `helm install [release_name] [chart_path] [options]`
* **Common Options**:
  * `-f <values_file>`: Pass custom values overrides.
  * `--namespace <ns>`: Target namespace.
  * `--create-namespace`: Create the namespace if it does not exist.
* **Command Example**:
  ```bash
  helm install prod-web ./my-app-chart -f values-prod.yaml --namespace production --create-namespace
  ```
* **Production Use Case**: Deploying a new application microservice stack to target staging or production namespaces.

#### 2. `helm upgrade` (Update a Release)
* **Syntax**: `helm upgrade [release_name] [chart_path] [options]`
* **Common Options**:
  * `--install`: If the release does not exist, install it instead of returning error.
  * `--atomic`: Roll back changes automatically if the upgrade fails.
* **Command Example**:
  ```bash
  helm upgrade prod-web ./my-app-chart -f values-prod.yaml --install --atomic
  ```
* **Production Use Case**: Deploying application updates, ensuring automated rollbacks occur if pods fail readiness probes.

---

### B. Maintenance & Inspection

#### 3. `helm template` (Compile Manifests locally)
* **Syntax**: `helm template [release_name] [chart_path] [options]`
* **Command Example**:
  ```bash
  helm template test-run ./my-app-chart -f values-prod.yaml
  ```
* **Production Use Case**: Debugging template compilation errors locally without connecting to or modifying active Kubernetes clusters.

#### 4. `helm rollback` (Undo Upgrades)
* **Syntax**: `helm rollback [release_name] [revision_number] [options]`
* **Command Example**:
  ```bash
  helm rollback prod-web 2
  ```
* **Production Use Case**: Fast rollback of a failed deployment to a previous healthy revision (e.g. revision 2) to restore service.
```
