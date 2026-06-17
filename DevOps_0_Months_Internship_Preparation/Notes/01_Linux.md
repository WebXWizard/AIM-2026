# 🐧 Module 01: Linux & Shell Scripting

---

## 1. What is it?
Linux is an open-source, Unix-like operating system kernel created by Linus Torvalds in 1991. Operating systems built on top of the Linux kernel are called **Linux Distributions (Distros)** (e.g., Ubuntu, Debian, Red Hat Enterprise Linux (RHEL), CentOS, Alpine). Linux runs the cloud, hosting containers, databases, and microservices.

```
+---------------------------------------------+
|                User / Shell                 |
|          (Bash, Zsh, sh, Python CLI)        |
+---------------------------------------------+
|               System Calls                  |
|          (fork, execve, open, read)         |
+---------------------------------------------+
|                  Kernel                     |
|    (Memory, CPU Scheduling, Devices, VFS)   |
+---------------------------------------------+
|                 Hardware                    |
|             (CPU, RAM, Disk, NIC)           |
+---------------------------------------------+
```

---

## 2. Why is it used?
* **Stability:** Linux systems can run for years without crashing or requiring reboots.
* **Performance:** Headless (no GUI) execution saves enormous hardware overhead.
* **Customizability:** The open-source nature allows compiling custom minimal kernels for target appliances.
* **Robust Security:** Built around multi-user permissions, namespaces, cgroups, and firewalls.
* **Scriptability:** Native shell engines make it perfect for infrastructure automation.

---

## 3. Real-world Examples
* **Nginx Hosting:** Running an Nginx reverse proxy server serving millions of concurrent web requests on Ubuntu Server.
* **Microservices in Containers:** Packaging a Java API in a 5MB Alpine Linux image to optimize Kubernetes node scheduling.
* **Log Rotation:** A background system daemon (`logrotate`) automatically archiving and compressing logs at 2:00 AM daily.

---

## 4. Important Commands
| Command | Class | Description | Example |
| :--- | :--- | :--- | :--- |
| `ls -la` | File Operations | List all files including hidden ones with metadata | `ls -la /etc/` |
| `chmod` | Permissions | Modify file read, write, and execute bits | `chmod 644 app.py` |
| `chown` | Permissions | Change owner and group settings | `chown -R www-data:www-data /var/www` |
| `ps aux` | Process Management | List all active processes running on the host OS | `ps aux | grep java` |
| `top` / `htop` | Monitoring | Interactive task monitoring and CPU/Memory stats | `htop` |
| `df -h` | Storage | Show disk partition sizes and free percentages | `df -h` |
| `du -sh` | Storage | Summarize total size of specified folder | `du -sh /var/lib/docker` |
| `grep` | Text Processing | Search files for lines matching a pattern | `grep -i "exception" error.log` |
| `find` | Search | Find files matching criteria (name, size, modification) | `find / -name "*.conf"` |
| `systemctl` | Services | Manage systemd services (start, stop, status) | `systemctl enable --now docker` |
| `journalctl` | Logging | View systemd journal logs | `journalctl -u nginx.service -f` |

---

## 5. Interview Questions
### Q1: Explain the Linux directory structure. What is `/etc`, `/var`, and `/opt`?
* **`/etc`**: Stores system-wide configuration files (e.g., `/etc/nginx/nginx.conf`, `/etc/hosts`).
* **`/var`**: Holds variable files whose size changes dynamically, like logs (`/var/log`) and cache directories.
* **`/opt`**: Reserved for optional third-party software packages installed manually (e.g., `/opt/jenkins`).

### Q2: What is the difference between a Process and a Thread?
* **Process**: An independent executing program instance containing its own memory space, file descriptors, and security context. Created using the `fork()` system call.
* **Thread**: A lightweight subset of a process sharing the same parent process's memory space and resources, enabling parallel execution paths within the same application.

### Q3: What is the load average in Linux?
* Loaded in `top` or `uptime`, it represents the average system load over 1, 5, and 15 minutes. It reflects the number of processes in a runnable state (using CPU) or uninterruptible state (waiting for Disk I/O). On a 4-core CPU, a load average of 4.00 means CPU is 100% utilized.

---

## 6. Hands-on Lab: Process Management & Scripting
1. Launch a sleep process in the background:
   ```bash
   sleep 300 &
   ```
2. Find the Process ID (PID) of the background job:
   ```bash
   ps aux | grep "sleep"
   # Note the PID, e.g., 12345
   ```
3. Suspend or kill the process:
   ```bash
   kill -15 12345   # Graceful termination (SIGTERM)
   # If it hangs:
   kill -9 12345    # Force kill (SIGKILL)
   ```

---

## 7. Common Mistakes
* **Executing recursive deletes blindly (`rm -rf /`):** Always check target environment variables. Never run `rm -rf $DIR/*` without verifying `$DIR` is not empty or unset!
* **Setting `chmod 777`:** Giving global read/write/execute permissions to resolve file access issues. This creates severe security holes. Find the exact user/group context and use appropriate targets (like `755` or `644`).

---

## 8. Troubleshooting: Process CPU Spike
If your system is running slowly due to a process CPU spike:
1. Use `top` or `htop` to identify the offending PID consuming the highest CPU percentage.
2. Inspect what files that process has open:
   ```bash
   lsof -p <PID>
   ```
3. Check the process parent-child tree:
   ```bash
   pstree -p <PID>
   ```
4. Gracefully restart the service using `systemctl restart <service_name>`.

---

## 9. Mini Project: Log Rotation and Archiver
Save the script below as `archive_logs.sh` to zip logs older than 7 days and delete original logs to save space:

```bash
#!/bin/bash
LOG_DIR="/var/log/myapp"
ARCHIVE_DIR="/var/log/myapp/archive"
mkdir -p "$ARCHIVE_DIR"

echo "Starting Log Archival at $(date)..."
# Find logs ending in .log older than 7 days, zip them to the archive folder, and delete originals
find "$LOG_DIR" -maxdepth 1 -name "*.log" -mtime +7 -exec gzip -c {} > "$ARCHIVE_DIR/$(basename {}).gz" \; -exec rm -f {} \;

echo "Log Archival Complete."
```
Add to user crontab using `crontab -e` to run daily at midnight:
```text
0 0 * * * /bin/bash /opt/scripts/archive_logs.sh
```

---

## 10. Resume Points
* "Automated Linux system log cleanups and health monitoring using custom Bash cron jobs, reducing manual administrative overhead by 20%."
* "Configured multi-user permission systems, group permissions, and service systemd daemon configurations to secure microservices."
