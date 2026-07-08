# 🧪 Phase 1 Labs: Hands-on Linux Administration & Shell Scripting

This document contains step-by-step practical labs and assignments to master the Linux command line and automation scripting.

---

## 🛠️ Lab 1: User, Group, and Permission Lockdown

### Scenario
An application server requires a secure folder `/var/www/secure_app` where:
- A developer user (`dev_user`) has full read/write access.
- A deployment group (`deployers`) can read files.
- The web server user (`nginx`) can only execute/run scripts.
- No other users on the system can view or access this folder.

### Step-by-Step Instructions

1. **Create the Directories & Groups**:
   ```bash
   sudo mkdir -p /var/www/secure_app
   sudo groupadd deployers
   ```

2. **Create the Users**:
   ```bash
   sudo useradd -m -s /bin/bash dev_user
   sudo useradd -m -s /bin/bash nginx
   ```

3. **Assign Users to Groups & Folders**:
   - Set the owner of `/var/www/secure_app` to `dev_user` and the group to `deployers`:
   ```bash
   sudo chown -R dev_user:deployers /var/www/secure_app
   ```

4. **Apply POSIX Access Control Lists (ACLs) for Fine-Grained Permissions**:
   Since we need the `nginx` user to have execute-only access while others are blocked, standard owner/group/other permissions aren't enough. We will use Access Control Lists:
   ```bash
   # Give nginx execute-only access
   sudo setfacl -m u:nginx:--x /var/www/secure_app
   
   # Set standard permissions: Owner (rwx), Group (r-x), Others (---)
   sudo chmod 750 /var/www/secure_app
   ```

5. **Verify the Permissions**:
   ```bash
   # Check the Access Control List entries
   getfacl /var/www/secure_app
   ```

---

## 💻 Lab 2: Real-Time Website Monitor Shell Script

### Goal
Create a bash automation script that:
1. Pings or curls a target website.
2. Checks for a `200 OK` status.
3. If down, writes an alert log entry and prints a console warning.
4. Clears old logs automatically if they exceed 5 lines.

### Bash Script Code (`web_monitor.sh`)
Save this file as `/home/ubuntu/web_monitor.sh`:

```bash
#!/bin/bash
# ==============================================================================
# Script: web_monitor.sh
# Purpose: Check website availability, log status, and manage log size.
# ==============================================================================

set -euo pipefail # Strict error-handling mode

URL="https://example.com"
LOG_FILE="/var/log/web_monitor.log"
MAX_LOG_LINES=5

# Ensure log file exists and is writable
if [ ! -f "$LOG_FILE" ]; then
    sudo touch "$LOG_FILE"
    sudo chmod 666 "$LOG_FILE"
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Checking status for $URL..."

# Fetch the HTTP status code
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 5 "$URL" || echo "000")

if [ "$HTTP_STATUS" -eq 200 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] SUCCESS: $URL is UP (HTTP 200)" >> "$LOG_FILE"
    echo "Website is healthy!"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ALERT: $URL is DOWN (HTTP $HTTP_STATUS)" >> "$LOG_FILE"
    echo "Warning: Website is offline!" >&2
fi

# Log Rotation: Retain only the last MAX_LOG_LINES entries to conserve disk space
TOTAL_LINES=$(wc -l < "$LOG_FILE")
if [ "$TOTAL_LINES" -gt "$MAX_LOG_LINES" ]; then
    tail -n "$MAX_LOG_LINES" "$LOG_FILE" > "${LOG_FILE}.tmp"
    mv "${LOG_FILE}.tmp" "$LOG_FILE"
    echo "Logs rotated. Maintained last $MAX_LOG_LINES entries."
fi
```

### Script Execution & Automation

1. **Make the script executable**:
   ```bash
   chmod +x /home/ubuntu/web_monitor.sh
   ```

2. **Automate with Cron**:
   Set this script to run every 1 minute:
   ```bash
   # Open crontab editor
   crontab -e
   
   # Add this line at the bottom:
   * * * * * /bin/bash /home/ubuntu/web_monitor.sh >> /var/log/web_monitor_cron.log 2>&1
   ```

---

## 📝 Assignments

### Assignment 1: Automated Backup Script
- **Task**: Write a bash script that zips `/etc/nginx` configuration folder and saves it in `/tmp/backups/` with a timestamp in the filename (e.g. `nginx_backup_2026-07-08.tar.gz`).
- **Rule**: The script must verify if `/tmp/backups/` directory exists; if not, create it. It must prune any backups older than 7 days from `/tmp/backups/`.

### Assignment 2: Log Aggregator Script
- **Task**: Write a one-liner `awk` and `grep` command to scan `/var/log/nginx/access.log` and output unique client IP addresses that returned `404 Not Found` responses.
