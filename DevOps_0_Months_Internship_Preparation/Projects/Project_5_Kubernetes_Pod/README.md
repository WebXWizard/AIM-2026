# ☸️ Project 5: Kubernetes Deployment (Minikube)

## Architecture Overview
This project configures a scalable, self-healing frontend deployment inside a local Kubernetes (Minikube) cluster. The deployment provisions three replicas of an Nginx web app, coupled with a NodePort service container exposing port 80 to host machine port 30080.

---

## Pre-requisites
1. **Minikube Installed**: Local Kubernetes cluster driver.
2. **Kubectl CLI**: Interfacing terminal client.

---

## Step-by-Step Execution Guide

### Step 1: Start the cluster
```bash
minikube start
```

### Step 2: Apply the Configurations
1. Apply the deployment manifest to launch pods:
   ```bash
   kubectl apply -f deployment.yaml
   ```
2. Apply the service manifest to expose pods:
   ```bash
   kubectl apply -f service.yaml
   ```

### Step 3: Verify Pod and Service Status
1. Check running pods:
   ```bash
   kubectl get pods -l app=intern-web
   ```
2. Check active services:
   ```bash
   kubectl get services devops-intern-service
   ```

### Step 4: Scale the Deployment
1. Scale up from 3 to 5 replicas dynamically:
   ```bash
   kubectl scale deployment devops-intern-deployment --replicas=5
   ```
2. Verify:
   ```bash
   kubectl get pods
   ```
