# 💻 Chapter 13 Projects: Sub-Charts & Ingress Templating

This document details a mini project (Managing Sub-Chart Dependencies) and an assignment (Conditional Ingress Manifest compilation).

---

## 🚀 Mini Project: Node.js Chart with Redis Sub-Chart Dependency

### Objective
Configure a custom Helm Chart named `node-stack` that declares a dependency on the community Redis sub-chart, managing token pass variables and auto-downloading dependency modules.

### Project Steps

#### 1. Generate the Chart
```bash
cd /tmp
helm create node-stack
```

#### 2. Declare Dependencies (`node-stack/Chart.yaml`)
Open `/tmp/node-stack/Chart.yaml` and append the dependencies block:
```yaml
apiVersion: v2
name: node-stack
description: A Node.js application stack utilizing Redis caching.
type: application
version: 1.0.0
appVersion: "1.0.0"

# Declare sub-chart dependency
dependencies:
  - name: redis
    version: "17.11.3"
    repository: "https://charts.bitnami.com/bitnami"
    condition: redis.enabled
```

#### 3. Configure values (`node-stack/values.yaml`)
Configure default variables and specify values passed directly to the child Redis chart:
```yaml
replicaCount: 1

image:
  repository: node-app
  tag: "latest"

# Sub-Chart Dependency Values
redis:
  enabled: true
  auth:
    enabled: true
    password: "secure_redis_pass_123"
  architecture: standalone
```

#### 4. Download dependency charts
Run the command to parse `Chart.yaml` and download the Redis package to the `charts/` subfolder:
```bash
helm dependency update ./node-stack
```
*Verify the downloaded `.tgz` archive exists inside `node-stack/charts/`.*

#### 5. Verify compilation
```bash
helm template test-run ./node-stack
# Review output to confirm both the Node.js templates and Redis manifests are compiled
```

---

## 📝 Assignment: Conditional Ingress Template with Loops

### Task Description
Add a dynamic Ingress template to your `custom-web` chart:

1.  Create a file named `custom-web/templates/ingress.yaml`.
2.  Wrap the entire manifest inside an `if` block checking if `{{ if .Values.ingress.enabled }}` is true.
3.  Use the `range` loop function to iterate over hosts configured inside `values.yaml`:
    ```yaml
    {{- range .Values.ingress.hosts }}
    - host: {{ .host | quote }}
      http:
        paths:
          {{- range .paths }}
          - path: {{ .path }}
            pathType: {{ .pathType }}
            backend:
              service:
                name: {{ $.Release.Name }}-service
                port:
                  number: 80
          {{- end }}
    {{- end }}
    ```
4.  Test compiling the template locally. Verify it outputs the Ingress manifest when enabled is true, and outputs nothing when set to false.

### Submission Guidelines
Submit your `ingress.yaml` template code blocks, and paste the `helm template` output confirming conditional routing compilation.
```
