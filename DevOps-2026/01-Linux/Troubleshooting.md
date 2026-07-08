# 🐞 Linux Troubleshooting Runbook

This document describes common Linux errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Disk Space Exhaustion ("No space left on device")

### Why the error occurs
The partition filesystem has filled up (100% capacity), preventing any new file writing, logging, or temp file creation. Services like databases or web proxies will crash.

### How to identify it
Check space utilization across all mount paths:
```bash
df -h
```
Output showing `100%` on `/dev/sda1` confirmed.
Locate top 10 largest folders/files under `/var`:
```bash
sudo du -ah /var | sort -hr | head -n 10
```

### How to resolve it
1. Safely truncate large active log files without breaking active process write handles:
   ```bash
   sudo cat /dev/null > /var/log/nginx/access.log
   ```
2. Clean package manager caches:
   ```bash
   sudo apt-get clean # Ubuntu/Debian
   sudo dnf clean all # CentOS/RHEL
   ```
3. Prune temporary logs or old files:
   ```bash
   sudo find /tmp -type f -mtime +7 -delete
   ```

---

## 2. Inode Exhaustion ("No space left on device")

### Why the error occurs
Although `df -h` shows gigabytes of free disk space, the filesystem has exhausted its allocated metadata structures (inodes). You cannot create new files, folders, or links.

### How to identify it
Check inode utilization across partitions:
```bash
df -i
```
Observe `IUse%` at `100%`.
Locate directories containing millions of tiny files:
```bash
sudo find / -xdev -type d -size +100k
```

### How to resolve it
1. Delete old session directories or temporary cache files (e.g. php session files):
   ```bash
   find /var/lib/php/sessions -type f -cmin +1440 -delete
   ```
2. Reconfigure storage partitions with higher inode ratios if using Ext4 filesystems, or migrate to XFS (which allocates inodes dynamically).

---

## 3. Port Conflict ("Address already in use")

### Why the error occurs
A service tries to bind to a local TCP/UDP port (like Nginx on port 80), but another running process has already bound to that port.

### How to identify it
Nginx start returns an exit code. Read logs:
```bash
sudo journalctl -u nginx -n 20 --no-pager
```
Find socket binding error. Check port:
```bash
sudo ss -tulpn | grep :80
```
*Locate process name and PID.*

### How to resolve it
1. Stop or kill the conflicting service:
   ```bash
   sudo kill -15 <PID>
   ```
2. If the service must run parallel, modify port settings in the configuration files (e.g. changing port 80 to 8080 in `/etc/nginx/nginx.conf`).

---

## 4. Permission Denied (Executing Scripts)

### Why the error occurs
A user tries to run a script, but the file lacks execution bits (`x`), or the user has no read privileges.

### How to identify it
Running `./deploy.sh` outputs `bash: ./deploy.sh: Permission denied`. Check permissions:
```bash
ls -lh deploy.sh
```

### How to resolve it
1. Add execute permissions:
   ```bash
   chmod +x deploy.sh
   ```
2. Verify file owner and group matching:
   ```bash
   chown ubuntu:ubuntu deploy.sh
   ```
