# 🐧 Module 01: Linux Administration (1-Year Mastery)

---

## 1. Concept Explanation
Linux is an open-source, Unix-like operating system kernel. Operating systems utilizing the Linux kernel (distros like Ubuntu, RHEL, CentOS, Debian, Alpine) power virtual servers, container runners, and firewalls in production. It is secure, lightweight, and supports heavy automation.

---

## 2. Architecture
The Linux architecture isolates users from hardware via the kernel and system calls:

```
+-------------------------------------------------+
|               User Space / Shell                |
|             (Bash, CLI Applications)            |
+-------------------------------------------------+
|                  System Calls                   |
|           (fork, execve, read, write)           |
+-------------------------------------------------+
|                  Kernel Space                   |
|      - CPU Scheduler      - Memory Manager      |
|      - Virtual File Sys   - Device Drivers      |
+-------------------------------------------------+
|                    Hardware                     |
|              (CPU, RAM, Disk, NIC)              |
+-------------------------------------------------+
```

### The Boot Process Pipeline
```
[BIOS/UEFI] ---> [GRUB Bootloader] ---> [Kernel Initialization] ---> [systemd (PID 1)]
```

---

## 3. Hands-on Practical
### Key Commands & Logs
```bash
df -h                        # Check storage partitions and sizes
du -sh /var/log/             # Check size of specific directory
free -m                      # Display free/used memory in Megabytes
sudo ss -tulpn               # Show active ports and listening PIDs
journalctl -u docker -f      # Trace Docker service log journal
```

### SUID, SGID, and Sticky Bit
* **SUID (Set User ID - `chmod u+s`):** Executable runs with the permissions of the file owner (e.g. `/usr/bin/passwd`).
* **SGID (Set Group ID - `chmod g+s`):** Files created in the folder inherit the group of the parent directory.
* **Sticky Bit (`chmod +t`):** Only the file owner or root can delete files inside the folder (e.g., `/tmp`).

---

## 4. Production Scenario
### Incident: "Server disk is 100% full, but running `du` does not show large files."
* **Cause:** A running process is writing to a deleted file. If a file is deleted (`rm`), but a process holds its file descriptor open, the kernel does not release the storage.
* **Resolution:**
  1. Find deleted open files: `sudo lsof +L1`
  2. Locate the process PID.
  3. Restart the process to release the file handle: `sudo systemctl restart <service_name>`, or truncate the active file path.

---

## 5. Interview Preparation
### Q1: Explain the Linux Boot Process.
* BIOS/UEFI initializes hardware -> GRUB loads kernel and `initrd` -> Kernel initializes drivers and mounts root filesystem -> Kernel executes `/sbin/init` (systemd, PID 1) -> systemd loads targets.

### Q2: What is the load average and how do you read it?
* Loaded in `uptime` or `top`, it represents the average number of processes in runnable (CPU using) or uninterruptible (I/O waiting) states over 1, 5, and 15 minutes. If load average > core count, CPU is saturated.

---

## 6. Resume Preparation
* **Resume Point:** "Automated server volume expansion and volume group configs using Logical Volume Manager (LVM) on Ubuntu instances, preventing disk saturation outages."
* **Project Idea:** Bash script monitoring file changes inside `/etc` via `inotify-tools` and logging unauthorized config updates.

---

## 7. Common Mistakes
* **Setting 777 permissions:** Setting global read-write-execute permissions is insecure. Use specific permissions (e.g., `644` for files, `755` for directories).
* **Using `kill -9` immediately:** SIGKILL stops the process instantly, potentially causing database locks or data corruption. Always attempt SIGTERM (`kill -15`) first.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Monitor CPU load, RAM usage, storage limits, and disk I/O metrics using Prometheus Node Exporter.
* **Security:** Disable root password SSH login (`PermitRootLogin no` in `/etc/ssh/sshd_config`). Use SSH key authentication.
* **Scalability & HA:** Deploy stateless configurations to allow scaling up instances without losing application states.

---

## 9. Mini Project: Automated Log Rotation
Create `log_rotator.sh` to archive log files:
```bash
#!/bin/bash
LOG_FILE="/var/log/nginx/access.log"
BACKUP_DIR="/var/log/nginx/backups"
mkdir -p "$BACKUP_DIR"

if [ -f "$LOG_FILE" ]; then
    mv "$LOG_FILE" "$BACKUP_DIR/access_$(date +%F_%T).log"
    systemctl reload nginx
    gzip "$BACKUP_DIR"/*.log
fi
```

---

## 10. Cheat Sheet
* `systemctl status <service>`: Check daemon execution.
* `journalctl -xe`: View startup error logs.
* `lsof -i :80`: Check what process binds to port 80.
