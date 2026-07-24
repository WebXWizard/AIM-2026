# 📘 DevOps Interview Bible - Volume 9: Kubernetes (Part 2: Q76 to Q150+)

> **Domain:** Auto Scaling (HPA/VPA/KEDA), Helm, CRDs & Operators, Security Hardening & Troubleshooting  
> **Target Audience:** Junior to Lead DevOps / K8s Engineers / SREs  
> **Contents:** Questions 76 - 150+

---

## 📑 Table of Contents (Part 2)
- [Section 6: Kubernetes Auto Scaling (HPA, VPA, Cluster Autoscaler, KEDA) (Q76 - Q90)](#section-6-kubernetes-auto-scaling-hpa-vpa-cluster-autoscaler-keda-q76---q90)
- [Section 7: Package Management with Helm (Q91 - Q105)](#section-7-package-management-with-helm-q91---q105)
- [Section 8: Custom Resources (CRDs), Operators & Service Mesh (Q106 - Q120)](#section-8-custom-resources-crds-operators--service-mesh-q106---q120)
- [Section 9: Security Hardening & Network Policies (Q121 - Q135)](#section-9-security-hardening--network-policies-q121---q135)
- [Section 10: Production Outage Scenarios & Troubleshooting (Q136 - Q150+)](#section-10-production-outage-scenarios--troubleshooting-q136---q150)

---

## Section 6: Kubernetes Auto Scaling (HPA, VPA, Cluster Autoscaler, KEDA) (Q76 - Q90)

### Q76: What is Horizontal Pod Autoscaler (HPA)?
**Answer:**
Automatically scales the number of Pod replicas in a Deployment or StatefulSet up or down based on observed CPU/Memory utilization or custom metrics.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web-app-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web-app
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

### Q77: What component is required for HPA to read CPU/Memory metrics?
**Answer:**
**Metrics Server** (`metrics-server`). Collects resource metrics from `kubelet` summary API and exposes them via `metrics.k8s.io` API.

---

### Q78: What is Vertical Pod Autoscaler (VPA)?
**Answer:**
Automatically adjusts CPU and Memory **Resource Requests and Limits** of existing containers to fit actual usage patterns over time.

---

### Q79: Can you run HPA and VPA together on the same Pods for CPU/Memory?
**Answer:**
NO! If HPA and VPA both auto-scale on CPU/Memory, they enter a race condition loop.
* *Exception:* HPA scaling on custom business metrics (e.g. SQS queue depth) CAN be paired with VPA scaling on CPU/Memory.

---

### Q80: What is Cluster Autoscaler vs Karpenter?
**Answer:**
* **Cluster Autoscaler:** Scales up worker node EC2 instances when pods cannot be scheduled due to insufficient cluster capacity (`Pending` pods).
* **Karpenter (Next-Gen):** High-performance node autoscaler designed by AWS that launches optimal EC2 instance types directly without using Auto Scaling Groups in seconds.

---

### Q81: What is KEDA (Kubernetes Event-Driven Autoscaling)?
**Answer:**
An advanced autoscaler that scales Kubernetes workloads from **0 to N pods** based on external event sources (Kafka lag, AWS SQS queue depth, Prometheus metrics, RabbitMQ).

---

### Q82: How does HPA scale down gracefully (Cooldown / Stabilization Window)?
**Answer:**
HPA enforces a stabilization window (default = 5 minutes) before scaling down to prevent flapping (rapidly scaling up and down due to brief metric fluctuations).

---

### Q83: What is KEDA Scale to Zero feature?
**Answer:**
Allows scaling deployment pods down to **0 replicas** when event queue is empty, saving 100% compute costs until new messages arrive.

---

### Q84: How do you auto-scale Pods based on custom Prometheus metrics?
**Answer:**
Install **Prometheus Adapter**, which registers custom metrics into the Kubernetes `custom.metrics.k8s.io` API for HPA consumption.

---

### Q85: What formula does HPA use to calculate desired replica count?
**Answer:**
$$\text{DesiredReplicas} = \left\lceil \text{CurrentReplicas} \times \left( \frac{\text{CurrentMetricValue}}{\text{TargetMetricValue}} \right) \right\rceil$$

---

### Q86: What is `behavior` block in HPA v2?
**Answer:**
Allows fine-grained control over scale-up and scale-down rates (e.g., limit scale-down to max 10% of pods per minute).

---

### Q87: What is VPA `UpdateMode` (`Off`, `Initial`, `Recreate`, `Auto`)?
**Answer:**
* `Off`: Recommends resource adjustments only (no pod changes).
* `Recreate` / `Auto`: Recreates pods automatically to apply new resource requests.

---

### Q88: How does Cluster Autoscaler determine when to scale down nodes?
**Answer:**
When a node's total requested resources drop below 50% for 10+ minutes and all running pods can be rescheduled on other nodes.

---

### Q89: How do you prevent Cluster Autoscaler from terminating a node running a critical pod?
**Answer:**
Annotate the pod: `cluster-autoscaler.kubernetes.io/safe-to-evict: "false"`.

---

### Q90: What is Node Over-Provisioning in K8s?
**Answer:**
Running low-priority pause pods with negative priority cut-off. When real workloads arrive, K8s evicts pause pods instantly, giving new pods instant zero-wait node space while triggering Cluster Autoscaler in background.

---

## Section 7: Package Management with Helm (Q91 - Q105)

### Q91: What is Helm and why is it called the package manager for Kubernetes?
**Answer:**
Helm automates defining, installing, upgrading, and versioning Kubernetes applications using templated packages called **Helm Charts**.

---

### Q92: Explain Helm Chart directory structure.
**Answer:**
```text
my-chart/
├── Chart.yaml          # Metadata (Name, version, appVersion)
├── values.yaml         # Default configuration values
├── templates/          # Templated Kubernetes manifests
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── _helpers.tpl    # Template helper macros
│   └── NOTES.txt       # Post-installation text
└── charts/             # Chart dependencies
```

---

### Q93: Explain Helm 2 vs Helm 3. Why was Tiller removed?
**Answer:**
* **Helm 2:** Required a server-side cluster daemon called **Tiller** running as root. Tiller posed severe security vulnerabilities (bypassed RBAC).
* **Helm 3:** **Removed Tiller completely.** Operates client-side using direct user `kubeconfig` authentication and stores release state in Secret objects inside the release namespace.

---

### Q94: What is `values.yaml` vs `--set` flag?
**Answer:**
* `values.yaml`: Default parameter file inside the chart.
* `--set`: Overrides specific values via CLI (`helm install my-app ./my-chart --set replicaCount=5`).

---

### Q95: Explain basic Helm Templating Syntax (`{{ .Values.name }}`).
**Answer:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-{{ .Values.appName }}
spec:
  replicas: {{ .Values.replicaCount | default 2 }}
```

---

### Q96: How do you test a Helm chart template output without deploying it to cluster?
**Answer:**
```bash
helm template my-release ./my-chart --debug
```

---

### Q97: Top Helm CLI Commands every DevOps engineer must know.
**Answer:**

```bash
# Add Helm Repository
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update

# Install / Upgrade Release
helm upgrade --install my-nginx ingress-nginx/ingress-nginx -n ingress --create-namespace

# List Installed Releases
helm list -A

# Rollback Release to Previous Revision
helm rollback my-nginx 1

# Uninstall Release
helm uninstall my-nginx -n ingress
```

---

### Q98: What is `Chart.yaml` `version` vs `appVersion`?
**Answer:**
* `version`: Version of the Helm Chart package (semver, e.g. `1.2.0`).
* `appVersion`: Version of the underlying application software inside (e.g. Nginx `1.24.0`).

---

### Q99: What is Helm Subcharts and Dependencies?
**Answer:**
Allows a parent chart to declare and install dependent subcharts (e.g. an App Chart declaring PostgreSQL as a dependency in `Chart.yaml`).

---

### Q100: How do you package and publish a custom Helm Chart?
**Answer:**
```bash
helm package ./my-chart
# Creates my-chart-1.0.0.tgz artifact
```
Publish to artifact registries like ChartMuseum, OCI ECR, or GitHub Pages.

---

### Q101: What is `helm lint`?
**Answer:**
Examines a chart for syntax errors, formatting flaws, and missing required metadata files.

---

### Q102: How does Helm track Release state?
**Answer:**
Stores release history metadata inside base64-encoded **Kubernetes Secret** objects within the target release namespace.

---

### Q103: What is `helm diff` plugin?
**Answer:**
A popular plugin (`helm diff upgrade`) showing a colored diff preview of changes before executing a `helm upgrade`.

---

### Q104: What is `helm dependency update`?
**Answer:**
Downloads missing dependent subcharts listed in `Chart.yaml` into the `charts/` folder.

---

### Q105: How do you override values using multiple environment files in Helm?
**Answer:**
```bash
helm upgrade --install my-app ./my-chart -f values.yaml -f values-production.yaml
```

---

## Section 8: Custom Resources (CRDs), Operators & Service Mesh (Q106 - Q120)

### Q106: What is a Custom Resource Definition (CRD)?
**Answer:**
Extends the Kubernetes API by introducing custom domain-specific API objects (e.g., `kind: Database`, `kind: Certificate`, `kind: Prometheus`).

---

### Q107: What is the Operator Pattern in Kubernetes?
**Answer:**
Combines **Custom Resources (CRDs)** with a custom **Controller** loop. An Operator encapsulates human operational knowledge (automated backups, failovers, upgrades) for complex stateful applications.

```text
[ User submits CRD: kind: PostgresDB ] ---> [ Custom Operator Controller ] ---> Manages StatefulSets, Backups, Failovers automatically
```

---

### Q108: Give examples of popular Kubernetes Operators used in production.
**Answer:**
1. **Prometheus Operator:** Manages monitoring stacks (`ServiceMonitor`, `PrometheusRule`).
2. **Cert-Manager Operator:** Automates Let's Encrypt SSL certificate issuance (`Certificate`).
3. **Strimzi Operator:** Manages Apache Kafka clusters.
4. **Argo CD Operator:** Manages GitOps deployments.

---

### Q109: What is GitOps?
**Answer:**
An operational framework where Git repository is the single source of truth for infrastructure and application state. Automated agents (Argo CD, Flux) sync cluster state to match Git continuously.

---

### Q110: Compare Argo CD vs Flux CD.
**Answer:**
* **Argo CD:** Features rich web UI, enterprise multi-tenant RBAC, and visual sync status.
* **Flux CD:** Lightweight, CLI-centric, modular GitOps toolkit native to Kubernetes.

---

### Q111: What is a Service Mesh (Istio, Linkerd)?
**Answer:**
A dedicated infrastructure layer managing transparent service-to-service communication, providing mTLS encryption, traffic routing, circuit breaking, and distributed tracing via sidecar proxies.

---

### Q112: How does Istio inject sidecar proxies automatically?
**Answer:**
Uses a **Mutating Admission Webhook**. When a namespace is labeled `istio-injection=enabled`, Istio intercepts pod creation requests and injects `istio-proxy` (Envoy) sidecar container into the PodSpec.

---

### Q113: What is mTLS (Mutual TLS) in Service Mesh?
**Answer:**
Ensures traffic between microservices is encrypted in transit AND both client and server cryptographically verify each other's identity via certificates.

---

### Q114: What is Circuit Breaking in Service Mesh?
**Answer:**
Prevents cascading failures by stopping new requests to an ailing microservice instance if failure rates cross a defined threshold.

---

### Q115: What is Canary Deployment with Service Mesh?
**Answer:**
Routes 95% of HTTP traffic to v1 and 5% to v2 using fine-grained Layer 7 Envoy rules without altering deployment replica counts.

---

### Q116: What is Kube-Prometheus-Stack?
**Answer:**
A complete monitoring suite combining Prometheus, Grafana, Alertmanager, and Node Exporters packaged as a Helm chart using Prometheus Operator.

---

### Q117: What is `ServiceMonitor` CRD in Prometheus Operator?
**Answer:**
Declarative resource telling Prometheus which Kubernetes services and metrics path to scrape dynamically.

---

### Q118: What is Admission Controllers (Validating vs Mutating Webhooks)?
**Answer:**
Interceptors that inspect API requests AFTER authentication/authorization but BEFORE storing in `etcd`:
* **Mutating Webhook:** Can modify request payload (e.g. inject sidecars).
* **Validating Webhook:** Can accept or reject request based on security policies.

---

### Q119: What is Operator SDK / Kubebuilder?
**Answer:**
Developer frameworks used to build custom Kubernetes Operators in Go.

---

### Q120: What is Kubevirt?
**Answer:**
Extends Kubernetes using CRDs to run standard Virtual Machine workloads alongside containers within the same cluster.

---

## Section 9: Security Hardening & Network Policies (Q121 - Q135)

### Q121: What is a Kubernetes NetworkPolicy?
**Answer:**
Acts as an internal firewall controlling traffic flow between Pods at Layer 3 and Layer 4.
* *Note:* Requires a supporting CNI plugin (Calico, Cilium) to enforce rules!

---

### Q122: Write a NetworkPolicy blocking ALL incoming traffic to a namespace by default.
**Answer:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: production
spec:
  podSelector: {}
  policyTypes:
  - Ingress
```

---

### Q123: Write a NetworkPolicy allowing Frontend pods to talk to Backend pods on Port 5000 ONLY.
**Answer:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend-to-backend
  namespace: production
spec:
  podSelector:
    matchLabels:
      app: backend
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: frontend
    ports:
    - protocol: TCP
      port: 5000
```

---

### Q124: What is SecurityContext in Kubernetes?
**Answer:**
Defines privilege and access control settings for a Pod or Container.

```yaml
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 10001
    runAsGroup: 10001
    fsGroup: 10001
  containers:
  - name: app
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop:
        - ALL
```

---

### Q125: What is Pod Security Standards (PSS) & Pod Security Admission (PSA)?
**Answer:**
Replaces legacy PodSecurityPolicy (PSP) in modern K8s. Enforces 3 security levels on namespaces:
1. **Privileged:** Unrestricted.
2. **Baseline:** Prevents known privilege escalations.
3. **Restricted:** Enforces strict security best practices (non-root, read-only rootfs).

---

### Q126: How do you enable Restricted Pod Security Admission on a Namespace?
**Answer:**
Label the namespace:
```bash
kubectl label namespace production pod-security.kubernetes.io/enforce=restricted
```

---

### Q127: Top 5 Security Tools for Kubernetes Vulnerability & Compliance Scanning.
**Answer:**
1. **Trivy:** Image & manifest vulnerability scanner.
2. **Kube-bench:** Checks cluster against CIS Kubernetes Benchmark.
3. **Kube-hunter:** Penetration testing tool hunting for security weakness.
4. **Falco:** Real-time runtime threat detection engine.
5. **Kyverno / OPA Gatekeeper:** Policy engines for Kubernetes.

---

### Q128: What is Falco and how does it detect runtime attacks?
**Answer:**
Falco monitors Linux kernel system calls via eBPF to detect suspicious activity in real-time (e.g. shell spawned inside container, sensitive file read).

---

### Q129: What is Kyverno vs OPA Gatekeeper?
**Answer:**
* **Kyverno:** Kubernetes-native policy engine written in simple YAML.
* **OPA Gatekeeper:** Policy engine using Rego policy language.

---

### Q130: Why should you rotate Kubernetes API Server TLS Certificates?
**Answer:**
`kubeadm` generated certificates expire after 1 year. Certificates must be renewed (`kubeadm certs renew all`) to prevent control plane API shutdown.

---

### Q131: How do you encrypt Secrets at Rest inside `etcd`?
**Answer:**
Configure `EncryptionConfiguration` provider in `kube-apiserver` pointing to an encryption key or KMS plugin.

---

### Q132: What is `readOnlyRootFilesystem: true`?
**Answer:**
Prevents attackers from writing malicious binaries or scripts to container disk.

---

### Q133: What is `allowPrivilegeEscalation: false`?
**Answer:**
Prevents container processes from gaining more privileges than their parent process (disables SUID execution).

---

### Q134: How do you audit commands executed inside cluster?
**Answer:**
Enable **Kubernetes Audit Logging** on `kube-apiserver`.

---

### Q135: What is eBPF and why is it transforming Kubernetes networking & security (Cilium)?
**Answer:**
eBPF allows executing sandbox programs directly inside the Linux kernel at high speed, bypassing `iptables` for lightning-fast networking, observability, and security monitoring.

---

## Section 10: Production Outage Scenarios & Troubleshooting (Q136 - Q150+)

### Q136: Production Scenario 1: Pod status is `CrashLoopBackOff`. How to debug?
**Answer:**
* **Meaning:** Container starts, crashes, and K8s restarts it repeatedly in backoff loop.
1. Run `kubectl logs <pod_name> --previous` to see crash logs.
2. Cause 1: Application unhandled exception or missing env var.
3. Cause 2: Failed DB connection or missing config file.
4. Cause 3: Liveness probe failing. Run `kubectl describe pod <pod_name>`.

---

### Q137: Production Scenario 2: Pod status is `ImagePullBackOff` / `ErrImagePull`.
**Answer:**
* **Causes:**
  1. Image tag/name typo.
  2. Private container registry authentication missing (`imagePullSecrets`).
  3. Registry rate limit hit.
* **Fix:** Check `kubectl describe pod <pod_name>` Events section.

---

### Q138: Production Scenario 3: Pod status is `OOMKilled` (Exit Code 137).
**Answer:**
* **Cause:** Pod exceeded memory limit (`resources.limits.memory`).
* **Fix:** Increase memory limit in manifest or fix memory leak in application.

---

### Q139: Production Scenario 4: Pod remains in `Pending` state indefinitely.
**Answer:**
* **Causes:**
  1. No worker node has enough free CPU/RAM to satisfy `requests`.
  2. Taints on nodes without matching pod Tolerations.
  3. `nodeSelector` / Node Affinity matching zero nodes.
  4. Unbound PVC waiting for storage provisioner.
* **Fix:** Inspect `kubectl describe pod <pod_name>` Events.

---

### Q140: Production Scenario 5: Pod is `Running` but Service returns 503 / Times Out.
**Answer:**
* **Causes:**
  1. Pod selector label mismatch between Service and Pod.
  2. Container port mismatch in Service `targetPort`.
  3. Pod failing **Readiness Probe** (Check `kubectl get endpoints <service_name>`).

---

### Q141: Production Scenario 6: Node status is `NotReady`. How to fix?
**Answer:**
1. Check node resource exhaustion (DiskPressure, MemoryPressure).
2. Check `kubelet` service status on node: `systemctl status kubelet`.
3. Check `kubelet` logs: `journalctl -u kubelet -f`.
4. Check CNI plugin network status.

---

### Q142: Production Scenario 7: Deployment update hung indefinitely.
**Answer:**
* **Cause:** New pods failing readiness probes or hitting `ImagePullBackOff`.
* **Fix:** Run `kubectl rollout status deployment/<name>` and `kubectl rollout undo deployment/<name>`.

---

### Q143: Production Scenario 8: PVC stuck in `Pending` state.
**Answer:**
* **Cause:** `StorageClass` missing or invalid cloud CSI driver permissions.

---

### Q144: Production Scenario 9: High CPU load on CoreDNS causing internal cluster DNS failures.
**Answer:**
* **Fix:** Enable `autopath` in CoreDNS, install `NodeLocal DNSCache`, or scale CoreDNS replicas.

---

### Q145: Production Scenario 10: `kubectl` commands fail with `Unauthorized` / `Forbidden`.
**Answer:**
* **Cause:** Expired client certificate, missing RBAC permissions, or invalid `~/.kube/config`.

---

### Q146: Top 15 Master Commands Cheatsheet for Kubernetes.
**Answer:**

```bash
# 1. Get All Resources in Namespace
kubectl get all -n production

# 2. Describe Resource Events
kubectl describe pod <pod_name>

# 3. Stream Live Logs
kubectl logs -f <pod_name> -c <container_name>

# 4. Exec Shell into Pod
kubectl exec -it <pod_name> -- /bin/sh

# 5. Check Resource Usage (CPU/RAM)
kubectl top nodes
kubectl top pods -A

# 6. Check Service Endpoints
kubectl get endpoints <service_name>

# 7. Rollout Status and Undo
kubectl rollout status deployment/web
kubectl rollout undo deployment/web

# 8. Port Forward Pod to Local Machine
kubectl port-forward pod/<pod_name> 8080:80

# 9. Test RBAC Permissions
kubectl auth can-i create pods --as=system:serviceaccount:dev:my-sa

# 10. Drain Node for Maintenance
kubectl drain node-1 --ignore-daemonsets --delete-emptydir-data

# 11. Un-cordon Node
kubectl uncordon node-1

# 12. Apply Manifest Directory
kubectl apply -f ./manifests/

# 13. Delete Resource Forcefully
kubectl delete pod <pod_name> --grace-period=0 --force

# 14. Get Cluster Info
kubectl cluster-info

# 15. Decode Secret Base64
kubectl get secret my-secret -o jsonpath="{.data.password}" | base64 --decode
```
