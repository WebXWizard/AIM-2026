# 🚨 Top 5 Production Scenario Outage Playbooks

This guide provides detailed, step-by-step resolution workflows for 5 common production outages.

---

### Scenario 1: Blue-Green Switch Failure
* **Symptom:** During a green release, traffic redirecting to the new environment triggers HTTP 500 errors and high latencies on product checkout queries.
* **Resolution Workflow:**
  1. **Triage:** Shift load-balancer routing back to the stable **Blue** environment immediately to restore service availability.
  2. **Isolate logs:** Search logs in CloudWatch/ELK for the **Green** environment targets. Check for database connection timeout errors or thread pool exhaustions.
  3. **Inspect DB Locks:** Run `SELECT * FROM pg_stat_activity` (for PostgreSQL) to check if the new Green code initiated a query locking database tables.
  4. **Code Fix:** Coordinate with developers to fix the connection leak or slow database query.
  5. **Rollout:** Redeploy to Green, verify in staging, and reschedule the traffic switch.

---

### Scenario 2: EC2 Instance CPU reaches 100%
* **Symptom:** Alerts trigger indicating the main application node's CPU usage is at 100%. Users experience slow response times.
* **Resolution Workflow:**
  1. **Identify resource hog:** SSH to the instance and run `top` or `htop`. Press `P` to sort by CPU utilization. Identify the PID of the process causing the spike.
  2. **Audit process activity:** Run `lsof -p <PID>` to see what files the process is actively writing or reading.
  3. **Analyze syslog logs:** Run `journalctl -u <service-name> -f` to look for database connection timeout loops, recursive code execution logs, or heavy cron job runs.
  4. **Mitigation:**
     * Restart the service: `sudo systemctl restart <service_name>`.
     * If frozen, terminate it: `sudo kill -9 <PID>`.
     * Scale up compute resources or add nodes to the load balancer if the spike is due to a sudden increase in traffic.

---

### Scenario 3: Corrupted Terraform State File
* **Symptom:** A developer's local run was interrupted, leaving the remote S3 state file out of sync or throwing state lock errors on subsequent deployments.
* **Resolution Workflow:**
  1. **Identify locks:** If the lock is held, run `terraform force-unlock <lock-id>` using the Lock ID displayed in the error message.
  2. **Sync state:** Run `terraform refresh` to reconcile the state file with the current real-world configurations.
  3. **Re-import resources:** If resources exist but are missing from state, import them:
     ```bash
     terraform import <resource_type>.<name> <real_id>
     ```
  4. **Restore backup:** If the state file is corrupted, restore a previous version from S3 Object Versioning backups.

---

### Scenario 4: Kubernetes Pod in CrashLoopBackOff
* **Symptom:** A newly deployed microservice shows a status of `CrashLoopBackOff` in your Kubernetes namespace.
* **Resolution Workflow:**
  1. **Check event logs:** Run `kubectl describe pod <pod-name>`. Scroll to the bottom to look for scheduling errors, exit codes, or failed health check probes.
  2. **Read previous logs:** Run `kubectl logs <pod-name> --previous` to view the output logs from the crashed container instance. Check for startup error stack traces (e.g. database connection failures, missing config files).
  3. **Validate Configs:** Verify that environment variables, ConfigMaps, and Secrets referenced in the pod definition are available in the namespace.
  4. **Remediation:** Fix configuration keys and re-apply deployment manifest.

---

### Scenario 5: RDS Database Lockup / Connection Exhaustion
* **Symptom:** Application logs display database connection error alerts (`Too many connections` or `Connection timeout`). The website is down.
* **Resolution Workflow:**
  1. **Inspect Connections count:** Check AWS CloudWatch RDS Database Connections metrics.
  2. **Identify active queries:** Log in to the database engine and list active client sessions:
     ```sql
     -- PostgreSQL
     SELECT pid, age(query_start, clock_timestamp()), usename, query, state 
     FROM pg_stat_activity 
     WHERE state != 'idle' 
     ORDER BY 2 DESC;
     ```
  3. **Terminate slow locks:** Terminate long-running queries locking DB tables:
     ```sql
     SELECT pg_terminate_backend(<pid>);
     ```
  4. **Code remediation:** Coordinate with developers to close connection leaks, implement query timeouts, or scale up database instance sizing.
