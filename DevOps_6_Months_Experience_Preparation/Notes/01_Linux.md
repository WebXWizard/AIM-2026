# 🐧 Module 01: Linux Fundamentals & Administration

---

## 1. Concept
Linux is a robust, open-source, Unix-like operating system kernel. A Linux distribution (distro) combines the Linux kernel with shell interfaces, package managers, and system utilities. As a DevOps Engineer, Linux is the operating system environment where your software, servers, firewalls, and containers reside.

---

## 2. Why Companies Use It
* **Resource Efficiency:** Headless servers (without a graphical interface) run with minimal overhead, maximizing compute capacity.
* **Security:** Strong multi-user execution models, fine-grained access controls, and file-level permissions.
* **Stability:** Features advanced process management, preventing single-process crashes from freezing the kernel.
* **Automation Ready:** Designed around command-line configurations and standard shell scripting languages (Bash, sh).

---

## 3. Real-world Examples
* **API Web Services Hosting:** Running backend container engines (like Docker) on virtual servers running Ubuntu or RedHat in AWS.
* **Server Maintenance Jobs:** Scheduling a system task using `cron` to clean up logs or back up files at low-traffic times.

---

## 4. Important Commands & Logs
| Command/File | Purpose | Example |
| :--- | :--- | :--- |
| `top` / `htop` | Interactive resource & process monitor | `htop` |
| `ps aux` | List all running processes with PIDs | `ps aux | grep nginx` |
| `kill -9 <PID>` | Force terminate a stuck process (SIGKILL) | `kill -9 1234` |
| `systemctl` | Manage systemd services | `systemctl restart docker` |
| `journalctl` | Query systemd logs | `journalctl -u nginx.service -n 50` |
| `df -h` | View disk space usage per partition | `df -h` |
| `du -sh` | Show size of a specific folder | `du -sh /var/log/` |
| `free -m` | Show memory usage in Megabytes | `free -m` |
| `netstat -tulpn` | Show active connections and listening ports | `sudo netstat -tulpn` |
| `ss -tulpn` | Faster socket statistics utility | `sudo ss -tulpn` |
| `/var/log/syslog` | Global Ubuntu system activity log file | `tail -f /var/log/syslog` |
| `/var/log/secure` | Authentication & security logs (CentOS/RHEL) | `grep "Failed" /var/log/secure` |

---

## 5. Common Interview Questions
### Q1: Explain the Linux Boot Process.
1. **BIOS/UEFI:** Performs POST (Power-On Self-Test) and reads the bootloader from the MBR (Master Boot Record) or EFI partition.
2. **GRUB (Bootloader):** Displays the boot menu, loads the selected Linux kernel image (`vmlinuz`) and the initial RAM disk (`initrd`) into memory.
3. **Kernel Initialization:** Initializes hardware components and mounts the root filesystem read-only.
4. **systemd (PID 1):** The root process initialized by the kernel. It mounts filesystems, starts daemons, and loads default targets (e.g. multi-user target).

### Q2: Difference between a Soft Link and a Hard Link?
* **Soft Link (Symlink):** A pointer shortcut file containing the path name of another target file. If the original file is deleted, the symlink breaks (pointing to nothing). Can cross filesystems and directories.
* **Hard Link:** A direct link sharing the same inode (data pointer) as the original file. If the original file is deleted, the file data remains accessible via the hard link. Cannot cross filesystems or point to directories.

### Q3: What is an Inode?
* An inode (index node) is a data structure on a filesystem that stores metadata about a file (size, owner, permissions, file type, creation date) and block locations of the actual file data. It does *not* store the file name, which is kept in directory mappings.

### Q4: Difference between `kill` (SIGTERM) and `kill -9` (SIGKILL)?
* `kill <PID>` sends **SIGTERM (Signal 15)**, requesting the process to terminate. This allows the application to release sockets, write logs, finish database queries, and exit cleanly.
* `kill -9 <PID>` sends **SIGKILL (Signal 9)**, which goes directly to the kernel to force-stop the process instantly. The process cannot catch or ignore this signal, which can lead to data corruption or orphaned sub-processes.

---

## 6. Scenario-based Questions
### Scenario 1: A server's CPU suddenly reached 100%. How will you troubleshoot?
1. **Identify resource hog:** Run `top` or `htop`, press `P` to sort processes by CPU utilization. Note the offending PID.
2. **Examine process behavior:** Run `lsof -p <PID>` to see what files the process is writing or accessing.
3. **Trace execution calls:** Run `strace -p <PID>` to inspect running system calls.
4. **Inspect related logs:** Check application log files (e.g., `/var/log/nginx/error.log`) or `journalctl -u <service>` to check for database connection timeouts or recursive loops.
5. **Mitigation:** Gracefully restart the service using `systemctl restart <service>`. If hung and non-responsive, terminate it using `kill -9 <PID>`.

### Scenario 2: Disk space is 100% full. What steps will you take?
1. **Find mounted partition:** Run `df -h` to see which mount point is full (e.g. `/` or `/var`).
2. **Find space hogs:** Search folders sorting by size: `du -sh /var/* | sort -h`.
3. **Identify deleted open files:** Run `lsof +L1` (shows files with 0 link count still held open by running processes).
4. **Truncate active files:** Do not run `rm` on a log file held open by a process (the OS won't free the space). Truncate instead: `> /var/log/app/output.log`.
5. **Run system cleanup:** Clean package caches (`apt-get clean` or `yum clean all`) and rotate old files.

---

## 7. Troubleshooting Steps
1. **Identify the Symptom:** Is the server unresponsive (network timeout), slow (high load), or failing commands (out of storage)?
2. **Check Health Stats:** Run basic triage commands (`uptime`, `free -m`, `df -h`, `htop`).
3. **Trace Logs:** Review system activities: `tail -n 100 /var/log/syslog` or `journalctl -xe`.
4. **Check Port Connectivity:** Use `ss -tulpn` to verify the application process is running and listening.

---

## 8. Hands-on Project: Automated Server Administration
Save the script as `admin_tasks.sh`:
```bash
#!/bin/bash
# System monitoring and administrative cleanup script

REPORT_FILE="/var/log/system_report.log"
CPU_LIMIT=80
DISK_LIMIT=90

echo "=== System Check: $(date) ===" >> "$REPORT_FILE"

# 1. Check Disk Usage
DISK_USE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USE" -gt "$DISK_LIMIT" ]; then
    echo "[ALERT] Disk space critical: ${DISK_USE}%" >> "$REPORT_FILE"
    # Execute cleanup
    echo "Running package cleanup..." >> "$REPORT_FILE"
    apt-get clean -y
fi

# 2. Check Memory Usage
MEM_FREE=$(free -m | awk 'NR==2 {print $4}')
echo "Free Memory: ${MEM_FREE}MB" >> "$REPORT_FILE"

# 3. Check CPU Load
CPU_LOAD=$(uptime | awk -F'load average:' '{ print $2 }' | cut -d, -f1 | sed 's/ //')
echo "CPU Load (1m): $CPU_LOAD" >> "$REPORT_FILE"
```
*Run daily: Add to root crontab `0 6 * * * /bin/bash /opt/scripts/admin_tasks.sh`*

---

## 9. Resume Points
* "Automated Linux system log cleanups and health monitoring using custom Bash cron jobs, reducing manual administrative overhead by 20%."
* "Configured multi-user permission systems, group permissions, and service systemd daemon configurations to secure microservices."

---

## 10. Common Mistakes
* **Running Commands as Root blindly (`sudo`):** Can accidentally corrupt system configurations. Use dedicated application system users (e.g. `nginx`, `jenkins`).
* **Deleting open log files:** Deleting files while application file handles are active will not reclaim storage. Always truncate the file (`> filename`).
