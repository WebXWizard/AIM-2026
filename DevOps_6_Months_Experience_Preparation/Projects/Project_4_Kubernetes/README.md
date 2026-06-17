# ☸️ Project 4: Kubernetes Application Deployment

## Overview
This project deploys a secure, scaling, self-healing frontend application stack inside a local Kubernetes (Minikube) cluster. It registers a custom environment ConfigMap, Base64 secrets, an Nginx deployment spanning three pod instances with resource limits, liveness/readiness probes, and exposes them publicly via a NodePort Service.

---

## Configuration Files
* **[configmap-secret.yaml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_4_Kubernetes/configmap-secret.yaml):** Stores application environment variables and Base64 encoded secure DB keys.
* **[deployment.yaml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_4_Kubernetes/deployment.yaml):** Provisions 3 Nginx container replicas, loading environment values from the ConfigMap and Secrets, while setting scheduling CPU/Memory bounds and HTTP readiness check metrics.
* **[service.yaml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_4_Kubernetes/service.yaml):** Provisions NodePort routing access (opening port 30080 externally).

---

## Execution Guide

### 1. Launch Minikube Cluster
```bash
minikube start
```

### 2. Apply Kubernetes Manifests
Apply configurations in logical order (dependencies first):
```bash
kubectl apply -f configmap-secret.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
```

### 3. Verify Deployment State
```bash
kubectl get all
kubectl describe deployment devops-6mo-app
kubectl get endpoints devops-6mo-service
```

### 4. Test Local Reachability
```bash
minikube service devops-6mo-service --url
# Or run direct curl query
curl http://$(minikube ip):30080
```
