# ☸️ Project 2: Kubernetes Monitoring Stack

## Overview
This project deploys a complete monitoring and visualization stack (Prometheus and Grafana) inside a Kubernetes (Minikube) cluster. The stack scrapes pod metrics and displays real-time graphics inside a Grafana dashboard.

---

## Configuration Files
* **[deployment.yaml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_2_K8s_Monitoring/deployment.yaml):** Provisions Prometheus and Grafana container pods.
* **[service.yaml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_2_K8s_Monitoring/service.yaml):** Exposes Prometheus on NodePort 30090 and Grafana on NodePort 30300.

---

## Execution Guide

### 1. Apply Manifests
Deploy the monitoring resources:
```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
```

### 2. Verify Resources
```bash
kubectl get pods -n monitoring
kubectl get svc -n monitoring
```

### 3. Open Dashboards
* Prometheus: `http://<Minikube-IP>:30090`
* Grafana: `http://<Minikube-IP>:30300` (Default credential: `admin`/`admin`)
