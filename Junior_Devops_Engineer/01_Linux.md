# DevOps Master Curriculum: Module 01 - Linux Systems Administration

This module provides a production-grade, deep-dive guide to Linux Systems Administration for aspiring platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is Linux?
Linux is an open-source, Unix-like operating system kernel created by Linus Torvalds in 1991. When combined with utility software (GNU tools, shells, package managers, and graphical servers), it forms a complete operating system distribution (e.g., Ubuntu, RedHat, Rocky Linux).

### Why is it used in DevOps?
Over 90% of the world's public cloud instances, container engines, and virtual machines run on Linux. It is used because of its lightweight resource usage, robust multi-user security, high performance under heavy IOPS load, and complete programmability via command-line APIs and shell scripts.

### What problem does it solve?
Linux solves the problem of high licensing costs and system bloat. Unlike proprietary operating systems (like Windows Server), Linux distros can be scaled down to run on less than 100MB of RAM, can be customized to remove all unnecessary system libraries, and do not require GUI layers, reducing host resource consumption and vulnerability footprints.

### Real-World Analogy
Think of Linux as a high-end commercial truck engine. The **Kernel** is the actual physical engine block that burns fuel to turn the driveshaft (interacts with the hardware). The **Distro** (like Ubuntu) is the truck body built around that engine, complete with seats, dials, and air conditioning. The **Shell** is the steering wheel and dashboard pedals that allow the driver (the DevOps engineer) to control the engine's movements.

### Basic Architecture
At a high level, the Linux environment is divided into three abstraction tiers:

```text
  [ User Applications / Shell (bash/zsh) ]   <── User Space
                     │ (System Calls)
                     ▼
  [ Linux Kernel (Scheduler, VFS, Memory) ]  <── Kernel Space
                     │ (Drivers)
                     ▼
  [ Physical Hardware (CPU, RAM, Disks) ]    <── Physical Layer
```

---

## 2. Internal Working

### Kernel Space vs. User Space
- **User Space**: The restricted memory area where user applications, databases, Nginx servers, and shells run. Processes running here cannot access physical hardware directly; they must ask the kernel for permission.
- **Kernel Space**: The privileged memory area where the core Linux kernel executes. It has absolute, unrestricted access to the physical CPU, memory, and devices.

### System Calls (Syscalls)
When a program in User Space needs to read a file from the disk, send a packet over the network, or allocate memory, it triggers a **System Call**. This causes a CPU context switch from User Mode (Ring 3) to Kernel Mode (Ring 0) using software interrupts. Common syscalls include:
* `fork()`: Creates a child process by duplicating the calling process.
* `execve()`: Executes a new program binary file.
* `read()` / `write()`: Handles file descriptor I/O operations.
* `socket()`: Opens a network communication endpoint.

### Linux Boot Lifecycle
The exact sequence from powering on a host to getting a login prompt:

```text
  [ Motherboard ROM ] ➔ BIOS/UEFI scans hardware & reads Master Boot Record (MBR)
           │
           ▼
  [ Bootloader ]      ➔ GRUB loads Kernel image & Initial RAM disk (initrd) into memory
           │
           ▼
  [ Kernel Setup ]    ➔ Kernel initializes device drivers & mounts temporary filesystem
           │
           ▼
  [ Init Process ]    ➔ Launches Systemd (PID 1), which starts services in target targets
```

### Important Terminologies
* **Inode (Index Node)**: A metadata record on the disk representing a file. It contains file size, owner ID, permissions, and block pointers, but *does not* store the filename itself.
* **Virtual File System (VFS)**: An abstraction layer inside the kernel that allows applications to access different filesystems (ext4, XFS, NFS) using the same standard system calls.
* **Process Descriptor (`task_struct`)**: The internal kernel struct tracking a running process's state, priority, open file descriptors, and memory maps.

---

## 3. Production Usage

### Enterprise Deployments
In enterprise cloud topologies, Linux servers are deployed as lightweight VMs (AWS EC2 instances) or container nodes (EKS nodes). They are hardened by disabling graphical user interfaces (running headless) and configured to forward logs to central repositories.

### Production Scaling Considerations
* **File Descriptors**: In production, highly concurrent servers (like Nginx reverse proxies) frequently run out of file connections. The default kernel limit is often `1024` per process. SREs increase this to `65535` or higher by configuring `/etc/security/limits.conf` (`nofile` limits).
* **Virtual Memory (Swap)**: For low-latency microservices, swap memory is often disabled (essential for Kubernetes nodes) to prevent disk I/O latency spikes from slowing down container responsiveness.

---

## 4. Hands-On Labs

### Beginner Lab: Managing Users, Directories & Permissions
1. Create a new user group for DevOps engineers:
   ```bash
   sudo groupadd devops
   ```
2. Create a new user and add them to the group:
   ```bash
   sudo useradd -m -g devops -s /bin/bash junior-sre
   ```
3. Create a shared project folder and configure directory ownership:
   ```bash
   sudo mkdir -p /var/www/project
   sudo chown -R junior-sre:devops /var/www/project
   ```
4. Set permissions using chmod (read/write/execute for owner, read/write for group, none for others):
   ```bash
   chmod -R 760 /var/www/project
   ```

### Intermediate Lab: Managing Systemd Services & Logs
Let's create and daemonize a mock Python application:
1. Save this script as `/usr/local/bin/mock_app.py`:
   ```python
   #!/usr/bin/env python3
   import time
   import sys
   while True:
       print("SRE Monitoring Probe: Healthy", flush=True)
       time.sleep(10)
   ```
   Make it executable: `sudo chmod +x /usr/local/bin/mock_app.py`
2. Create a Systemd Unit configuration file at `/etc/systemd/system/mock.service`:
   ```ini
   [Unit]
   Description=Mock DevOps Background Service
   After=network.target

   [Service]
   Type=simple
   ExecStart=/usr/local/bin/mock_app.py
   Restart=always
   User=nobody

   [Install]
   WantedBy=multi-user.target
   ```
3. Reload systemd, start the daemon, and inspect status:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start mock.service
   sudo systemctl enable mock.service
   sudo systemctl status mock.service
   ```
4. View service logs:
   ```bash
   journalctl -u mock.service --no-pager -n 20
   ```

### Advanced Lab: Performance Triage & File Descriptor Tuning
1. Check current system-wide open file descriptor limits:
   ```bash
   cat /proc/sys/fs/file-max
   ```
2. Check limits for the current user session:
   ```bash
   ulimit -n
   ```
3. Increase the open files limit permanently. Open `/etc/security/limits.conf` and append:
   ```text
   * soft nofile 65535
   * hard nofile 65535
   ```
4. Apply kernel sysctl optimizations. Open `/etc/sysctl.conf` and append net socket queue tunings:
   ```text
   net.core.somaxconn = 1024
   net.ipv4.tcp_max_syn_backlog = 2048
   ```
   Apply immediately: `sudo sysctl -p`

---

## 5. DevOps Perspective

### Integration with CI/CD
CI/CD runners (like GitHub Actions runners or Jenkins nodes) are standard Linux containers or VMs. Pipelines run shell commands (`apt-get`, `rsync`, `scp`) directly in a Linux environment.

### Integration with Containers & Kubernetes
Containers share the host Linux kernel. Kubernetes schedules Pods on Linux hosts. The container isolation boundary is constructed using standard Linux kernel features: Namespaces (isolation) and cgroups (resource limits).

### Integration with AWS, IaC & Terraform
Terraform is written and executed in Linux systems. Terraform provisions AWS resources (like EC2 instances running Amazon Linux/Ubuntu AMIs) and configures them via `user_data` bash scripts running during first boot.

---

## 6. Troubleshooting

### Real-World Incident: Web Server Unresponsive (Out of Memory)
- **Symptom**: Web site returns HTTP 502/504 errors. Connecting to the host via SSH is sluggish or fails.
- **Root Cause**: The Java application had a memory leak, consumed all available RAM, and triggered the Linux kernel **OOM (Out of Memory) Killer** daemon. The OOM Killer terminated the Nginx process.
- **Debugging & Recovery Steps**:
  1. Inspect kernel message buffers to confirm OOM invocation:
     ```bash
     dmesg -T | grep -i oom
     # Or check syslog
     sudo grep -i "killed process" /var/log/syslog
     ```
  2. Identify memory hog processes using `htop` or sorting `ps`:
     ```bash
     ps aux --sort=-%mem | head -n 10
     ```
  3. Restart the web server and resolve Java JVM parameters:
     ```bash
     sudo systemctl restart nginx
     ```

### Triage Commands Cheat Sheet
* `top -b -n 1 | head -n 20`: Read system CPU and RAM usage in non-interactive mode.
* `df -h`: Check if any mount partition is 100% full.
* `du -sh /var/log/* | sort -rh`: Locate large files eating up disk space.
* `ss -tulpn`: List all active listening TCP/UDP ports and their process owners.
* `tail -f /var/log/nginx/error.log`: Real-time tracking of Nginx server crash logs.

---

## 7. Best Practices

* **Headless Deployment**: Never install desktop GUI packages on production servers. This minimizes RAM footprints and decreases vulnerability risks.
* **Configure Time Sync**: Always enable NTP (Network Time Protocol) using `chrony` or `systemd-timesyncd` to ensure distributed transaction logs remain in sync.
* **Limit Root Executions**: Never run application servers (like Node or Java) directly as the `root` user. Run them using low-privilege users (`nobody` or `appuser`).

---

## 8. Security

### Hardening the Host
1. **Disable Password Authentication**: Force users to login using SSH keys only. Modify `/etc/ssh/sshd_config`:
   ```text
   PasswordAuthentication no
   PermitRootLogin no
   ```
   Restart SSH daemon: `sudo systemctl restart ssh`
2. **Fail2ban Integration**: Install `fail2ban` to automatically block IP addresses attempting brute-force logins.
3. **Audit Trails**: Read login logs to inspect unauthorized attempts:
   ```bash
   sudo tail -n 100 /var/log/auth.log
   ```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is an Inode in Linux?**
   - *Answer*: An inode is a data structure on Linux filesystems that stores metadata about a file (size, permissions, blocks location, timestamps). It does not store the file's name.
   - *Follow-up*: How do you check the inode utilization of a directory? (Answer: `df -i`).
2. **What does the command `chmod 755 file.sh` do?**
   - *Answer*: Sets permissions: Read/Write/Execute (7) for the Owner, Read/Execute (5) for the Group, and Read/Execute (5) for others.
   - *Follow-up*: What are symbolic representations of permissions? (Answer: `u` user, `g` group, `o` others, `r` read, `w` write, `x` execute).
3. **What is the difference between a Hard Link and a Soft Link?**
   - *Answer*: A hard link points directly to the file's underlying inode, behaving like a copy of the name pointing to the same data block. A soft link (symbolic link) points to the target path string, behaving like a shortcut.
   - *Follow-up*: Can hard links cross filesystem boundaries? (Answer: No, only soft links can).
4. **How do you search for the string "error" inside files in a logs directory recursively?**
   - *Answer*: `grep -r "error" /var/log/`
   - *Follow-up*: How do you make the search case-insensitive? (Answer: `grep -ri "error" /var/log/`).
5. **What is the purpose of the `/etc/fstab` file?**
   - *Answer*: It contains details of all storage devices, partitions, and filesystems that need to be mounted automatically on boot.
   - *Follow-up*: What happens if there is a syntax error in this file? (Answer: The server will hang on boot and enter emergency rescue mode).
6. **What is the difference between `ps aux` and `top`?**
   - *Answer*: `ps aux` prints a static snapshot of all running processes. `top` provides a real-time, interactive monitoring window of process CPU/memory.
   - *Follow-up*: How do you sort `top` output by memory usage? (Answer: Press `Shift + M`).
7. **What is the difference between `kill` and `kill -9`?**
   - *Answer*: `kill` sends a standard SIGTERM signal (15), asking the process to clean up resources and shut down gracefully. `kill -9` sends a SIGKILL signal, immediately terminating the process at the kernel level without cleanup.
   - *Follow-up*: Why is running `kill -9` on database processes risky? (Answer: Can corrupt storage tables).
8. **What does `df -h` show?**
   - *Answer*: Displays disk usage and free space on all mounted filesystems in human-readable formats (GB, MB).
   - *Follow-up*: What does `du -sh` show? (Answer: Shows the cumulative storage size of a specific directory).
9. **Explain the meaning of load average numbers shown in `uptime` output.**
   - *Answer*: They represent CPU load averages over the last 1, 5, and 15 minutes.
   - *Follow-up*: If your CPU has 4 cores, what does a load average of 8 mean? (Answer: The CPU is overloaded, and processes are waiting in queues for compute time).
10. **What is the default init system in modern Linux distributions?**
    - *Answer*: Systemd. It manages daemon lifecycles and starts processes in parallel during boot.
    - *Follow-up*: What was the older init system? (Answer: SysV Init).

### Intermediate Questions (10)

1. **What is the difference between Systemd and SysV Init?**
   - *Answer*: SysV Init starts service scripts sequentially (one after another), making boot times slow. Systemd starts services in parallel using socket activation, manages dependencies automatically, runs targets instead of runlevels, and aggregates logs via journald.
   - *Follow-up*: How do you check if a service is set to start on boot? (Answer: `systemctl is-enabled <service>`).
2. **What is Virtual Memory and Swap space in Linux?**
   - *Answer*: Swap is a space on the physical disk (partition or file) used by the kernel when physical RAM becomes full. Inactive memory pages are written to Swap to free up RAM.
   - *Follow-up*: Why do SREs disable Swap on Kubernetes nodes? (Answer: To guarantee performance consistency; if container memory swaps to disk, latency spikes).
3. **Explain SUID, SGID, and the Sticky Bit.**
   - *Answer*: 
     - **SUID (Set Owner User ID)**: Process runs with the permissions of the file owner (e.g., `passwd` run by user runs as root).
     - **SGID (Set Group ID)**: Files created in the directory inherit the directory's group ownership.
     - **Sticky Bit**: Prevents users from deleting or renaming files in a directory unless they own the file (e.g., `/tmp`).
   - *Follow-up*: How do you set the sticky bit using octal permissions? (Answer: `chmod +t` or prepending `1`, like `1777`).
4. **What is the `/proc` directory?**
   - *Answer*: It is a virtual pseudo-filesystem created on-the-fly in RAM by the kernel. It contains files exposing real-time kernel configurations, hardware statuses, and process runtime info.
   - *Follow-up*: How do you check process limits using `/proc`? (Answer: `cat /proc/<PID>/limits`).
5. **What is the difference between a Zombie process and an Orphan process?**
   - *Answer*:
     - **Zombie**: A completed process whose parent has not yet read its exit status via the `wait()` syscall. It occupies an entry in the system PID allocation table.
     - **Orphan**: A running process whose parent has terminated. The kernel automatically re-parents orphans to `systemd` (PID 1) so they can be cleaned up.
   - *Follow-up*: Can you kill a zombie process using `kill -9`? (Answer: No, it is already dead. You must kill its parent process).
6. **What is the crontab format?**
   - *Answer*: `* * * * * command` representing: `Minute Hour Day-of-Month Month Day-of-Week`.
   - *Follow-up*: How do you run a task every 5 minutes? (Answer: `*/5 * * * *`).
7. **How do you create and extract a tar.gz compressed archive?**
   - *Answer*:
     - Create: `tar -czvf archive.tar.gz /path/to/folder`
     - Extract: `tar -xzvf archive.tar.gz`
   - *Follow-up*: What do the flags `c`, `x`, `z` mean? (Answer: `c` create, `x` extract, `z` gzip compression).
8. **What does the command `sed -i 's/prod/dev/g' config.json` do?**
   - *Answer*: It performs a global (`g`), in-place (`-i`) search and replace, changing all occurrences of the string "prod" to "dev" inside `config.json`.
   - *Follow-up*: How do you search and print matching lines without altering the file? (Answer: `grep` or `sed -n '/pattern/p'`).
9. **Explain the difference between System Load Average and CPU Utilization.**
   - *Answer*: CPU utilization measures the percentage of CPU clock cycles currently busy. Load average measures the average number of active processes in the run queue (either running or waiting for CPU/disk IO) over time.
   - *Follow-up*: Can a system have 10% CPU utilization but a load average of 10? (Answer: Yes, if processes are blocked waiting for slow disk I/O operations).
10. **How do you filter journalctl logs by time window?**
    - *Answer*: `journalctl --since "2 hours ago"` or `journalctl --since "2026-06-24 12:00:00" --until "2026-06-24 13:00:00"`.
    - *Follow-up*: What flag makes logs follow live? (Answer: `journalctl -f`).

---

### Advanced Questions (10)

1. **What is a CPU Context Switch?**
   - *Answer*: The process of storing the CPU state of a running process (registers, stack pointers) and loading the state of another process from the kernel scheduler. Frequent context switching causes CPU cache misses, degrading performance.
   - *Follow-up*: What tool measures context switches? (Answer: `vmstat 1` or `pidstat -w`).
2. **What is the Linux Page Cache?**
   - *Answer*: A kernel feature that caches copies of filesystem blocks in physical RAM to speed up read and write operations. The kernel automatically allocates free RAM for Page Cache and releases it if apps request memory.
   - *Follow-up*: How do you clear the page cache manually? (Answer: `echo 3 > /proc/sys/vm/drop_caches`).
3. **What is the difference between epoll and select system calls?**
   - *Answer*: Both monitor file descriptors for I/O events. `select` scans the entire list of descriptors linearly, which degrades in performance as descriptor counts grow. `epoll` registration uses an event-based callback model, remaining constant ($O(1)$) complexity regardless of descriptors size.
   - *Follow-up*: Which one does Nginx use? (Answer: `epoll` on Linux, which is why it handles millions of sockets).
4. **How does OOM score calculation work?**
   - *Answer*: The kernel assigns an `oom_score` (between 0 and 1000) to every process based on the percentage of memory consumed. SREs can adjust this score manually using `oom_score_adj` in the process path to protect critical daemons like sshd or database engines from being killed first.
   - *Follow-up*: What is the default `oom_score_adj` folder? (Answer: `/proc/<PID>/oom_score_adj`).
5. **How does the system resolve a hostname dynamically?**
   - *Answer*: It reads the `/etc/nsswitch.conf` file, which defines resolution order. By default, it checks `/etc/hosts` first, and if not found, queries the DNS name servers listed inside `/etc/resolv.conf`.
   - *Follow-up*: What daemon manages local DNS caching in modern distributions? (Answer: `systemd-resolved`).
6. **Explain the difference between Hard Limits and Soft Limits in ulimits.**
   - *Answer*: Soft limits are user-configurable limits up to the hard limit threshold. Hard limits can only be increased by the root user and represent the absolute maximum resource usage cap allowed for the session.
   - *Follow-up*: What command changes resource limits temporarily? (Answer: `ulimit -S` for soft, `ulimit -H` for hard).
7. **What is the difference between Ext4 and XFS filesystems?**
   - *Answer*: Ext4 is the default filesystem for many distributions, performing well on small-to-medium files. XFS is designed for large enterprise workloads; it supports parallel metadata allocation and scales to exabytes of storage.
   - *Follow-up*: Which one supports dynamic filesystem shrinking? (Answer: Ext4 supports shrinking; XFS can only be expanded).
8. **What are Linux Cgroups v1 and Cgroups v2?**
   - *Answer*: Cgroups v1 exposes separate resource hierarchies (CPU, memory, disk I/O) independently, causing complex structures in containers. Cgroups v2 unifies resource management into a single control tree, allowing cleaner throttling.
   - *Follow-up*: Does modern Kubernetes support Cgroups v2? (Answer: Yes, starting with version 1.25 it is fully supported).
9. **What is a PAM (Pluggable Authentication Module)?**
   - *Answer*: A framework that decouples application authentication from the underlying OS mechanisms, allowing administrators to attach authentication policies (like 2FA, password complexity rules, LDAP) to sshd or local logins without rebuilding binaries.
   - *Follow-up*: Where are PAM configurations stored? (Answer: `/etc/pam.d/`).
10. **Explain how the kernel executes a program when a user types `./binary` in the shell.**
    - *Answer*: The shell calls `fork()` to create a child process, then calls `execve()`. The kernel reads the file, parses the ELF header or shebang, loads the executable segments and dynamic linker into memory, sets up the stack/registers, and starts CPU thread execution at the entry point address.

---

### Scenario-Based Questions (10)

1. **A process has been deleted from the disk, but `df -h` still shows the disk partition as 100% full. Why, and how do you resolve it?**
   - *Answer*: The file was unlinked, but a running process still holds an open file descriptor pointing to it. The kernel cannot reclaim the disk blocks until the file descriptor is closed.
   - *Fix*: Run `lsof +L1` to find open file descriptors. Restart the corresponding daemon process to release the handle, reclaiming disk blocks immediately.
2. **Nginx throws a `403 Forbidden` error when trying to access static files in `/var/www/static`. Files permissions are set to `755`. What is the cause?**
   - *Answer*: Standard Linux path resolution requires traverse permission (`x`) on all parent directories of the file. If `/var/www/` or `/var/` is set to `700`, Nginx cannot traverse the path even if the final files have `755` permissions.
   - *Fix*: Run `chmod +x` on the parent directories `/var/` and `/var/www/`.
3. **An EC2 instance is experiencing high network latency. How do you analyze packet routes to locate the latency hop?**
   - *Answer*: Run `mtr -r <destination>` or `traceroute`. MTR sends packets continually, tracking packet loss percentages and latency metrics across all hops in the network chain.
4. **A cron job script runs fine when executed manually, but fails when triggered by the system cron daemon. Why?**
   - *Answer*: The cron daemon executes tasks in a minimal shell environment with a basic `PATH` variable (often just `/usr/bin:/bin`). It lacks your personal `.bashrc` aliases and shell paths.
   - *Fix*: Define absolute paths for all commands inside the script (e.g. use `/usr/local/bin/aws` instead of just `aws`) and declare the `PATH` variables explicitly at the top of the script.
5. **You run a script and get `bash: fork: retry: Resource temporarily unavailable`. What is the issue?**
   - *Answer*: The system has hit the maximum user process limit (`nproc`). This is often caused by a process spawning threads infinitely (fork bomb).
   - *Fix*: Run `ulimit -u` to see nproc limits. Kill thread-heavy processes to restore shell access.
6. **You cannot SSH into a remote VM. The error is `Connection refused`. How do you troubleshoot?**
   - *Answer*:
     1. Check if the SSH daemon is running: `sudo systemctl status sshd` on a console or Bastion.
     2. Check if a local host firewall (iptables or ufw) is blocking port 22: `sudo ufw status`.
     3. Check if cloud Security Groups block port 22.
7. **A system is sluggish and `top` shows CPU usage is low but `iowait` is high. What does this mean?**
   - *Answer*: The CPU is mostly idle because it is blocked waiting for read/write requests to complete on physical disk interfaces or network storage (like EBS).
   - *Fix*: Run `iostat -xz 1` to find the bottlenecked device. Optimize database queries to run in-memory, or upgrade EBS volumes to gp3 with higher provisioned IOPS.
8. **An application directory contains thousands of files, and you need to delete all files older than 30 days. How do you do this safely?**
   - *Answer*: Avoid using `rm -rf *` because if the file count is too large, the shell returns `Argument list too long`. Use `find` with the `-delete` action:
     `find /path/to/dir -type f -mtime +30 -delete`
9. **You run `ls` in a directory and get `No space left on device`, but `df -h` shows only 40% disk capacity used. What is the cause?**
   - *Answer*: The partition has run out of **Inodes**. Since every file requires an inode metadata block, creating millions of tiny files consumes all allocated inodes, even if physical disk capacity remains high.
   - *Fix*: Run `df -i` to check inode capacity. Locate and delete directories containing millions of tiny session files or caches.
10. **A system service crashes immediately with `Address already in use`. How do you clear the port?**
    - *Answer*: Locate the process holding the port: `sudo ss -tulpn | grep :<port>`. Kill the process using its PID: `sudo kill -9 <PID>`.

---

### Real Production Questions (10)

1. **How do you configure a process to start automatically if the server rebooted?**
   - *Answer*: Write a systemd service unit file, place it in `/etc/systemd/system/`, and run `sudo systemctl enable <service-name>`.
2. **What tool do you use to trace system calls executed by a running program?**
   - *Answer*: `strace -p <PID>` or `strace -c <command>` to print a summary of all executed syscalls.
3. **Where are the core system log files stored in Linux?**
   - *Answer*: Inside `/var/log/`. The kernel rings are logged in `/var/log/kern.log`, authentication/logins in `/var/log/auth.log`, and system daemons in `/var/log/syslog` (on Debian/Ubuntu).
4. **How do you verify if a server is listening on port 443 over the network?**
   - *Answer*: Use `nc -zv <IP> 443` or `telnet <IP> 443`.
5. **How do you secure a shared directory so developers can edit files, but cannot delete each other's files?**
   - *Answer*: Add the users to a common group, set group write permissions on the directory, and enable the **Sticky Bit** on the directory:
     `chmod +t /var/www/shared`
6. **How do you monitor disk I/O metrics in real-time?**
   - *Answer*: Use `iostat -xz 1` or `iotop`.
7. **What is a fork bomb, and how do you prevent it?**
   - *Answer*: A fork bomb is a denial-of-service attack where a process continually duplicates itself, consuming all process IDs. You prevent it by setting limit rules inside `/etc/security/limits.conf` (`maxlogins` and `nproc` limits).
8. **What does the command `tail -f /var/log/syslog` do?**
   - *Answer*: It follows (streams) the end of the system log file in real-time, showing new logs as they are written.
9. **How do you change the timezone of a Linux server dynamically?**
   - *Answer*: Use `timedatectl set-timezone UTC` or create a symlink from `/usr/share/zoneinfo/` to `/etc/localtime`.
10. **What is the purpose of the `/etc/resolv.conf` file?**
    - *Answer*: It defines the DNS resolver nameservers (IP addresses) that the OS queries to resolve hostnames.

---

## 10. Real-World Scenarios

### 1. Disk Partition 100% Full
1. Locate the full mount partition: `df -h`
2. Change directory to root and locate large folders:
   `sudo du -xh --max-depth=1 / | sort -rh | head -n 10`
3. If logs are the issue, prune or compress log files:
   `sudo find /var/log/ -type f -name "*.log" -exec truncate -s 0 {} +`
4. Never delete open files directly; use `truncate` to empty them instead.

### 2. High CPU I/O Wait Bottleneck
1. Check CPU metrics: `top` (verify `wa` percentage is high).
2. Read system disk statistics: `iostat -xz 1 5`.
3. Locate processes executing heavy read/write operations: `iotop -o`.
4. Review active application queries and index database columns.

### 3. Deleted Files Still Occupying Disk Space
1. Search for deleted files held by open processes: `sudo lsof +L1` or `sudo lsof | grep -i delete`
2. Identify the process ID holding the handles.
3. Restart the process cleanly: `sudo systemctl restart <service>`.

*(For the complete scenario playbooks, check the project scripts).*

---

## 11. Mini Projects

### SRE Project: Log Aggregator and Cleanup Script
Create an automated script `/usr/local/bin/log_cleaner.sh` that checks directory space, compress logs, and keeps directory storage under 80% limits:

```bash
#!/bin/bash
# log_cleaner.sh - DevOps Log Pruning Script

TARGET_DIR="/var/log"
MAX_PERCENT=80
CURRENT_PERCENT=$(df -h "$TARGET_DIR" | awk 'NR==2 {print $5}' | cut -d% -f1)

echo "Starting log cleanup. Current Disk Utilization: ${CURRENT_PERCENT}%"

if [ "$CURRENT_PERCENT" -gt "$MAX_PERCENT" ]; then
    echo "Disk space exceeded limit ($MAX_PERCENT%). Cleaning files..."
    
    # 1. Compress raw logs older than 7 days
    find "$TARGET_DIR" -type f -name "*.log" -mtime +7 -exec gzip {} \;
    
    # 2. Delete logs older than 30 days
    find "$TARGET_DIR" -type f -name "*.gz" -mtime +30 -delete
    
    # 3. Truncate active large logs safely
    find "$TARGET_DIR" -type f -name "*.log" -size +100M -exec truncate -s 0 {} \;
    
    echo "Cleanup finished. New Disk Space: $(df -h $TARGET_DIR | awk 'NR==2 {print $5}')"
else
    echo "Disk space is healthy. No actions taken."
fi
```
Make it executable and cron schedule:
`sudo chmod +x /usr/local/bin/log_cleaner.sh`
Add to `/etc/crontab` to run daily:
`0 2 * * * root /usr/local/bin/log_cleaner.sh`

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `grep -i "error" logfile.txt`: Case-insensitive text query.
* `netstat -plnt` or `ss -tulpn`: Check listening ports.
* `chown user:group filename`: Update ownership.
* `chmod 400 key.pem`: Set secure read-only permission for file owner (common for SSH keys).

---

## 13. Documentation & Resources

* [Linux System Administrator Guide](https://tldp.org/LDP/sag/html/)
* Recommended Book: *The Practice of System and Network Administration* by Thomas A. Limoncelli.
* Youtube: *Linux Administration Course* by FreeCodeCamp.

---

## 14. Interviewer Mindset
* **Why they ask**: To ensure you understand systems internals and can debug incidents under pressure rather than just typing automation scripts blindly.
* **Red Flags**: Running commands blindly as root without checking consequences, using `kill -9` as a first option, or not knowing how to check log files during a system crash.

---

## 15. Resume Perspective
* **ATS Keywords**: Linux, Bash Scripting, Systemd Services, Kernel Performance Tuning, Sysctl, Ulimits, Process Management.
* **Resume Bullet Points**:
  - *"Hardened remote Linux VMs by implementing SSH key authorization and integrating fail2ban security, reducing brute-force logs by 99%."*
  - *"Wrote an automated cron utility script that monitors disk logs consumption and safely truncates files, eliminating disk-full system outages."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic command navigation (`cd`, `ls`, `grep`), basic file editing (`nano`/`vim`), understanding file permissions.
* **Junior DevOps (1 Year)**: Authoring systemd services, writing custom bash triage scripts, troubleshooting connection sockets, and configuring open file limits.

---

## 17. Final Assessment

### 5 Sample MCQs
1. **Which system call is used to create a new process child branch?**
   - A) execve
   - B) fork
   - C) write
   - D) read
   - *Answer*: B (fork)
2. **What virtual directory exposes memory process information in real-time?**
   - A) /etc
   - B) /var
   - C) /proc
   - D) /sys
   - *Answer*: C (/proc)

### 1 Practical Assignment
* **Task**: Write a bash script that loops through a list of running services (e.g. `nginx`, `ssh`), checks if they are active using `systemctl`, and if any service is down, attempts to restart it and appends the action to a log file `/var/log/service_healer.log`.
