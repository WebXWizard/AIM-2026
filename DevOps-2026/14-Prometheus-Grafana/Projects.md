# 💻 Chapter 14 Projects: Kubernetes Monitoring Stack

This document details a mini project (Deploying Prometheus and Grafana on Kubernetes) and an assignment (Building custom Grafana Dashboards).

---

## 🚀 Mini Project: Deploying the Prometheus-Grafana stack on Kubernetes

### Objective
Deploy a full-scale monitoring stack inside a Kubernetes cluster namespace:
1.  Use the community **kube-prometheus-stack** Helm Chart.
2.  Configure Node Exporter daemonsets to scrape node host metrics.
3.  Deploy Prometheus Operator and Grafana instances.
4.  Expose the Grafana service port to access dashboards.

### Project Steps

#### Step 1: Create a dedicated Namespace
```bash
kubectl create namespace monitoring
```

#### Step 2: Add Prometheus Community Helm Repository
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
```

#### Step 3: Configure chart values
Create a file named `values-override.yaml` to specify target configurations:
```yaml
# Disable default alertmanager if running locally with resource constraints
alertmanager:
  enabled: true

# Enable Grafana installation
grafana:
  enabled: true
  adminPassword: "secure_monitoring_admin_pass"
  service:
    type: NodePort
    nodePort: 31000
```

#### Step 4: Install the Monitoring stack release
```bash
helm install monitor-stack prometheus-community/kube-prometheus-stack \
  -f values-override.yaml \
  --namespace monitoring
```

#### Step 5: Verify resources status
```bash
kubectl get pods,svc -n monitoring
# Confirm all controllers, operators, and scrapers are running
```

#### Step 6: Access Grafana Dashboard
1. Retrieve Minikube IP address: `minikube ip`.
2. Open `http://<MINIKUBE_IP>:31000` in a browser.
3. Log in using username `admin` and password `secure_monitoring_admin_pass`.
4. Go to **Dashboards** and search for pre-loaded Kubernetes metrics dashboards (e.g. *Kubernetes / Compute Resources / Namespace (Pods)*).

---

## 📝 Assignment: Exporting a Custom Dashboard Schema JSON

### Task Description
Create and export a custom Grafana dashboard mapping host performance metrics:

1.  Inside your Grafana interface, create a new blank dashboard.
2.  Add a panel named **CPU Utilization**:
    *   Query type: Prometheus
    *   PromQL query: `(1 - sum(rate(node_cpu_seconds_total{mode="idle"}[5m])) by (instance) / sum(rate(node_cpu_seconds_total[5m])) by (instance)) * 100`
    *   Visualization: Time Series Graph
3.  Add a second panel named **Memory Usage**:
    *   PromQL query: `(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100`
    *   Visualization: Stat panel gauge
4.  Save the dashboard. Go to dashboard settings, click **JSON Model**, copy the JSON schema, and save it locally as `dashboard_schema.json`.

### Submission Guidelines
Submit your `dashboard_schema.json` file code, and paste a screenshot or text summary confirming panel configurations.
```
