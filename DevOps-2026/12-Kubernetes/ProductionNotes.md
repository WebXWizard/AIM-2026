# 🏭 Production Operations & Best Practices: Kubernetes

This document details how companies manage production-grade Kubernetes clusters, secure container boundaries, tune resource limits, and avoid common administration mistakes.

---

## 1. Production Example: Multi-Tenant Enterprise Cluster Isolation

In enterprise environments, sharing a single cluster across multiple development teams requires strict multi-tenant isolation policies:

```text
 Kubernetes Cluster
 ├── Namespace: team-alpha
 │   ├── NetworkPolicy (Deny ingress from other namespaces)
 │   └── ResourceQuota (Limit: 4 CPUs, 8GB RAM max)
 └── Namespace: team-beta
     ├── NetworkPolicy (Deny ingress from other namespaces)
     └── ResourceQuota (Limit: 8 CPUs, 16GB RAM max)
```

1. **Namespaces Isolation**: Split teams or environments (dev, staging, prod) into separate namespaces.
2. **Resource Quotas**: Enforce quotas (`ResourceQuota` objects) at the namespace level to prevent a single team from consuming all cluster CPU and RAM resources.
3. **Network Policies**: Restrict pod-to-pod communication between namespaces using `NetworkPolicy` objects, enforcing default-deny firewalls.

---

## 2. Real DevOps Scenario: Remediating Resource Starvation Outages

### Problem
A production node hosting critical user APIs crashed. Investigation showed that a non-critical log analysis container had a memory leak. Because it had no resource limits configured, it consumed 100% of the host VM's RAM, causing the host OS to freeze and terminating all neighboring critical pods.

### Resolution
We implemented cluster-wide resource controls and QoS (Quality of Service) configurations:

1. **Enforced Resource Limits**: Modified all deployment manifests to require CPU/Memory requests and limits:
   ```yaml
   resources:
     requests:
       memory: "128Mi"
       cpu: "250m"
     limits:
       memory: "256Mi"
       cpu: "500m"
   ```
2. **Setup LimitRanges**: Configured a `LimitRange` policy on namespaces to automatically inject default limits if developers forget to define them.
3. **Quality of Service (QoS)**: By configuring requests equal to limits, pods receive a **Guaranteed** QoS class. If the node runs low on memory, the kernel will terminate **BestEffort** pods (no limits) first, protecting guaranteed pods from eviction.

---

## 3. Security Best Practices

1. **Disable Root Execution**: Force containers to run as non-root users:
   ```yaml
   securityContext:
     runAsNonRoot: true
     runAsUser: 10001
   ```
2. **Restrict Host Access**: Deny pods access to the host's namespaces, ports, or PID systems.
3. **Use NetworkPolicies**: Enforce default-deny policies, allowing traffic *only* on required app ports.

---

## 4. Performance Optimization

1. **Configure Liveness and Readiness Probes**: Ensure the cluster only routes traffic to pods that are fully initialized and healthy:
   ```yaml
   readinessProbe:
     httpGet:
       path: /healthz
       port: 8080
     initialDelaySeconds: 5
     periodSeconds: 10
   ```
2. **Enable Horizontal Pod Autoscaling (HPA)**: Scale the count of pod replicas automatically based on real-time CPU or memory utilization.
3. **Fine-tune DNS Caching**: Enable node-local DNS cache to reduce DNS query latencies to CoreDNS.

---

## 5. Common Configuration Mistakes

* **Not Defining Resource Limits**: Running pods without memory limits, allowing memory leaks to starve nodes and crash adjacent applications.
* **Using `latest` Image Tags**: Deploying pods using the `latest` tag. If a broken base image is pushed, nodes pulling it will fail to start.
* **Missing Readiness Probes**: Deploying updates without readiness checks, leading the service to route traffic to pods that are still executing startup scripts, causing downtime.
* **Running single replicas**: Running stateless services with `replicas: 1`, leaving the app vulnerable to downtime during node upgrades or maintenance.
