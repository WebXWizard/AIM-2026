# 💻 Chapter 1 Projects: Server Health Monitoring & Auto-Backups

This document details a mini project (Automated Server Health Monitor) and an assignment (System Backup & Retention).

---

## 🚀 Mini Project: Automated Server Health Monitor

### Objective
Create a portable shell script `system_health.sh` that evaluates server metrics (CPU utilization, Memory usage, Disk utilization, and Active listen ports) and logs warnings if resource usage exceeds 85%.

### Script Code (`system_health.sh`)
Save this file as `/usr/local/bin/system_health.sh`:

```bash
#!/bin/bash
# ==============================================================================
# Script: system_health.sh
# Description: Gathers system resources metrics and alerts if thresholds are breached.
# ==============================================================================

set -euo pipefail # Strict error-handling

# Threshold Limits
CPU_THRESHOLD=85
MEM_THRESHOLD=85
DISK_THRESHOLD=85
LOG_FILE="/var/log/system_health_check.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Starting Server Health Check..."

# Ensure log file exists and is writable
if [ ! -f "$LOG_FILE" ]; then
    sudo touch "$LOG_FILE"
    sudo chmod 666 "$LOG_FILE"
fi

# 1. Evaluate CPU Usage
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1}')
echo "Active CPU Load: $CPU_USAGE%"

if (( $(echo "$CPU_USAGE > $CPU_THRESHOLD" | bc -l) )); then
    echo "[ALERT] CPU load exceeds threshold: $CPU_USAGE%" | tee -a "$LOG_FILE"
fi

# 2. Evaluate Memory (RAM) Usage
MEM_TOTAL=$(free -m | awk '/^Mem:/{print $2}')
MEM_USED=$(free -m | awk '/^Mem:/{print $3}')
MEM_PERCENT=$(( MEM_USED * 100 / MEM_TOTAL ))
echo "Active RAM Usage: $MEM_PERCENT% ($MEM_USED MB / $MEM_TOTAL MB)"

if [ "$MEM_PERCENT" -gt "$MEM_THRESHOLD" ]; then
    echo "[ALERT] RAM usage exceeds threshold: $MEM_PERCENT%" | tee -a "$LOG_FILE"
fi

# 3. Evaluate Disk Usage
DISK_PERCENT=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
echo "Root Disk Usage: $DISK_PERCENT%"

if [ "$DISK_PERCENT" -gt "$DISK_THRESHOLD" ]; then
    echo "[ALERT] Disk space exceeds threshold: $DISK_PERCENT%" | tee -a "$LOG_FILE"
fi

# 4. Check Listening Ports
echo "Active Listening TCP Ports:"
ss -tlnp | awk 'NR>1 {print $4}' | awk -F: '{print $NF}' | sort -nu
```

### Installation & Execution Instructions

1. **Move script and make executable**:
   ```bash
   sudo cp system_health.sh /usr/local/bin/system_health.sh
   sudo chmod +x /usr/local/bin/system_health.sh
   ```
2. **Execute manually**:
   ```bash
   /usr/local/bin/system_health.sh
   ```
3. **Automate via Cron**:
   Run the health check every 15 minutes:
   ```bash
   # Open crontab configuration editor
   sudo crontab -e
   # Add this line at the bottom:
   */15 * * * * /bin/bash /usr/local/bin/system_health.sh >> /var/log/system_health_cron.log 2>&1
   ```

---

## 📝 Assignment: System Backup & Retention Management

### Task Description
Write an automated backup script `backup_configs.sh` that:
1. Compresses `/etc/nginx/` and `/etc/ssh/` configuration directories.
2. Saves the archive in `/opt/backups/` with filenames using timestamps (e.g. `configs_backup_2026-07-08_23-15-00.tar.gz`).
3. Verifies that only the root user can run the script.
4. Auto-deletes (rotates) backups older than 7 days from the backup directory.

### Submission Guidelines
Submit the shell script code, verify it executes cleanly, and show the stdout logging output when executing the backup manually.
