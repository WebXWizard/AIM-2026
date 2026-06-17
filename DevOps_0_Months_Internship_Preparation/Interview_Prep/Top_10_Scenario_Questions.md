# 🚨 Top 10 Scenario-Based Troubleshooting Questions

This guide provides step-by-step resolution workflows for the most common scenario-based questions asked during DevOps interviews.

---

### Scenario 1: Website is down. What will you check first?
* **Interview Question:** "A user reports our website is down. What is your step-by-step troubleshooting process?"
* **Resolution Workflow:**
  1. **Locate the Outage:** Open your terminal and run `curl -Iv https://example.com` or inspect the HTTP response code (e.g. `500 Internal Server Error`, `502 Bad Gateway`, `504 Gateway Timeout`, or `404 Not Found`).
  2. **Verify DNS:** Run `nslookup example.com` to check if the domain resolves to the correct IP.
  3. **Check Network Connectivity:** Probe the web ports using netcat: `nc -zv example.com 443`.
  4. **Server Investigation:** If the port is open but returns a error:
     * SSH into the hosting server.
     * Check if the reverse proxy/web server (Nginx/Apache) is running: `systemctl status nginx`.
     * Check application process logs: `journalctl -u app_backend -n 100` or `tail -f /var/log/nginx/error.log`.
  5. **Resource Inspection:** Run `top` and `df -h` to verify the CPU is not pegged at 100% or the disk storage is not completely full.

---

### Scenario 2: SSH to AWS EC2 is failing.
* **Interview Question:** "You are trying to connect to a running EC2 instance via SSH, but it times out. What do you do?"
* **Resolution Workflow:**
  1. **Check Instance Status:** Log in to the AWS Console. Verify the instance state is "Running" and has passed both "Status Checks" (System and Instance status).
  2. **Audit Security Group:** Inspect the associated **Security Group**. Verify there is an **Inbound Rule** permitting TCP port 22. Ensure the source IP matches your current local public IP.
  3. **VPC Routing Check:** Verify the EC2 instance is inside a subnet that has a route to the internet (`0.0.0.0/0` -> Internet Gateway `igw-xxxx` in the VPC Route Table).
  4. **Verify Key Permissions:** Make sure you are using the correct `.pem` key, and its local permissions are set to read-only for the owner:
     ```bash
     chmod 400 my-key.pem
     ```
  5. **Verify SSH Username:** Ensure you are using the correct OS username:
     * Ubuntu: `ssh -i key.pem ubuntu@<IP>`
     * Amazon Linux: `ssh -i key.pem ec2-user@<IP>`

---

### Scenario 3: Docker container is not starting.
* **Interview Question:** "You run `docker run` but the container immediately exits. How do you find out why?"
* **Resolution Workflow:**
  1. **Get Container ID:** Run `docker ps -a` (which lists active and stopped containers) to find the failed container ID and its exit code.
  2. **Inspect Logs:** Run `docker logs <container-id>` to fetch the application stdout/stderr logs. This will usually reveal stack traces, missing environment variable flags, or database connection errors.
  3. **Verify Port Mappings:** Ensure the host port mapped in your command is not already occupied by another service running on the host system (`sudo ss -tulpn`).
  4. **Run Interactively:** Start the container override with an interactive shell to debug:
     ```bash
     docker run -it --entrypoint sh <image-name>
     ```

---

### Scenario 4: Jenkins build failed.
* **Interview Question:** "A Jenkins pipeline build fails. How do you troubleshoot?"
* **Resolution Workflow:**
  1. **Review Console Output:** Open the Jenkins build instance dashboard and click **Console Output**.
  2. **Locate the Failure Stage:** Find the stage that exited with a red light (e.g. Test stage, Build stage).
  3. **Identify the Failure Cause:**
     * **Code Lints/Tests:** If unit tests failed, report back to the developers.
     * **Resource Exhaustion:** If it shows `No space left on device`, run `docker system prune -af` on the Jenkins agent.
     * **Permission Denied:** If it fails during a `docker push` or file copy, verify that the `jenkins` system user belongs to the `docker` group, and keys/credentials are valid in the credentials manager.

---

### Scenario 5: Git push is rejected.
* **Interview Question:** "You run `git push origin main` but Git rejects it. What are the common causes and how do you resolve it?"
* **Resolution Workflow:**
  1. **Out of Sync History:** The remote branch has commits that you do not have locally.
     * **Resolution:** Pull the remote changes first: `git pull origin main`. Resolve any conflicts, commit, and push again.
  2. **Branch Protection:** The remote repository has branch protection enabled on `main` (blocking direct commits).
     * **Resolution:** Create a feature branch, push to it, and open a Pull Request:
       ```bash
       git checkout -b feature/my-changes
       git push origin feature/my-changes
       ```

---

### Scenario 6: Application is not accessible on port 80.
* **Interview Question:** "You deployed a web app running on port 80, but it cannot be accessed. What do you check?"
* **Resolution Workflow:**
  1. **Check Listening Socket:** SSH to the host and run `sudo ss -tulpn | grep :80` to verify that a service is indeed listening on port 80.
  2. **Inspect Host Firewall:** Check if local firewall rules are blocking port 80:
     * Ubuntu: `sudo ufw status`
     * RHEL/CentOS: `sudo firewall-cmd --list-all`
  3. **Inspect AWS Security Groups:** Ensure port 80 inbound is open to `0.0.0.0/0` (anywhere).
  4. **Bind Interface Check:** Ensure the application is binding to `0.0.0.0` (all network interfaces) and not `127.0.0.1` (which restricts connectivity to local requests only).

---

### Scenario 7: EC2 instance is unreachable.
* **Interview Question:** "A server running on AWS EC2 is completely unreachable—no SSH, no web response, and ping fails. What is your action plan?"
* **Resolution Workflow:**
  1. **Check Status Checks:** Go to AWS Console. If "Status Check Failed" is red, the underlying physical hypervisor hosting the instance might have hardware issues.
     * **Action:** Stop and start the instance to migrate it to a healthy host.
  2. **Inspect Console Logs:** Use **Monitor and Troubleshoot > Get System Log** to view the serial console outputs and check for kernel panics or boot drive failures.
  3. **Check Routing & Subnets:** Ensure the instance is inside a subnet with a valid Route Table mapping to an Internet Gateway, and verify that the instance has not lost its public IP address.

---

### Scenario 8: Disk space is full.
* **Interview Question:** "An alert warns that the database server storage disk partition is 100% full. What are your immediate steps?"
* **Resolution Workflow:**
  1. **Identify the Partition:** Run `df -h` to see which mount point is at 100%.
  2. **Find Large Files:** Use `du` to isolate the space hogs:
     ```bash
     sudo du -ah / | sort -rh | head -n 20
     ```
  3. **Safe Deletions:** Clean up package cache files (`apt-get clean`, `yum clean all`) or rotate old application logs.
  4. **Do Not Delete Open Files:** Do not run `rm` on active logs. The storage won't free up because the process still holds the file handle open. Instead, truncate the file:
     ```bash
     > /var/log/app/huge_log.log
     ```
  5. **Long-Term Fix:** Set up automatic log rotation (`logrotate`) and allocate larger EBS volumes if needed.

---

### Scenario 9: Pod is not running.
* **Interview Question:** "You deploy an application to Kubernetes, but the Pod shows a status of `ImagePullBackOff` or `CrashLoopBackOff`. How do you troubleshoot?"
* **Resolution Workflow:**
  1. **ImagePullBackOff:**
     * **Reason:** Kubernetes cannot fetch the container image.
     * **Resolution:** Check the image name and tag spelling. If it is in a private registry, verify that the Pod has the correct `imagePullSecrets` configured.
  2. **CrashLoopBackOff:**
     * **Reason:** The container starts, but crashes immediately repeatedly.
     * **Resolution:** Run `kubectl logs <pod-name>` to view startup application console failures. Run `kubectl describe pod <pod-name>` to check for out-of-memory (OOMKilled) events or configuration mismatches.

---

### Scenario 10: Website is loading slowly.
* **Interview Question:** "A web app is accessible, but loading times are extremely slow. What tools and steps do you use?"
* **Resolution Workflow:**
  1. **Check System Metrics:** SSH into the server and run `top`/`htop` to identify if CPU or RAM utilization is saturated.
  2. **Check Disk IOPS:** Run `iostat -xz 1 10` or check AWS CloudWatch write latency logs to see if database writes are queueing up due to slow disk I/O.
  3. **Diagnose Web Page Assets:** Open Chrome Developer Tools, navigate to the **Network** tab, and identify if the slowdown is Server response time (TTFB - Time to First Byte) or downloading large media assets.
  4. **Check Network Latency:** Run `traceroute <server-ip>` or check network bandwidth logs for network bottlenecks.
  5. **Examine Log Files:** Check if the database has slow query logs enabled.
