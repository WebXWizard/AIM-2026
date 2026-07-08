# 🧪 Chapter 13 Labs: Custom Chart Creation & Upgrades

Hands-on exercises to bootstrap custom Helm charts, configure variables injection, test template rendering, and manage package upgrades.

---

## 🛠️ Lab 1: Building a Custom Helm Chart from Scratch

### Goal
Generate a custom Helm Chart named `custom-web`, configure template variables, test compilation locally, and deploy the release to your cluster.

---

### Step-by-Step Instructions

#### Step 1: Generate the Chart Skeleton template
```bash
cd /tmp
helm create custom-web
```
*Inspect the created files directory using `tree custom-web` to understand the default files layout.*

#### Step 2: Simplify the Chart configuration
We will customize the chart to deploy a basic Nginx service. Delete default templates to start clean:
```bash
rm -f custom-web/templates/*
```

#### Step 3: Create the Configured Templates

Create the deployment template `/tmp/custom-web/templates/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-web
  labels:
    app: {{ .Release.Name }}-web
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}-web
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-web
    spec:
      containers:
        - name: web-container
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          ports:
            - containerPort: {{ .Values.image.port }}
```

Create the service template `/tmp/custom-web/templates/service.yaml`:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-service
spec:
  type: {{ .Values.service.type }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: {{ .Values.image.port }}
  selector:
    app: {{ .Release.Name }}-web
```

#### Step 4: Configure values (`custom-web/values.yaml`)
Open and overwrite `/tmp/custom-web/values.yaml` with the following variables:
```yaml
replicaCount: 2

image:
  repository: nginx
  tag: "1.25.3-alpine"
  port: 80

service:
  type: ClusterIP
  port: 80
```

#### Step 5: Test template compilation locally
Verify that variables merge and compile cleanly without syntax errors:
```bash
helm template test-run ./custom-web
# Review compiled output displaying merged Release.Name and Values details
```

#### Step 6: Install the Release
```bash
helm install my-web ./custom-web
```

#### Step 7: Check release status
```bash
helm list
kubectl get deploy,pods,svc | grep my-web
```
*Confirm the deployment and 2 pods are running successfully.*

---

## 🛠️ Lab 2: Upgrading and Rolling back Releases

### Goal
Apply configuration changes to a release using dynamic value overrides, audit history revisions, and roll back changes.

---

### Step-by-Step Instructions

#### Step 1: Upgrade the release to scale replicas
We want to scale the replicas count from 2 to 3. Upgrade the release using the `--set` option override:
```bash
helm upgrade my-web ./custom-web --set replicaCount=3
```

#### Step 2: Verify the upgrade
Check active pod counts:
```bash
kubectl get pods | grep my-web
# Verify 3 pods are now active
```

#### Step 3: Check release history revisions
```bash
helm history my-web
```
*Output showing Revision 1 (initial install) and Revision 2 (upgrade status).*

#### Step 4: Execute a rollback
Roll back the application state to revision 1:
```bash
helm rollback my-web 1
```

#### Step 5: Verify rollback status
```bash
kubectl get pods | grep my-web
# Verify pod count automatically scales back down to 2
```
```
