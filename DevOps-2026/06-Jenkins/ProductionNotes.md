# 🏭 Production Operations & Best Practices: Jenkins

This document details how companies manage Jenkins fleets in production, optimize JVM memory limits, configure dynamic agent scaling, and avoid common CI/CD administration mistakes.

---

## 1. Production Example: Dynamic Scaling using Kubernetes Agents

In high-concurrency software factories, static agents are inefficient. We configure Jenkins to spin up **ephemeral Kubernetes agents** dynamically for each build:

```text
 [Jenkins Controller] ──> [Instructs Kubernetes API] ──> [Launches Agent Pod] ──> [Executes Build Steps] ──> [Terminates Pod]
```

* **Configuration**: We install the **Kubernetes Plugin** on Jenkins.
* **Execution**: When a job triggers, the controller commands the Kubernetes API to launch a pod (configured with JNLP and compile engines).
* **Isolation**: The build executes inside the pod's container workspace. Once the build concludes, the pod is terminated, freeing up Kubernetes cluster compute resources.

---

## 2. Real DevOps Scenario: Recovering from Plugin Update Disasters

### Problem
A Jenkins administrator clicked "Update All" on the plugins dashboard to patch security vulnerabilities. After rebooting, the controller crashed during startup with dependency loop errors, taking down the entire CI/CD pipeline network.

### Root Cause
Updating core plugins (like the `SSH Credentials` or `Git` plugins) without upgrading the Jenkins core version can cause dependency incompatibilities.

### Resolution
We recovered the server using filesystem rollback steps:
1. SSH'd into the controller server.
2. Navigated to the plugins directory:
   ```bash
   cd /var/lib/jenkins/plugins/
   ```
3. Located the backup folder containing previous plugin states (`/var/lib/jenkins/plugins/BACKUP/` or specific `.bak` files).
4. Restored the previous `.hpi` files:
   ```bash
   cp *.bak /var/lib/jenkins/plugins/
   ```
5. Restarted the Jenkins daemon service:
   ```bash
   sudo systemctl restart jenkins
   ```
6. **Preventative Action**: Configured a weekly automated backup cron job of `/var/lib/jenkins/plugins/` using S3 storage, and set a policy to test plugin updates in a staging environment before patching production.

---

## 3. Security Best Practices

1. **Disable Anonymous Read Access**: Ensure the security realm is configured to enforce logins for all access actions.
2. **Never Run Builds on the Controller**: Set `Number of executors` on the controller node (master) to **0**. This forces all builds to execute on dedicated agent nodes, preventing malicous scripts from accessing controller credentials or files.
3. **Use SSH Key authentication for Agents**: Avoid raw credentials; connect controllers to agents using dedicated SSH keys with passphrase protections.

---

## 4. Performance Optimization

1. **Optimize Garbage Collection**: Configure JVM flags to use G1GC garbage collection, which handles memory cleanup more efficiently under load:
   ```bash
   JAVA_ARGS="-XX:+UseG1GC -XX:+ExplicitGCInvokesConcurrent"
   ```
2. **Enforce Build History Rotation**: Set global log rotation configurations to retain only the last 30 builds or 14 days of logs, keeping the `/var/lib/jenkins/jobs` directory compact.
3. **Use SSD Storage**: Jenkins performs thousands of tiny disk writes per second logging console outputs. Run `/var/lib/jenkins` on SSD/EBS IOPS-optimized volumes to prevent bottlenecks.

---

## 5. Common Configuration Mistakes

* **Running Heavy Tasks on the Controller Node**: Allowing builds to run on the controller. If a build runs a memory-heavy process, the controller crashes, freezing all other pipeline triggers.
* **Forgetting configuration backups**: Storing build history without backups. If the controller volume crashes, years of pipeline history are lost.
* **Using legacy script pipelines**: Writing scripted pipelines (`node {}`) instead of declarative pipelines (`pipeline {}`), increasing bugs and security sandbox vulnerabilities.
* **Neglecting to update Plugins**: Leaving plugins unpatched for years, exposing the platform to remote code execution (RCE) exploits.
