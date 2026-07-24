# 📘 DevOps Interview Bible - Volume 12: Production Scenarios (Part 1: Q1 to Q50)

> **Domain:** Real-World Production Outages, Root Cause Analysis (RCA), Incident Triage & System Recovery  
> **Target Audience:** Mid to Principal DevOps Engineers / SREs / Infrastructure Leads  
> **Contents:** Production Incident Scenarios 1 - 50

---

## 📑 Table of Contents (Part 1)
- [Category A: Linux & Server Outages (Scenarios 1 - 12)](#category-a-linux--server-outages-scenarios-1---12)
- [Category B: Docker & Container Outages (Scenarios 13 - 25)](#category-b-docker--container-outages-scenarios-13---25)
- [Category C: AWS & Cloud Infrastructure Outages (Scenarios 26 - 38)](#category-c-aws--cloud-infrastructure-outages-scenarios-26---38)
- [Category D: Terraform & IaC State Incidents (Scenarios 39 - 50)](#category-d-terraform--iac-state-incidents-scenarios-39---50)

---

## Category A: Linux & Server Outages (Scenarios 1 - 12)

### Scenario 1: Server CPU is spiked at 100% and system unresponsive.
* **Symptom:** PagerDuty alert fires for High CPU Utilization (100%). SSH connection is extremely sluggish.
* **Root Cause:** A rogue background process or un-indexed database query spinning CPU.
* **Triage & Diagnostic Workflow:**
  1. Open terminal and run `top -b -n 1 | head -n 20` or `htop`.
  2. Identify top CPU consuming PID (e.g. PID 4512 owned by `www-data`).
  3. Inspect what the process is executing: `cat /proc/4512/cmdline`.
  4. Inspect active system calls: `sudo strace -c -p 4512`.
  5. Check if process is taking network connections: `sudo lsof -p 4512`.
* **Resolution:**
  1. Send graceful shutdown: `kill -15 4512`.
  2. If process refuses to exit after 10s: `kill -9 4512`.
* **Permanent Remedy:** Configure systemd CPU limits (`CPUQuota=200%`) or container cgroups limits.

---

### Scenario 2: `df -h` shows 100% Disk Full, but deleting files (`rm`) does NOT free disk space.
* **Symptom:** App crashes with "No space left on device". Developer ran `rm /var/log/app.log`, but `df -h` still shows 0 bytes free!
* **Root Cause:** Open File Descriptors. Running process (like Nginx or Java) still holds an active file handle pointing to deleted file inode.
* **Diagnostic Command:**
  ```bash
  sudo lsof +L1 | grep deleted
  ```
* **Resolution:**
  Do NOT restart production app if risky. Truncate file descriptor directly via `/proc`:
  ```bash
  # Truncate file descriptor 4 of PID 1234
  echo "" > /proc/1234/fd/4
  ```
* **Permanent Remedy:** Configure `logrotate` with `copytruncate` and never `rm` active log files directly.

---

### Scenario 3: `df -h` shows 50% free space, but app fails with "No space left on device".
* **Symptom:** Disk has 100GB free space according to `df -h`, but new file creation fails.
* **Root Cause:** **Inode Exhaustion.** Million of tiny session/cache files consumed all available filesystem inodes.
* **Diagnostic Command:**
  ```bash
  df -i
  ```
* **Resolution:** Find folder containing millions of tiny files and delete:
  ```bash
  find /var/spool/clientmqueue -type f -delete
  ```
* **Permanent Remedy:** Set up cron cleanup jobs and monitor inode metrics in CloudWatch/Datadog.

---

### Scenario 4: Server load average is 25.0 on a 4-Core CPU, but CPU usage is only 15%.
* **Symptom:** System load average is 25, but `top` shows CPU %user and %sys are low.
* **Root Cause:** **High Disk I/O Wait (%iowait).** Processes are stuck in Uninterruptible Sleep state (`D` state) waiting for slow/failing disk reads/writes.
* **Diagnostic Command:**
  ```bash
  iostat -xz 1
  ```
  *Check `%util` and `await` columns. If `%util = 100%` and `await > 50ms`, disk is bottlenecked.*
* **Resolution:** Identify process doing heavy disk thrashing using `iotop -o`.
* **Permanent Remedy:** Upgrade EBS volume from `gp2` to `gp3` / `io2` or add read replicas.

---

### Scenario 5: High number of `TIME_WAIT` TCP sockets causing port exhaustion.
* **Symptom:** Nginx reverse proxy fails connecting to backend API with `connect() failed (99: Cannot assign requested address)`.
* **Root Cause:** Ephemeral port range (`32768-60999`) exhausted by closed TCP connections lingering in `TIME_WAIT` state for 60s.
* **Diagnostic Command:**
  ```bash
  ss -ant | grep TIME_WAIT | wc -l
  ```
* **Resolution:** Enable TCP socket reuse in `/etc/sysctl.conf`:
  ```bash
  sysctl -w net.ipv4.tcp_tw_reuse=1
  sysctl -w net.ipv4.ip_local_port_range="1024 65535"
  sysctl -p
  ```

---

### Scenario 6: Production Database killed suddenly without error logs inside app.
* **Symptom:** PostgreSQL process disappears randomly at 3:00 AM with exit status 137.
* **Root Cause:** **Linux OOM (Out Of Memory) Killer.** System ran out of RAM, and kernel killed highest memory-scoring process (PostgreSQL).
* **Diagnostic Command:**
  ```bash
  dmesg -T | grep -i "oom-killer"
  ```
* **Resolution:** Adjust `oom_score_adj` for PostgreSQL to `-1000` so kernel never targets it.
* **Permanent Remedy:** Upgrade server RAM, configure Swap space, and tune PostgreSQL `work_mem` / `shared_buffers`.

---

### Scenario 7: SSH connection fails with `Permissions 0777 for '/root/.ssh/id_rsa' are too open`.
* **Symptom:** Automated CI/CD deployment script fails to SSH into target server.
* **Root Cause:** SSH client rejects private key file because permissions are publicly readable.
* **Resolution:**
  ```bash
  chmod 700 ~/.ssh
  chmod 600 ~/.ssh/id_rsa
  chmod 600 ~/.ssh/authorized_keys
  ```

---

### Scenario 8: Server network interface dropping incoming packets under high load.
* **Symptom:** Network latency spikes, intermittent packet loss reported by monitoring.
* **Diagnostic Command:**
  ```bash
  ip -s link show eth0
  ```
  *Check `RX dropped` and `RX errors`.*
* **Root Cause:** Ring buffer size on NIC is too small for incoming burst traffic.
* **Resolution:** Increase network ring buffer size: `ethtool -G eth0 rx 4096 tx 4096`.

---

### Scenario 9: Application hangs because `/tmp` directory mounted as read-only.
* **Symptom:** App fails to start with `Read-only file system` error writing to `/tmp`.
* **Root Cause:** Filesystem corruption caused Linux kernel to remount disk as read-only (`errors=remount-ro`) to prevent data corruption.
* **Diagnostic Command:**
  ```bash
  dmesg | grep -i "filesystem error\|read-only"
  ```
* **Resolution:** Boot into rescue mode, unmount disk, and run `fsck.ext4 -f /dev/sda1`.

---

### Scenario 10: Server clock drift causing OAuth / AWS API signature validation failures.
* **Symptom:** AWS CLI calls return `RequestTimeTooSkewed`.
* **Root Cause:** System clock drifted by more than 5 minutes due to stopped NTP daemon.
* **Resolution:**
  ```bash
  sudo systemctl restart systemd-timesyncd
  # Or force sync via chrony:
  sudo chronyc tracking
  ```

---

### Scenario 11: Zombie processes eating process table PIDs.
* **Symptom:** `ps aux` shows hundreds of `<defunct>` processes.
* **Root Cause:** Buggy parent process failed to reap child process exit statuses (`waitpid`).
* **Resolution:** Identify parent PID using `ps -ef | grep defunct` and send `SIGCHLD`:
  ```bash
  kill -s SIGCHLD <PARENT_PID>
  ```
  If parent ignores signal, kill parent process so PID 1 adopts and cleans zombies.

---

### Scenario 12: DNS resolution fails intermittently inside server.
* **Symptom:** `curl https://api.github.com` fails 30% of the time with `Could not resolve host`.
* **Root Cause:** Glibc resolver sends parallel IPv4 (A) and IPv6 (AAAA) queries over UDP, causing race condition dropped responses.
* **Resolution:** Add `options single-request-reopen` inside `/etc/resolv.conf`.

---

## Category B: Docker & Container Outages (Scenarios 13 - 25)

### Scenario 13: Docker container crashes immediately with `Exit Code 137`.
* **Symptom:** `docker ps -a` shows container status `Exited (137)`.
* **Root Cause:** Container exceeded its allocated memory limit (`--memory`) and was killed by OOM Killer.
* **Resolution:** Check `docker inspect <container>` memory limits and increase RAM limit or fix app memory leak.

---

### Scenario 14: Docker container crashes immediately with `Exit Code 1`.
* **Symptom:** Container starts and exits instantly with Code 1.
* **Root Cause:** Application unhandled exception, syntax error, or missing environment variable on boot.
* **Diagnostic Command:**
  ```bash
  docker logs --tail 100 <container_id>
  ```

---

### Scenario 15: Docker daemon disk full `/var/lib/docker` 100% full.
* **Symptom:** `docker build` or `docker run` fails with `no space left on device`.
* **Root Cause:** Unused image layers, dead containers, and un-pruned volumes filling host disk.
* **Resolution:**
  ```bash
  docker system prune -af --volumes
  ```
* **Permanent Remedy:** Move Docker data root to dedicated volume in `/etc/docker/daemon.json` (`"data-root": "/mnt/docker"`).

---

### Scenario 16: Container cannot reach external internet, but host can.
* **Symptom:** Host can ping `8.8.8.8`, but `docker run alpine ping 8.8.8.8` fails.
* **Root Cause:** Linux IP Forwarding disabled in kernel or `iptables` forwarding rules corrupted.
* **Resolution:**
  ```bash
  sudo sysctl -w net.ipv4.ip_forward=1
  sudo systemctl restart docker
  ```

---

### Scenario 17: Container logs filling host disk (`/var/lib/docker/containers/*-json.log`).
* **Symptom:** A single container generated 50GB log file in JSON format.
* **Root Cause:** Missing log rotation configuration in Docker daemon.
* **Resolution:** Configure log max size in `/etc/docker/daemon.json`:
  ```json
  {
    "log-driver": "json-file",
    "log-opts": { "max-size": "10m", "max-file": "3" }
  }
  ```

---

### Scenario 18: `docker build` extremely slow due to sending huge build context.
* **Symptom:** `docker build` takes 5 minutes sending 2GB build context before building.
* **Root Cause:** Sending local `node_modules`, `.git`, or build binaries to Docker daemon.
* **Resolution:** Create `.dockerignore` file:
  ```text
  .git
  node_modules
  build/
  *.zip
  ```

---

### Scenario 19: App inside container cannot connect to MySQL running on local Host machine.
* **Symptom:** App inside container trying to connect to `127.0.0.1:3306` gets connection refused.
* **Root Cause:** `127.0.0.1` inside container refers to container itself, NOT host machine!
* **Resolution:** Connect to host gateway IP (`172.17.0.1`) or run with `--add-host=host.docker.internal:host-gateway`.

---

### Scenario 20: Docker Compose services fail to communicate using service names.
* **Symptom:** `frontend` container cannot reach `http://backend:5000`.
* **Root Cause:** Containers attached to default `bridge` network (which lacks automatic DNS) instead of user-defined network.
* **Resolution:** Define custom network in `docker-compose.yml` and attach all services.

---

### Scenario 21: Container permissions error writing to host bind mount directory.
* **Symptom:** App inside container gets `Permission denied` writing to `-v /host/data:/app/data`.
* **Root Cause:** App inside container runs as UID 10001, but host directory `/host/data` is owned by `root` (UID 0).
* **Resolution:** Fix host directory permissions: `chown -R 10001:10001 /host/data`.

---

### Scenario 22: Docker image build fails with `429 Too Many Requests` pulling base image.
* **Symptom:** `FROM ubuntu:22.04` fails on Docker Hub pull.
* **Root Cause:** Hit Docker Hub unauthenticated pull rate limit (100 pulls per 6 hours per IP).
* **Resolution:** Authenticate via `docker login` with Docker Hub credentials or mirror base images into private AWS ECR.

---

### Scenario 23: Port mapping conflict `bind: address already in use`.
* **Symptom:** `docker run -p 80:80 nginx` fails.
* **Root Cause:** Another host service (like system Nginx or Apache) is already listening on Port 80.
* **Diagnostic Command:**
  ```bash
  sudo ss -tulpn | grep :80
  ```
* **Resolution:** Stop host process or change container host port mapping (`-p 8080:80`).

---

### Scenario 24: High CPU usage in `containerd-shim` processes.
* **Symptom:** CPU spiked on host; `ps aux` shows `containerd-shim` using 100% CPU.
* **Root Cause:** Container app in infinite loop or failing healthcheck constantly spawning sub-processes.
* **Resolution:** Identify container ID from shim path (`/var/run/containerd/io.containerd.runtime.v2.task/moby/<ID>`) and inspect logs.

---

### Scenario 25: Docker image size is 1.5GB for a simple Go web server.
* **Symptom:** Deployment takes forever pulling 1.5GB image.
* **Root Cause:** Single-stage build copying full Go SDK compiler toolchain.
* **Resolution:** Convert to Multi-Stage Dockerfile with Scratch / Alpine runtime (Shrinks to 15MB).

---

## Category C: AWS & Cloud Infrastructure Outages (Scenarios 26 - 38)

### Scenario 26: EC2 Instance in Private Subnet cannot run `apt update` or reach internet.
* **Symptom:** SSH into EC2 in private subnet works via Bastion, but outbound HTTP requests time out.
* **Root Cause:** NAT Gateway missing in Route Table or NAT Gateway assigned to Private Subnet instead of Public Subnet.
* **Triage Steps:**
  1. Check Subnet Route Table: Ensure `0.0.0.0/0` points to `nat-gateway-id`.
  2. Verify NAT Gateway is located in a **Public Subnet** with an assigned Elastic IP.
  3. Check NAT Gateway status is `Available`.

---

### Scenario 27: Web app on EC2 inaccessible over Internet (Connection Timed Out).
* **Symptom:** Browser loading `http://PUBLIC_IP` times out.
* **Root Cause Breakdown:**
  1. **Security Group:** Inbound Port 80 not allowed from `0.0.0.0/0`.
  2. **Route Table:** Subnet lacks route `0.0.0.0/0 -> igw-id`.
  3. **NACL:** Inbound or outbound ephemeral ports blocked in NACL.
  4. **OS Firewall:** `ufw` / `iptables` inside EC2 blocking port 80.

---

### Scenario 28: AWS ALB returns "502 Bad Gateway" error to users.
* **Symptom:** End users receive HTTP 502 error page from Application Load Balancer.
* **Root Cause:** ALB cannot establish HTTP connection to target EC2 instances.
* **Triage Steps:**
  1. Check ALB Target Group Health status: Targets marked `Unhealthy`.
  2. Check target EC2 Security Group: Allow inbound traffic on app port FROM ALB Security Group ID.
  3. Check app listener on EC2 (`curl http://localhost:8080/health`).

---

### Scenario 29: AWS S3 Bucket `AccessDenied` error uploading files via EC2 IAM Role.
* **Symptom:** App on EC2 calling `s3:PutObject` receives HTTP 403 Forbidden.
* **Root Cause Options:**
  1. IAM Role policy missing `s3:PutObject` permission.
  2. S3 Bucket Policy contains an explicit `Deny` statement.
  3. S3 Bucket encrypted with KMS key, but IAM Role lacks `kms:GenerateDataKey` permission.

---

### Scenario 30: AWS Lambda function fails with "Task timed out after 3.00 seconds".
* **Symptom:** API Gateway returns 504 Gateway Timeout on Lambda endpoints.
* **Root Cause:** Default Lambda timeout is 3 seconds; DB query or external API call took longer.
* **Resolution:** Increase Lambda timeout configuration (up to 15 mins) and optimize database queries / connection pooling.

---

### Scenario 31: Lambda function in VPC cannot connect to AWS S3.
* **Symptom:** Lambda attached to VPC private subnet times out calling S3 API.
* **Root Cause:** S3 API is on public internet. Private VPC subnet needs a **Gateway VPC Endpoint for S3** (or NAT Gateway).
* **Resolution:** Create a free **S3 Gateway VPC Endpoint** and attach to subnet route table.

---

### Scenario 32: EC2 Auto Scaling Group keeps launching and terminating instances in a loop.
* **Symptom:** ASG constantly terminates newly launched instances after 5 minutes.
* **Root Cause:** ASG configured with **ELB Health Check type**, but new EC2 instances take 7 minutes to initialize app, failing ELB health check during boot.
* **Resolution:** Increase ASG **Health Check Grace Period** from 300s to 600s.

---

### Scenario 33: RDS PostgreSQL Database storage 100% full, database enters `storage-full` state.
* **Symptom:** All DB write queries fail; RDS console shows status `storage-full`.
* **Resolution:**
  1. Modify RDS storage size in console (Add 50GB).
  2. Enable **RDS Storage Auto-Scaling**.

---

### Scenario 34: AWS CloudFront CDN serving outdated static website files after deployment.
* **Symptom:** Deployed new code to S3, but users still see old website assets.
* **Root Cause:** CloudFront Edge locations cached old `index.html` file based on TTL settings.
* **Resolution:** Create a CloudFront Invalidation for path `/*`.

---

### Scenario 35: EC2 instance loses Public IP after Stop and Start.
* **Symptom:** EC2 stopped for maintenance; upon start, old public IP changed, breaking DNS!
* **Root Cause:** Dynamic public IPs in AWS change upon stop/start.
* **Resolution:** Assign a static **Elastic IP (EIP)** or point DNS to ALB / Route 53 Alias record.

---

### Scenario 36: S3 Bucket costs spiking unexpectedly by $2,000/month.
* **Symptom:** AWS Billing alert fires for S3 storage charges.
* **Root Cause:** Failed S3 Multipart Uploads leaving incomplete file parts accumulating invisibly in bucket.
* **Resolution:** Add S3 Lifecycle Rule to automatically **Abort incomplete multipart uploads** after 7 days.

---

### Scenario 37: RDS Database CPU at 100% causing application connection pool exhaustion.
* **Symptom:** API latency spikes; RDS CPU at 100%.
* **Diagnostic Steps:** Run Performance Insights in RDS console to identify top slow SQL queries lacking indexes.
* **Resolution:** Add missing SQL indexes, enable RDS Proxy connection pooling, or scale instance class.

---

### Scenario 38: AWS Route 53 DNS failover not triggering during primary region outage.
* **Symptom:** Primary region down, but Route 53 still sending traffic to failed primary ALB.
* **Root Cause:** Route 53 Health Check path `/` returned HTTP 200 from ALB, even though backend target group instances behind ALB were 500 failing!
* **Resolution:** Point Route 53 Health Check path directly to application deep health check endpoint `/health/deep`.

---

## Category D: Terraform & IaC State Incidents (Scenarios 39 - 50)

### Scenario 39: `Error: Error acquiring the state lock` in CI/CD pipeline.
* **Symptom:** `terraform apply` in GitHub Actions fails with state lock error.
* **Root Cause:** A previous CI job crashed mid-execution, leaving lock item in DynamoDB.
* **Resolution:** Verify no other job is running, then run `terraform force-unlock <LOCK_ID>`.

---

### Scenario 40: `terraform apply` attempts to destroy and re-create production Database!
* **Symptom:** Terraform plan shows `-/+ aws_db_instance.prod (replacement)`.
* **Root Cause:** Changed an immutable attribute (e.g. `db_name` or `availability_zone`) that requires resource recreation.
* **Resolution:**
  1. Abort apply!
  2. Add `lifecycle { prevent_destroy = true }` to resource block.
  3. Revert HCL attribute change.

---

### Scenario 41: Someone manually modified a Security Group rule in AWS Console (Configuration Drift).
* **Symptom:** Security Group drifted from code configuration.
* **Resolution:** Run `terraform plan` to view drift. Running `terraform apply` will automatically overwrite manual AWS changes and restore state back to code definition.

---

### Scenario 42: Terraform state file deleted / lost accidentally from local disk.
* **Symptom:** `terraform.tfstate` missing; running apply wants to rebuild existing resources from scratch.
* **Resolution:**
  1. If using S3 remote backend, restore state from S3 Object Versioning history.
  2. If local, run `terraform import` line-by-line for every resource.

---

### Scenario 43: Two team members apply changes simultaneously, corrupting state.
* **Symptom:** `.tfstate` corrupted with syntax errors.
* **Root Cause:** Team was using Local State file on shared drive without State Locking.
* **Resolution:** Migrate backend immediately to **S3 + DynamoDB State Locking**.

---

### Scenario 44: `Error: Resource already exists` during `terraform apply`.
* **Symptom:** `terraform apply` fails because S3 bucket already exists in AWS account.
* **Root Cause:** Bucket created manually previously, but not tracked in `.tfstate`.
* **Resolution:** Run `terraform import aws_s3_bucket.my_bucket my-bucket-name`.

---

### Scenario 45: `Cycle: aws_s3_bucket.a -> aws_s3_bucket.b -> aws_s3_bucket.a`.
* **Symptom:** Terraform fails with Circular Dependency graph error.
* **Resolution:** Refactor HCL code to break cyclic reference by using local variables or separate resource blocks.

---

### Scenario 46: Terraform state file containing plaintext DB passwords pushed to public GitHub.
* **Symptom:** Credentials leaked in repository.
* **Emergency Response:**
  1. Revoke DB password / AWS keys immediately in cloud!
  2. Use `git filter-repo` to scrub state file from Git history.
  3. Configure S3 Remote Backend and add `*.tfstate` to `.gitignore`.

---

### Scenario 47: `terraform plan` is taking 30 minutes to complete.
* **Symptom:** `terraform plan` hangs for 30 minutes on massive infrastructure stack.
* **Root Cause:** State file contains 1,000+ resources; Terraform queries AWS API for every single resource sequentially.
* **Resolution:** Split massive mono-repo state into smaller decoupled module stacks (VPC stack, App stack, DB stack).

---

### Scenario 48: Renaming a resource in HCL code causes Terraform to want to delete and recreate it.
* **Symptom:** Renamed `resource "aws_instance" "web"` to `resource "aws_instance" "app"`.
* **Resolution:** Use `moved` block in HCL (Terraform 1.1+) to rename without destroying:
  ```hcl
  moved {
    from = aws_instance.web
    to   = aws_instance.app
  }
  ```

---

### Scenario 49: `terraform init` fails with `Failed to install provider`.
* **Symptom:** Provider download times out in restricted environment.
* **Resolution:** Configure local provider mirror directory (`terraform providers mirror /path/to/dir`).

---

### Scenario 50: `terraform apply` partially succeeds, then fails mid-way.
* **Symptom:** 5 resources created, 6th failed due to quota limit.
* **Resolution:** State file tracks the 5 created resources safely. Fix quota limit in cloud, then re-run `terraform apply` to complete remaining resource.
