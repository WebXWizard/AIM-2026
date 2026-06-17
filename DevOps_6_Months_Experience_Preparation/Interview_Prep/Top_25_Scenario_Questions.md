# 🚨 Top 25 Scenario-Based Troubleshooting Questions

This guide provides structured troubleshooting playbooks and answers for 25 common real-world DevOps scenarios.

---

## 🐧 Linux Scenarios

### 1. Server CPU suddenly reached 100%. How will you troubleshoot?
* **Resolution Workflow:**
  1. **Identify the Process:** SSH into the server and run `top` or `htop`. Press `P` to sort processes by CPU utilization. Identify the PID of the process causing the spike.
  2. **Analyze File Handles:** Run `lsof -p <PID>` to see what files or directories the process is actively interacting with.
  3. **Trace System Calls:** Run `strace -p <PID>` to see if it is stuck in a system call loop.
  4. **Examine Application Logs:** Check the application logs associated with that process (e.g. `/var/log/nginx/error.log` or custom service logs) to search for recursive errors, infinite loops, or database timeouts.
  5. **Remediation:** Restart the service: `systemctl restart <service_name>`. If unresponsive, force terminate it: `kill -9 <PID>`.

### 2. Disk is full. What steps will you take?
* **Resolution Workflow:**
  1. **Identify Full Partition:** Run `df -h` to see which filesystem partition is at 100%.
  2. **Isolate Large Directories:** Run `du -sh /path/to/mount/* | sort -h` to find the largest directories (common targets: `/var/log`, `/tmp`, `/var/lib/docker`).
  3. **Check for Deleted Open Files:** Run `lsof +L1` to check for files that have been deleted via `rm` but are still held open by active processes, preventing the OS from freeing the storage.
  4. **Safely Clean Space:**
     * Truncate active logs: `> /var/log/nginx/access.log`.
     * Clean package cache: `apt-get clean` or `yum clean all`.
     * Clean Docker cache: `docker system prune -af`.

### 3. SSH not working. What will you check?
* **Resolution Workflow:**
  1. **Check Port Reachability:** From your local terminal, run `nc -zv <server-ip> 22` to check if port 22 is reachable.
  2. **Inbound Firewall Rules:** If it times out, check if AWS Security Groups or local firewall rules (`ufw status` / `iptables -L`) allow port 22 inbound from your public IP.
  3. **Validate SSH Service Status:** If connection is refused, SSH port is closed. Connect via out-of-band serial console if available (e.g. AWS EC2 Serial Console) and verify if the SSH daemon is running: `systemctl status sshd`.
  4. **Verify SSH Credentials:** Verify you are using the correct private key (`.pem`), it has permissions set to `chmod 400`, and you are logging in with the correct OS username (e.g. `ubuntu`, `ec2-user`).

---

## 🐳 Docker Scenarios

### 4. Container keeps restarting. How will you debug?
* **Resolution Workflow:**
  1. **Inspect Status:** Run `docker ps -a` to get the container ID and check the exit code.
  2. **Read Output Logs:** Run `docker logs <container-id>` to check stdout/stderr outputs for application crashes, missing environment variables, or config errors.
  3. **Inspect Configuration:** Run `docker inspect <container-id>` to check environment settings, mount directories, and port mappings.
  4. **Run Interactively:** Override the entrypoint to launch a shell for debugging:
     ```bash
     docker run -it --entrypoint sh <image-name>
     ```

### 5. Docker image size is too large. How will you optimize it?
* **Resolution Workflow:**
  1. **Lightweight Base Images:** Switch to minimal bases, such as `node:18-alpine` or `python:3.9-slim` instead of full OS images (Ubuntu/CentOS).
  2. **Multi-stage Builds:** Compile your application code (requiring SDKs, compilers) in an initial stage, then copy *only* the compiled binaries into a clean runtime stage.
  3. **Combine Directives:** Combine multiple `RUN` lines using `&&` and clear installation caches in the same layer:
     ```dockerfile
     RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
     ```
  4. **Ignore Files:** Add a `.dockerignore` file to block local files (such as `node_modules`, `.git`, or temporary files) from being copied into the build context.

### 6. Application running locally but not inside container.
* **Resolution Workflow:**
  1. **Interface Bind Check:** Ensure the application is configured to listen on interface `0.0.0.0` (all interfaces) inside the container, not `127.0.0.1` (which blocks external requests).
  2. **Verify Port Mapping:** Ensure you mapped ports correctly in your run command (`-p <host_port>:<container_port>`).
  3. **Check Container Logs:** Run `docker logs <container-id>` to verify that the app successfully booted and is listening on the expected port.
  4. **Verify Internal Port:** Run `docker exec -it <container> ss -tulpn` to check internal port listening status.

---

## 🛠️ Jenkins Scenarios

### 7. Build failed after code push. How will you troubleshoot?
* **Resolution Workflow:**
  1. **Check Console Output:** Open the Jenkins build and check the **Console Output** page.
  2. **Isolate Failure Stage:** Find the exact stage (Build, Test, Deploy) that failed.
  3. **Analyze Cause:**
     * **Code tests:** If tests failed, notify the developers.
     * **Tool missing:** If it displays command errors (e.g. `docker: not found`), verify the agent machine has the tools installed and configured in its system PATH.
     * **Credentials:** If authorization fails, verify the credential IDs in the Jenkinsfile match the credentials manager.

### 8. Jenkins server down. What steps will you take?
* **Resolution Workflow:**
  1. **Verify Host VM:** Check if the host VM hosting Jenkins is active in your cloud console.
  2. **Check Port Connectivity:** Use `curl -I http://<jenkins_ip>:8080` to check for response status.
  3. **Inspect Daemon Service:** SSH into the host and run `sudo systemctl status jenkins`.
  4. **Check Logs:** Inspect the Jenkins main server log file for errors or out-of-memory crashes:
     ```bash
     tail -n 100 /var/log/jenkins/jenkins.log
     ```
  5. **Remediation:** If stopped, run `sudo systemctl start jenkins`. If resources are exhausted, restart the JVM or scale up VM RAM.

### 9. Pipeline stuck in queue. What will you check?
* **Resolution Workflow:**
  1. **Check Executor Status:** Look at the "Build Executor Status" panel on the Jenkins homepage. Check if all executors are busy.
  2. **Verify Agent Connection:** Ensure build nodes are online and connected. Go to **Manage Jenkins > Nodes** to check their status.
  3. **Audit Node Labels:** Review the pipeline's agent tag (e.g., `agent { label 'docker-runner' }`). Ensure an active agent matches that label.

---

## ☁️ AWS Scenarios

### 10. Website hosted on EC2 is inaccessible.
* **Resolution Workflow:**
  1. **Check EC2 Health:** Go to AWS Console. Verify the instance state is "Running" and has passed both Status Checks.
  2. **Check Security Group:** Verify the instance has an inbound rule permitting port 80/443 traffic from `0.0.0.0/0`.
  3. **Check Network Routing:** Check the subnet route table to ensure there is a path to the Internet Gateway (`0.0.0.0/0` -> `igw-xxxx`).
  4. **Check Web Server Status:** SSH into the EC2 instance and run `sudo systemctl status nginx` or `sudo ss -tulpn` to ensure the web server is running and listening on port 80/443.

### 11. Application cannot connect to RDS.
* **Resolution Workflow:**
  1. **Audit RDS Inbound Security Rules:** Ensure the RDS security group allows inbound traffic on the database port (e.g., 5432 for Postgres) from the EC2 instance's private IP or Security Group ID.
  2. **Check Network Path:** Ensure both resources are inside the same VPC, or are connected via VPC Peering / Transit Gateway.
  3. **Public/Private routing:** Ensure the app is not attempting to resolve a private RDS DNS name over the public internet, or verify that DNS resolution is enabled inside the VPC configuration.

### 12. S3 objects are not accessible.
* **Resolution Workflow:**
  1. **Check Public Access Block:** Go to the S3 bucket settings and check if "Block public access" is enabled.
  2. **Audit S3 Bucket Policy:** Review the bucket policy JSON. Ensure it allows `s3:GetObject` permissions for target users or roles.
  3. **Validate IAM Permissions:** If accessed via an application on EC2, ensure the EC2 instance has an **IAM Role** attached containing a policy that permits S3 read operations.

---

## ☸️ Kubernetes Scenarios

### 13. Pod in CrashLoopBackOff.
* **Resolution Workflow:**
  1. **Check Events:** Run `kubectl describe pod <pod_name>` and scroll to the bottom to check the events logs for startup errors, health check failures, or scheduling issues.
  2. **View Logs:** Run `kubectl logs <pod_name> --previous` to view output logs from the crashed container container.
  3. **Verify App Parameters:** Ensure environment variables, ConfigMaps, and Secrets referenced in the pod definition are available in the namespace.

### 14. Pod not receiving traffic.
* **Resolution Workflow:**
  1. **Verify Pod Status:** Run `kubectl get pods` to ensure target pods are in the `Running` state and have passed readiness probes.
  2. **Verify Service Selectors:** Run `kubectl describe service <service_name>` and check the `Selector` and `Endpoints` lists. If endpoints are blank, the service selector labels do not match the pod labels.
  3. **Verify Port Mapping:** Ensure the service `targetPort` matches the container's listening port.

### 15. Deployment failed after update.
* **Resolution Workflow:**
  1. **Check Rollout Status:** Run `kubectl rollout status deployment/<deployment-name>` to locate progress hangs.
  2. **View ReplicaSet details:** Run `kubectl describe rs` to see if new pods are failing to pull images or crash on startup.
  3. **Rollback:** Revert the update to a previous working version:
     ```bash
     kubectl rollout undo deployment/<deployment-name>
     ```

---

## 🌐 Networking Scenarios

### 16. Website opens slowly.
* **Resolution Workflow:**
  1. **Analyze Latency Source:** Open Chrome DevTools, click **Network** and inspect the TTFB (Time to First Byte).
  2. **Check CPU/RAM on Host:** SSH to host, run `htop`/`top` to check for resource exhaustion.
  3. **Analyze Disk I/O:** Run `iostat -xz 1 10` to check if slow database writes are backing up requests.
  4. **Inspect Proxy Logs:** Check Nginx logs (`/var/log/nginx/access.log`) to check response latency metrics.

### 17. DNS resolution not working.
* **Resolution Workflow:**
  1. **Test basic DNS resolution:** Run `nslookup google.com` or `dig google.com` from the target machine.
  2. **Check DNS Config:** Check `/etc/resolv.conf` to verify the configured nameservers are valid.
  3. **Check Port 53:** Probe DNS connectivity: `nc -zv 8.8.8.8 53`.
  4. **Restart Resolution Agent:** Run `sudo systemctl restart systemd-resolved`.

### 18. SSL certificate expired.
* **Resolution Workflow:**
  1. **Confirm Expiry:** Run `curl -Iv https://example.com` to check the certificate dates.
  2. **Locate Cert Files:** Find your SSL certificates on the reverse proxy server (usually `/etc/letsencrypt/` or `/etc/nginx/ssl/`).
  3. **Renew Certificate:** If using Let's Encrypt, run `sudo certbot renew`.
  4. **Reload Web Server:** Reload Nginx to load the renewed certificates:
     ```bash
     sudo systemctl reload nginx
     ```

---

## 🏗️ Terraform Scenarios

### 19. Terraform apply failed.
* **Resolution Workflow:**
  1. **Analyze API Errors:** Check the output logs for errors returned by the cloud provider APIs (e.g. invalid parameters or quota limits exceeded).
  2. **Refresh State:** Run `terraform refresh` or `terraform plan` to sync the state file with the current state of real-world resources.
  3. **Isolate target:** If needed, target a specific resource for deployment:
     ```bash
     terraform apply -target=aws_instance.web
     ```

### 20. State file corrupted.
* **Resolution Workflow:**
  1. **Restore State Backup:** If local, rename `terraform.tfstate.backup` to `terraform.tfstate`. If using S3 remote backend, restore a previous version from S3 Object Versioning.
  2. **Import Resources:** For resources that exist in the cloud but are missing from the state file, run `terraform import <resource_type>.<name> <id>` to re-import them.

---

## 📊 Monitoring Scenarios

### 21. High memory usage alert.
* **Resolution Workflow:**
  1. **Verify Usage:** Run `free -m` or `top` to verify free memory.
  2. **Sort by RAM:** Run `top`, press `M` to sort running processes by memory usage. Note the PID of the offending process.
  3. **Inspect Logs:** Run `lsof -p <PID>` or check system logs `/var/log/syslog` for OOM-kill events.
  4. **Remediation:** Gracefully restart the service: `systemctl restart <service_name>`.

### 22. Service health check failing.
* **Resolution Workflow:**
  1. **Verify Endpoint Response:** Run `curl -Iv http://localhost:<port>/health` from the host machine.
  2. **Check Process Status:** Run `systemctl status <service_name>` to verify if the process is running.
  3. **Check Logs:** Check the application logs for startup crashes or database connection errors.

---

## 🚀 Production Scenarios

### 23. Application suddenly down.
* **Resolution Workflow:**
  1. **Locate Error Source:** Run `curl -Iv https://example.com` to check the HTTP status code (e.g. 500, 502, 503).
  2. **Verify Host State:** Check the host VM status in your cloud console. Ensure it is online and responsive.
  3. **Inspect Services:** SSH into the host. Run `systemctl status nginx` and check the backend application process.
  4. **Examine Logs:** Check application error logs and system event logs: `journalctl -xe`.
  5. **Verify Database Status:** Ensure the database is running and accepting connections.

### 24. Deployment rollback process.
* **Resolution Workflow:**
  1. **Roll back Kubernetes Deployment:** Revert to the last working revision:
     ```bash
     kubectl rollout undo deployment/<deployment-name>
     ```
  2. **Roll back via CI/CD:** Re-run the previous successful CI/CD pipeline job using the previous Git commit hash or Docker image tag version.
  3. **Revert Git Commits:** Safe revert in Git:
     ```bash
     git revert <bad-commit-id> && git push origin main
     ```

### 25. High latency after release.
* **Resolution Workflow:**
  1. **Identify Latency Source:** Use browser DevTools Network tab or application APM tools to check if latency is caused by database queries, internal service calls, or static asset downloads.
  2. **Check System Resource Usage:** SSH into the host. Run `top`/`htop` to check for resource bottlenecks.
  3. **Analyze Database Queries:** Check database logs for slow query warnings.
  4. **Rollback if needed:** If the latency cannot be resolved immediately, roll back the deployment to the previous stable release.
