# 📘 DevOps Interview Bible - Volume 12: Production Scenarios (Part 2: Q51 to Q100)

> **Domain:** Kubernetes Outages, CI/CD Failures, Microservices, Security Incidents & Post-Mortem RCA Templates  
> **Target Audience:** Mid to Principal DevOps Engineers / SREs / Infrastructure Leads  
> **Contents:** Production Incident Scenarios 51 - 100

---

## 📑 Table of Contents (Part 2)
- [Category E: Kubernetes Cluster & Pod Outages (Scenarios 51 - 68)](#category-e-kubernetes-cluster--pod-outages-scenarios-51---68)
- [Category F: CI/CD Pipeline & GitHub Actions Outages (Scenarios 69 - 80)](#category-f-cicd-pipeline--github-actions-outages-scenarios-69---80)
- [Category G: Microservices, Security & Database Outages (Scenarios 81 - 92)](#category-g-microservices-security--database-outages-scenarios-81---92)
- [Category H: Production RCA & Incident Management Templates (Scenarios 93 - 100)](#category-h-production-rca--incident-management-templates-scenarios-93---100)

---

## Category E: Kubernetes Cluster & Pod Outages (Scenarios 51 - 68)

### Scenario 51: Production Pod in `CrashLoopBackOff` state. Complete diagnostic workflow.
* **Symptom:** PagerDuty fires alert: `Deployment web-app replica count degraded`. `kubectl get pods` shows `CrashLoopBackOff`.
* **Diagnostic Execution:**
  ```bash
  # Step 1: Check Pod status & events
  kubectl describe pod <pod_name> -n production

  # Step 2: Check current logs
  kubectl logs <pod_name> -n production

  # Step 3: Check PREVIOUS crashed container instance logs
  kubectl logs <pod_name> --previous -n production
  ```
* **Common Root Causes & Fixes:**
  1. **Missing ConfigMap/Secret:** `kubectl describe` shows `Secret "db-secret" not found`. -> Create missing secret.
  2. **Failed DB Connection:** Logs show `Connection refused at db:5432`. -> Fix DB service DNS or network policy.
  3. **Liveness Probe Failing:** Logs show app starts, but `Liveness probe failed HTTP 500`. -> Adjust probe path/initialDelay.

---

### Scenario 52: Pod in `ImagePullBackOff` state.
* **Symptom:** Pod fails to launch; status shows `ImagePullBackOff`.
* **Diagnostic Command:** `kubectl describe pod <pod_name>`
* **Root Causes:**
  1. Image tag typo (`v1.0.0-typo`).
  2. Missing ECR / Private Registry `imagePullSecrets`.
  3. Registry network timeout.
* **Fix:** Add `imagePullSecrets` or fix image tag name in deployment manifest.

---

### Scenario 53: Pod in `OOMKilled` state (Exit Code 137).
* **Symptom:** Pod container restarts abruptly; status `OOMKilled`.
* **Root Cause:** Container memory usage exceeded `resources.limits.memory`.
* **Diagnostic Command:** `kubectl describe pod <pod_name> | grep -i oom`
* **Fix:** Increase memory limit in Deployment manifest or fix memory leak in app.

---

### Scenario 54: Pod stuck in `Pending` state indefinitely.
* **Symptom:** Pod created 20 minutes ago remains `Pending`.
* **Diagnostic Command:** `kubectl describe pod <pod_name>` (Look at **Events** section).
* **Root Causes & Solutions:**
  1. `0/5 nodes are available: 5 Insufficient cpu` $\rightarrow$ No worker node has enough free CPU requests. Enable Cluster Autoscaler or scale node pool.
  2. `0/5 nodes match node selector` $\rightarrow$ Fix `nodeSelector` / Affinity label mismatch.
  3. `VolumeBindingWaiting` $\rightarrow$ PVC waiting for storage provisioner.

---

### Scenario 55: All Pods on a Worker Node suddenly enter `Terminating` / `Unknown` status.
* **Symptom:** 10 pods concurrently transition to `Unknown` state.
* **Root Cause:** **Node Failure.** Worker node hardware crashed or lost network connectivity to Control Plane. Kube-controller-manager marked node `NotReady` after 40s.
* **Triage & Recovery:**
  1. Verify node status: `kubectl get nodes`.
  2. If node hardware dead, force delete stuck pods to allow rescheduling on healthy nodes:
     ```bash
     kubectl delete pod <pod_name> --grace-period=0 --force
     ```

---

### Scenario 56: Kubernetes Ingress returning HTTP 503 Service Temporarily Unavailable.
* **Symptom:** Browsing domain returns Nginx Ingress 503 error.
* **Root Cause:** Ingress controller cannot find any healthy Pod Endpoints backing the Service.
* **Triage Commands:**
  ```bash
  # Check if Service has active Pod IPs:
  kubectl get endpoints <service_name>
  ```
  *If Endpoints is `<none>`, Service label selector does NOT match Pod labels, or all Pods failed Readiness Probes!*

---

### Scenario 57: CoreDNS Pods crashing causing cluster-wide DNS resolution failure.
* **Symptom:** All pods across all namespaces fail connecting to services (`Could not resolve host`).
* **Root Cause:** CoreDNS hit memory limit or loop detection triggered by `/etc/resolv.conf` circular reference on host node.
* **Resolution:**
  ```bash
  # Scale CoreDNS replicas:
  kubectl scale deployment coredns -n kube-system --replicas=3
  ```

---

### Scenario 58: Cascading failure caused by HPA scaling Pods from 5 to 100, crashing PostgreSQL Database!
* **Symptom:** High traffic spike caused HPA to scale web pods to 100, which opened 5,000 DB connections, killing PostgreSQL DB!
* **Root Cause:** Missing connection pooling and uncapped HPA `maxReplicas`.
* **Resolution:**
  1. Deploy **RDS Proxy** or **PgBouncer** to pool database connections.
  2. Set reasonable `maxReplicas` on HPA.

---

### Scenario 59: Pods cannot communicate across namespaces (Inter-Namespace Block).
* **Symptom:** App in `default` namespace cannot reach API in `backend` namespace.
* **Root Cause:** A restrictive **NetworkPolicy** is dropping ingress traffic.
* **Diagnostic Command:** `kubectl get netpol -A`
* **Resolution:** Update NetworkPolicy to allow ingress from `default` namespace label.

---

### Scenario 60: Kubernetes Cluster Upgrade (`kubeadm`) fails mid-way, leaving Control Plane API down!
* **Symptom:** `kubeadm upgrade apply` failed; `kubectl` commands fail with connection refused.
* **Root Cause:** `kube-apiserver` static pod manifest corrupted or API server certificate expired.
* **Recovery Steps:**
  1. SSH into Control Plane node.
  2. Inspect static pod manifest `/etc/kubernetes/manifests/kube-apiserver.yaml`.
  3. Inspect container logs directly via `crictl logs <container_id>`.

---

### Scenario 61: `etcd` disk space full (`mvcc: database space exceeded`).
* **Symptom:** Control Plane becomes read-only; cannot create or update any resources!
* **Root Cause:** `etcd` database history grew past default 2GB limit without compaction.
* **Recovery Commands:**
  ```bash
  # 1. Compact etcd revision history
  etcdctl compact <REVISION>
  # 2. Defragment etcd database
  etcdctl defrag
  # 3. Clear alarm
  etcdctl alarm disarm
  ```

---

### Scenario 62: `kubectl logs` fails with `Error from server: Get https://node1:10250/containerLogs/... connection refused`.
* **Symptom:** Cannot view pod logs.
* **Root Cause:** Control Plane API server cannot reach worker node on Port 10250 (Kubelet port) due to Security Group / Firewall blockage.
* **Resolution:** Open Port 10250 in Security Group between Control Plane and Worker Nodes.

---

### Scenario 63: Deployment Rollout stuck in `Progressing` state forever.
* **Symptom:** `kubectl rollout status deployment/web` hangs.
* **Root Cause:** New pods failing readiness probes or hitting `ImagePullBackOff`.
* **Resolution:** Roll back immediately:
  ```bash
  kubectl rollout undo deployment/web
  ```

---

### Scenario 64: StatefulSet Pod `db-0` stuck in `Terminating` state due to node failure.
* **Symptom:** Node crashed; StatefulSet `db-0` stuck `Terminating` and will not auto-reschedule.
* **Root Cause:** StatefulSets enforce strict single-node volume safety. K8s will NOT automatically recreate a StatefulSet pod on another node if the original node hasn't confirmed termination.
* **Resolution:** Confirm original node is powered off, then run:
  ```bash
  kubectl delete pod db-0 --force --grace-period=0
  ```

---

### Scenario 65: Worker Node Disk Pressure causing Pod Evictions (`NodeHasDiskPressure`).
* **Symptom:** Pods being evicted continuously from node.
* **Root Cause:** Worker node root disk exceeded 85% utilization (unused container images or Docker logs).
* **Resolution:** SSH into node and clean images: `crictl rmi --prune`.

---

### Scenario 66: Application performance degraded because Pods are scheduled on distant AZs.
* **Symptom:** Latency between web pod and cache pod is 15ms instead of 1ms.
* **Root Cause:** Web pod running in AZ `us-east-1a` while Cache pod running in AZ `us-east-1c`.
* **Resolution:** Apply **PodAntiAffinity** or **TopologySpreadConstraints** to co-locate latency-sensitive pods in same AZ.

---

### Scenario 67: Helm upgrade failed mid-way, leaving release in `pending-upgrade` state.
* **Symptom:** Running `helm upgrade` returns `Error: another operation is in progress`.
* **Resolution:**
  ```bash
  # Roll back to last working release
  helm rollback <release_name> <last_working_revision>
  ```

---

### Scenario 68: Secrets leaked in plaintext inside Git repository deployment files.
* **Symptom:** DB password committed inside `deployment.yaml` on GitHub.
* **Remediation:** Revoke password in DB, use **External Secrets Operator** with AWS Secrets Manager, and delete git commit using `bfg`.

---

## Category F: CI/CD Pipeline & GitHub Actions Outages (Scenarios 69 - 80)

### Scenario 69: GitHub Actions workflow fails with `Resource not accessible by integration`.
* **Symptom:** Workflow step trying to post PR comment fails with 403 Forbidden.
* **Root Cause:** `GITHUB_TOKEN` permissions default to read-only in repository settings.
* **Resolution:** Add explicit permissions block in workflow YAML:
  ```yaml
  permissions:
    pull-requests: write
    contents: read
  ```

---

### Scenario 70: Production Deployment triggered accidentally by a feature branch push!
* **Symptom:** Code pushed to `feature/test` auto-deployed to Production server!
* **Root Cause:** Missing branch filter check in workflow file (`on: push` without `branches: [main]`).
* **Resolution:** Add explicit branch trigger filter and configure GitHub Environment Protection Rules requiring human approval.

---

### Scenario 71: CI/CD build fails with `No space left on device` on GitHub-Hosted Runner.
* **Symptom:** Docker build step fails due to 100% runner disk usage.
* **Root Cause:** GitHub-hosted runners have ~14GB free disk space; heavy Android/K8s builds exhaust space.
* **Resolution:** Add a pre-build step to strip unused pre-installed toolchains (Android SDK, Haskell, .NET) from runner disk.

---

### Scenario 72: Jenkins Pipeline build hangs waiting for user input on non-interactive step.
* **Symptom:** Pipeline execution stuck for 6 hours on `sh 'apt-get install -y package'`.
* **Root Cause:** Package installer prompted interactive `[y/n]` prompt on `dpkg`.
* **Resolution:** Pass non-interactive environment flags: `sh 'DEBIAN_FRONTEND=noninteractive apt-get install -y package'`.

---

### Scenario 73: Concurrent pipeline runs overwrite each other's production deployments.
* **Symptom:** Two developers merged PRs simultaneously; Pipeline 1 overwrote Pipeline 2 deployment mid-way.
* **Resolution:** Add `concurrency` block in GitHub Actions or `disableConcurrentBuilds()` in Jenkins.

---

### Scenario 74: AWS Credentials leaked in GitHub Actions build logs.
* **Symptom:** Plaintext AWS secret printed in CI log console.
* **Root Cause:** Script echoed un-masked variable (`echo $AWS_SECRET_ACCESS_KEY`).
* **Resolution:** Revoke key immediately! Ensure variables are passed via `${{ secrets.NAME }}` or call `echo "::add-mask::$VAR"`.

---

### Scenario 75: Docker layer cache not working in GitHub Actions (Builds take 15 mins every run).
* **Root Cause:** Every GitHub Actions runner starts fresh with an empty local Docker daemon cache.
* **Resolution:** Enable BuildKit GitHub Actions cache (`cache-from: type=gha`, `cache-to: type=gha,mode=max`).

---

### Scenario 76: GitHub Actions workflow fails with `Error: Credentials expired` fetching AWS resources.
* **Root Cause:** Hardcoded static AWS access key expired or AWS STS session token timed out.
* **Resolution:** Migrate to **OIDC Authentication** (`aws-actions/configure-aws-credentials`) using short-lived IAM Role tokens.

---

### Scenario 77: Jenkins Controller crashes with `java.lang.OutOfMemoryError: Java heap space`.
* **Root Cause:** Hundreds of parallel build pipelines storing massive build logs in Controller RAM.
* **Resolution:** Increase JVM Heap size in `/etc/default/jenkins` (`-Xms4g -Xmx16g -XX:+UseG1GC`) and set `buildDiscarder` on all jobs.

---

### Scenario 78: Pull Request build fails because secrets are missing in Forked PR.
* **Symptom:** Open source PR from external fork fails pipeline because `${{ secrets.AWS_KEY }}` is blank.
* **Root Cause:** GitHub intentionally redacts repository secrets from workflows triggered by pull requests from **forks** for security.
* **Resolution:** Use `pull_request_target` event carefully or skip secret-dependent steps on fork PRs.

---

### Scenario 79: Self-Hosted GitHub Actions runner compromised by malicious PR.
* **Symptom:** Crypto miner process detected running on internal office build server.
* **Root Cause:** Self-hosted runner attached to a public repository ran malicious code submitted in an external PR.
* **Resolution:** Never use self-hosted runners on public repos; switch to ephemeral auto-scaling runners inside K8s (ARC).

---

### Scenario 80: Pipeline fails with `npm ERR! 404 Not Found` for private internal NPM package.
* **Root Cause:** Missing `.npmrc` authentication token for private package registry.
* **Resolution:** Add `actions/setup-node` step with `registry-url` and `NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}`.

---

## Category G: Microservices, Security & Database Outages (Scenarios 81 - 92)

### Scenario 81: Microservice A cannot reach Microservice B ("Connection Refused").
* **Symptom:** Service A logs `ECONNREFUSED 10.0.2.50:5000`.
* **Triage Checklist:**
  1. Is Service B running? (`systemctl status` or `kubectl get pods`).
  2. Is Service B listening on Port 5000? (`ss -tulpn | grep 5000`).
  3. Is Security Group / Firewall blocking Port 5000?

---

### Scenario 82: API Gateway returning 504 Gateway Timeout on 5% of traffic.
* **Symptom:** 95% of API calls take 50ms, but 5% take 30,000ms and fail.
* **Root Cause:** High-latency garbage collection (GC) pauses in backend Java app or un-indexed database queries under lock contention.
* **Resolution:** Analyze distributed tracing logs in **AWS X-Ray** or **Jaeger** to pinpoint the exact slow database query step.

---

### Scenario 83: Production Database Connection Pool Exhaustion (`Too many connections`).
* **Symptom:** All backend API pods fail with `FATAL: remaining connection slots are reserved for non-replication superuser connections`.
* **Root Cause:** 50 microservice containers scaled up, each opening 100 max DB connections ($50 \times 100 = 5,000$ connections).
* **Resolution:** Deploy **PgBouncer** / **RDS Proxy** to multiplex connections.

---

### Scenario 84: Database Deadlock causing transactions to fail.
* **Symptom:** App logs report `ERROR: deadlock detected; Process 1234 waits for ShareLock on transaction...`.
* **Root Cause:** Two concurrent database transactions updating the exact same table rows in reverse order.
* **Resolution:** Ensure application code acquires row locks in identical strict sequential order across all services.

---

### Scenario 85: Ransomware / Hacker deleted S3 Bucket containing production data!
* **Symptom:** S3 bucket objects missing.
* **Emergency Recovery:**
  1. Revoke compromised IAM credentials immediately!
  2. If **S3 Versioning** was enabled, remove Delete Markers to restore objects instantly.
  3. Enable **S3 Object Lock (WORM)** and **MFA Delete** for future protection.

---

### Scenario 86: SSL/TLS Certificate expired on production domain at midnight!
* **Symptom:** All end users get red browser warning `NET::ERR_CERT_DATE_INVALID`.
* **Emergency Fix:**
  ```bash
  sudo certbot renew --force-renewal
  sudo systemctl reload nginx
  ```
* **Permanent Remedy:** Migrate to **AWS Certificate Manager (ACM)** with automatic DNS validation renewal.

---

### Scenario 87: Redis Cache Cluster hit 100% Memory capacity, dropping new keys.
* **Symptom:** Redis returns `OOM command not allowed when used memory > 'maxmemory'`.
* **Root Cause:** Redis evicted no keys because `maxmemory-policy` was set to `noeviction`.
* **Resolution:** Change `maxmemory-policy` to `allkeys-lru` (Least Recently Used) to automatically drop old cache keys when full.

---

### Scenario 88: DDoS Attack (HTTP SYN Flood) bringing down web application.
* **Symptom:** Web traffic spikes by 1,000x from thousands of random IPs; server CPU at 100%.
* **Emergency Mitigation:**
  1. Enable **AWS Shield Advanced** / CloudFront CDN caching.
  2. Attach **AWS WAF** with rate-limiting rules (Block IPs making $>2,000$ requests per 5 mins).
  3. Enable `sysctl` SYN cookies on Linux hosts.

---

### Scenario 89: ElasticSearch / OpenSearch cluster in `RED` status.
* **Symptom:** OpenSearch cluster status is RED; search queries failing.
* **Root Cause:** One or more **Primary Shards** are unassigned due to disk space exhaustion on a data node.
* **Resolution:** Add extra data nodes or delete old indices (`curl -XDELETE localhost:9200/old-index-2022`).

---

### Scenario 90: Kafka Consumer Group lag increasing infinitely.
* **Symptom:** Messages backing up in Kafka topic; real-time dashboard data delayed by hours.
* **Root Cause:** Processing time per message in consumer service is too slow, or consumer pods crashed.
* **Resolution:** Increase partition count on Kafka topic and scale out Consumer Pod replicas to match partition count.

---

### Scenario 91: Cross-Site Scripting (XSS) / SQL Injection vulnerability detected in production API.
* **Emergency Action:**
  1. Deploy immediate **AWS WAF** rule blocking requests containing SQL injection patterns (`UNION SELECT`, `<script>`).
  2. Patch backend code to use parameterized SQL queries (`SELECT * FROM users WHERE id = $1`).

---

### Scenario 92: Log4j / Critical Zero-Day CVE discovered in production containers.
* **Action:**
  1. Scan all ECR container images using **Trivy** to find vulnerable library versions.
  2. Patch base images, recompile, and trigger automated CI/CD pipeline deployment across all environments.

---

## Category H: Production RCA & Incident Management Templates (Scenarios 93 - 100)

### Scenario 93: How to lead a Production Incident War Room (Incident Commander Role).
**Answer:**
1. **Establish Roles:**
   * **Incident Commander (IC):** Drives the incident, makes decisions, keeps focus.
   * **SRE / Tech Lead:** Executes diagnostic commands and applies fixes.
   * **Communications Lead:** Updates status page (`status.company.com`) and stakeholders every 15 mins.
2. **First Rule:** Focus 100% on **Restoring Service First** (Failover / Rollback), NOT finding the perfect root cause during active outage!
3. **Mute Noise:** Keep war room communication clear and concise.

---

### Scenario 94: Standard Blameless Post-Mortem / RCA Template.
**Answer:**

```markdown
# 📄 Root Cause Analysis (RCA) - Production Outage

**Incident Title:** Production API 502 Bad Gateway Outage  
**Date & Time:** 2026-07-24 14:00 - 14:35 UTC (Duration: 35 minutes)  
**Severity:** SEV-1 (Critical)  
**Incident Commander:** Shahe Alam (DevOps Lead)  

---

## 1. Executive Summary
On 2026-07-24 at 14:00 UTC, the primary production REST API experienced a total outage returning 502 Bad Gateway errors to 100% of end users. Service was restored at 14:35 UTC by rolling back Deployment `v2.4.1` to `v2.4.0`.

---

## 2. Customer Impact
* **Total Affected Users:** ~45,000 active users.
* **Failed Requests:** 1.2 Million HTTP requests returned 502 errors.
* **SLA Impact:** Monthly uptime dropped from 99.99% to 99.91%.

---

## 3. Timeline (UTC)
* **14:00** - Automated CI/CD pipeline deployed Release `v2.4.1` to Production.
* **14:02** - Datadog alarm fired for High 502 Error Rate (>50%).
* **14:05** - PagerDuty paged DevOps On-Call engineer. War room established.
* **14:12** - Identified backend pods failing readiness probes with `OOMKilled`.
* **14:20** - Root cause identified: `v2.4.1` contained a memory leak in database client initialization loop.
* **14:28** - Decision made to execute rollback to `v2.4.0`.
* **14:32** - Rollback completed; pods stabilized and passed health checks.
* **14:35** - 502 Error rate dropped to 0%. Incident resolved.

---

## 4. Root Cause Analysis (5 Whys)
1. **Why was the API down?** $\rightarrow$ Pods were in a continuous `OOMKilled` restart loop.
2. **Why were pods OOMKilled?** $\rightarrow$ RAM usage spiked past the 512MB limit in 10 seconds.
3. **Why did RAM spike?** $\rightarrow$ A new database connection pool loop created un-closed connection objects without freeing memory.
4. **Why was this not caught in Staging?** $\rightarrow$ Staging environment lacked load testing simulation scripts.
5. **Why was deployment pushed to Prod?** $\rightarrow$ Automated integration test suite did not test memory growth limits.

---

## 5. Corrective Action Items (Preventative Remediation)

| Action Item | Type | Owner | Deadline |
| :--- | :---: | :---: | :---: |
| Fix memory leak in DB client loop | Preventative | Backend Team | 2026-07-25 |
| Add automated load testing step in CI/CD pipeline | Process | DevOps Team | 2026-07-30 |
| Add CloudWatch alert for Pod Memory Growth (>80%) | Monitoring | SRE Team | 2026-07-26 |
```

---

### Scenario 95: How do you handle Mean Time to Detect (MTTD) and Mean Time to Resolve (MTTR)?
**Answer:**
* **MTTD (Mean Time to Detect):** Reduced by configuring real-time synthetic monitors, CloudWatch/Datadog metric alarms, and PagerDuty escalations.
* **MTTR (Mean Time to Resolve):** Reduced by implementing automated 1-click rollbacks, blue/green deployments, and clear runbooks for on-call engineers.

---

### Scenario 96: What is a Canary Deployment vs Blue/Green Deployment?
**Answer:**
* **Blue/Green:** Two identical environments (Blue=Live, Green=New). Switch 100% router traffic instantly from Blue to Green. Zero downtime; instant rollback.
* **Canary:** Route 2% of live traffic to New version, monitor error rates for 30 mins, then gradually shift remaining 98% traffic.

---

### Scenario 97: How do you handle On-Call Rotations and Alert Fatigue?
**Answer:**
* **Alert Fatigue:** Engineers receiving hundreds of non-actionable alarms stop paying attention to critical outages.
* **Remediation:**
  1. Every alert MUST be **actionable** (If no human action is required, change alert to a dashboard metric!).
  2. Route high-priority outages (SEV-1/SEV-2) to PagerDuty phone calls; route low-priority warnings to Slack channels.
  3. Enforce 12-hour / 24-hour shift handoffs with clear runbooks.

---

### Scenario 98: What is Chaos Engineering (Chaos Mesh / Gremlin)?
**Answer:**
Intentionally introducing failures (killing random pods, adding 500ms network latency, dropping packets) into staging/production environments to test system resilience and self-healing.

---

### Scenario 99: What is SLI, SLO, and SLA in Site Reliability Engineering (SRE)?
**Answer:**
* **SLI (Service Level Indicator):** Real-time quantitative metric of service performance (e.g., *"Current HTTP 200 Success Rate is 99.95%"*).
* **SLO (Service Level Objective):** Internal target goal set by team (e.g., *"Our HTTP Success Rate should be $\ge 99.9\%$ over 30 days"*).
* **SLA (Service Level Agreement):** External business contract with customers promising uptime (e.g., *"If monthly uptime drops below 99.5%, we refund 20% of bill"*).

---

### Scenario 100: What is Error Budget in SRE?
**Answer:**
$$\text{Error Budget} = 100\% - \text{SLO}$$

*Example:* If your SLO is **99.9% uptime per month**, your Error Budget is **0.1% downtime** (~43 minutes of allowed downtime per month).
* **Engineering Rule:** If Error Budget is intact, developers can ship new features fast. If Error Budget is **exhausted (0%)**, ALL feature deployments freeze, and 100% engineering focus shifts to fixing stability and technical debt!
