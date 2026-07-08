# 🐞 Jenkins Troubleshooting Runbook

This document describes common Jenkins errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Build Stuck in "Pending - Waiting for next available executor"

### Why the error occurs
The job specifies an agent label that does not exist or is offline, or all execution slots (executors) on the matching agents are busy running other tasks.

### How to identify it
Open the job page. The build queue shows:
```text
Pending—Waiting for next available executor on node-name
```
Navigate to **Manage Jenkins** -> **Nodes** to check agent statuses.

### How to resolve it
1. Verify the `agent` label spelling in the `Jenkinsfile` matches the label configured on the target node.
2. If agents are offline (due to SSH connection failures), click the node -> **Log** to audit connection handshakes.
3. Increase the count of executors on the active agent (go to node configurations and raise `Number of executors` from 1 to 2 or higher).

---

## 2. "Scripts not permitted to use method..." (Sandbox Block)

### Why the error occurs
Jenkins executes Groovy scripts inside a secure Groovy Sandbox. If a pipeline script uses unapproved system calls (like raw file writes or environment changes), the sandbox blocks it for security.

### How to identify it
The build fails with a script security exception:
```text
org.jenkinsci.plugins.scriptsecurity.sandbox.RejectedAccessException: Scripts not permitted to use method java.lang.System getenv
```

### How to resolve it
1. Navigate to **Manage Jenkins** -> **In-process Script Approval**.
2. Locate the blocked method signature.
3. Click **Approve** to whitelist the specific system call.
4. **Warning**: Only approve signatures you trust to prevent remote execution exploits.

---

## 3. JVM heap Out of Memory (OOM Crashes)

### Why the error occurs
The Jenkins JVM heap runs out of memory due to scaling many concurrent builds, parsing huge logs, or storing excessive historical build files.

### How to identify it
The Jenkins GUI stops responding. Inspect logs under `/var/log/jenkins/jenkins.log`:
```text
java.lang.OutOfMemoryError: Java heap space
```

### How to resolve it
1. Increase the maximum JVM heap memory parameters.
   Edit `/etc/default/jenkins` or `/lib/systemd/system/jenkins.service`:
   ```bash
   JAVA_ARGS="-Xms2g -Xmx4g"
   # Configures initial heap to 2GB and max heap limit to 4GB
   ```
2. Reload systemd configurations and restart:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart jenkins
   ```
3. Set up build log retention rules on all jobs to automatically prune old logs.
