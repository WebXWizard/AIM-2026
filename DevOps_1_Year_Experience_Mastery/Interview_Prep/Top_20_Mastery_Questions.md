# 🎓 Top 20 DevOps Engineer (1-Year Experience) Interview Questions

This document compiles the top 20 questions and answers asked in interviews for DevOps Engineers with 1 year of experience.

---

### Q1: What is systemd and how does it manage services?
* **Answer:** `systemd` is the default system initialization system and service manager for Linux operating systems, running as the root process with PID 1. It manages system initialization, mounts filesystems, and controls background services (daemons) using unit configuration files (e.g. `service_name.service`). Commands like `systemctl` are used to start, stop, enable, or check daemon status.

### Q2: What is the load average in Linux and what does it tell you?
* **Answer:** The load average represents the average number of processes in a runnable state (waiting for CPU cycles) or uninterruptible state (waiting for disk or network I/O) over 1, 5, and 15 minutes. It helps identify CPU saturation or disk I/O bottlenecks. On a 4-core server, a load average of 4.00 means 100% hardware utilization.

### Q3: What is swap memory and when is it used?
* **Answer:** Swap memory is a designated area on a storage drive (either a partition or a file) used by the Linux OS kernel when the physical RAM is fully saturated. Idle memory pages are moved from RAM to swap space to free up memory. Relying on swap space degrades performance because disk access is much slower than RAM.

### Q4: Difference between Layer 4 and Layer 7 Load Balancers?
* **Answer:**
  * **Layer 4 Load Balancer (Transport Layer):** Routes incoming connections based only on IP protocols and port numbers (TCP/UDP). It does not inspect packet payloads. Extremely fast, but lacks application routing capabilities.
  * **Layer 7 Load Balancer (Application Layer):** Routes connections based on application-level data (e.g., HTTP path, cookie headers, query parameters). It can handle SSL/TLS termination, HTTP-to-HTTPS redirects, and path-based routing.

### Q5: Explain the SSL/TLS Handshake process.
* **Answer:**
  1. **Client Hello:** Sends supported TLS versions and cipher suites.
  2. **Server Hello:** Sends selected TLS version, cipher suite, and its SSL Certificate.
  3. **Verification:** Client validates the certificate with trusted CAs.
  4. **Pre-Master Secret:** Client generates a pre-master secret, encrypts it with the server's public key (from the certificate), and sends it to the server.
  5. **Session Keys:** Both generate symmetric session keys.
  6. **Finished:** Secure encrypted communication is established.

### Q6: What is a Reverse Proxy and how does it differ from a Forward Proxy?
* **Answer:**
  * **Forward Proxy:** Sits in front of client devices. It intercepts outbound traffic to the internet, hiding client IPs from web servers (e.g., corporate network proxy).
  * **Reverse Proxy:** Sits in front of backend servers. It intercepts inbound public requests, routing them to internal server processes (e.g., Nginx routing port 80 requests to node processes on port 3000). It handles SSL termination and load balancing, hiding backend server IPs.

### Q7: What is the difference between Git Merge and Git Rebase?
* **Answer:**
  * **Git Merge:** Combines commits from one branch into another via a merge commit, preserving chronological history. Safe, but can lead to a cluttered history.
  * **Git Rebase:** Moves the base of your feature branch commits to the tip of the target branch, rewriting history. It creates a clean, linear commit timeline. Never use rebase on remote shared branches.

### Q8: Explain the difference between `git reset` and `git revert`.
* **Answer:**
  * **`git reset`** rewrites branch history by moving the HEAD pointer backward to a target commit, discarding subsequent commits (or keeping them unstaged with `--soft`). Unsafe for remote shared branches.
  * **`git revert`** creates a new commit that applies the exact opposite changes of a target commit, preserving history. Safe for shared remote branches.

### Q9: Virtual Machine (VM) vs Container?
* **Answer:**
  * **VM:** Runs on a Hypervisor. Each VM contains a complete Guest OS, virtual device drivers, and applications. Boots in minutes, consumes gigabytes of memory, and requires hardware emulation.
  * **Container:** Shares the Host OS kernel. It uses kernel namespaces and cgroups to isolate user-space processes, booting in seconds and consuming megabytes of memory.

### Q10: What is the difference between CMD and ENTRYPOINT in a Dockerfile?
* **Answer:**
  * **`ENTRYPOINT`** sets the default command that runs when the container starts. It is not easily overridden.
  * **`CMD`** sets default parameters or arguments. If you run the container with extra arguments, those arguments override `CMD` but append to `ENTRYPOINT`.

### Q11: Difference between COPY and ADD in a Dockerfile?
* **Answer:** `COPY` is used to copy local files/directories from the host machine into the container image. `ADD` does the same, but also allows copying files from remote URL paths and automatically extracts zipped tar files into the target container directory.

### Q12: What are the Docker Networking Types?
* **Answer:**
  * **bridge:** Creates an isolated virtual network on the host. Containers on the same bridge can communicate.
  * **host:** Removes network isolation between the container and the host. The container uses the host system's IP and ports directly.
  * **none:** Disables all networking.
  * **overlay:** Enables communication between containers running on different hosts (used in Swarm and Kubernetes).

### Q13: What is a Jenkins Shared Library and why is it used?
* **Answer:** A Shared Library is a collection of reusable Groovy scripts stored in a separate Git repository. It allows teams to share common pipeline functions and logic across multiple project Jenkinsfiles, keeping individual pipeline code clean and DRY.

### Q14: Explain the difference between a Security Group and a Network ACL (NACL) in AWS.
* **Answer:**
  * **Security Group:** Operates at the **instance** level (virtual firewall). It is **stateful** (if inbound traffic is allowed, outbound response is automatically allowed). Supports only "allow" rules.
  * **NACL:** Operates at the **subnet** level. It is **stateless** (both inbound and outbound traffic must be explicitly configured). Supports both "allow" and "deny" rules, processed in numerical order.

### Q15: What is the difference between AWS EBS and AWS EFS?
* **Answer:**
  * **EBS (Elastic Block Store):** High-performance block storage attached to a single EC2 instance at a time (functions like a local hard drive).
  * **EFS (Elastic File System):** Shared file storage accessible from multiple EC2 instances concurrently across multiple Availability Zones.

### Q16: What is the Terraform State File and why is it critical?
* **Answer:** The state file (`terraform.tfstate`) maps your HCL resource configurations to real-world infrastructure resources in the cloud provider. It tracks resource attributes, metadata, and dependencies. It is critical because it acts as Terraform's source of truth for planning and applying infrastructure changes.

### Q17: What is Ansible and how does its Agentless architecture work?
* **Answer:** Ansible is an open-source configuration management tool. It operates on an **Agentless Architecture**, meaning it does not require any background agent software to run on target nodes. It only requires SSH access (for Linux) or WinRM (for Windows) and Python installed, minimizing resource usage and reducing security exposure.

### Q18: Difference between a Deployment and a StatefulSet in Kubernetes?
* **Answer:**
  * **Deployment:** Manages stateless pods. Pods are interchangeable and get random, dynamic hostnames and IP addresses. Ideal for frontend web applications.
  * **StatefulSet:** Manages stateful pods. Pods are assigned stable, persistent unique identifiers (e.g. `db-0`, `db-1`) and persistent volume connections that match. Ideal for databases and cluster services.

### Q19: Explain the difference between ConfigMap and Secret in Kubernetes.
* **Answer:**
  * **ConfigMap:** Stores non-sensitive configuration data in key-value pairs (e.g. environment labels, config files).
  * **Secret:** Stores sensitive data (e.g., API keys, passwords, database credentials) encoded in Base64. Base64 is only encoding, not encryption; K8s Secrets should be secured using encryption-at-rest or integration with tools like HashiCorp Vault.

### Q20: How does Prometheus collect metrics from targets?
* **Answer:** Prometheus uses a **pull-based** model. It periodically makes HTTP GET queries to target configurations (defined under `/metrics` paths of target servers or Node Exporters) at defined intervals, rather than having applications push metric lines.
