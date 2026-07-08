# 🧪 Chapter 5 Labs: Shell Automation & Log Parsing

Hands-on exercises to write structured shell scripts, implement exit-code error handling, and parse system log formats.

---

## 🛠️ Lab 1: Automated Package installer & Setup Script

### Goal
Write a bootstrap script `bootstrap.sh` that:
- Verifies it is running as root.
- Updates system package repositories.
- Installs Nginx and git if not already present.
- Enables and starts the services.
- Logs all outputs to `/var/log/bootstrap.log` while showing stdout progress in-line.

---

### Step-by-Step Instructions

#### Step 1: Create the script file
```bash
mkdir -p /tmp/script-labs
cd /tmp/script-labs
touch bootstrap.sh
chmod +x bootstrap.sh
```

#### Step 2: Write script logic
Open `bootstrap.sh` and write the following:
```bash
#!/bin/bash
# ==============================================================================
# Script: bootstrap.sh
# Description: Automates initial package installation.
# ==============================================================================

set -euo pipefail # Strict mode

LOG_FILE="/var/log/bootstrap.log"

# Function: Log formatted message
log_info() {
    local message="$1"
    echo -e "[$(date '+%Y-%m-%d %H:%M:%S')] [INFO] $message" | tee -a "$LOG_FILE"
}

log_error() {
    local message="$1"
    echo -e "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $message" | tee -a "$LOG_FILE" >&2
}

# 1. Verify User is Root
if [ "$EUID" -ne 0 ]; then
    log_error "This script must be run as root (using sudo)."
    exit 1
fi

log_info "Initializing bootstrap configurations..."

# 2. Update System Repositories
log_info "Updating apt package sources..."
apt-get update -y >> "$LOG_FILE" 2>&1

# 3. Install Nginx
if ! command -v nginx &> /dev/null; then
    log_info "Nginx not found. Installing Nginx..."
    apt-get install -y nginx >> "$LOG_FILE" 2>&1
else
    log_info "Nginx is already installed."
fi

# 4. Start Nginx Service
log_info "Starting and enabling Nginx..."
systemctl start nginx >> "$LOG_FILE" 2>&1
systemctl enable nginx >> "$LOG_FILE" 2>&1

log_info "System bootstrap completed successfully!"
exit 0
```

#### Step 3: Run the script
Run with sudo:
```bash
sudo ./bootstrap.sh
```
Check log outputs:
```bash
cat /var/log/bootstrap.log
```

---

## 🛠️ Lab 2: Parsing Logs using Sed, Awk, and Cut

### Goal
Parse Nginx logs to extract the top 5 IP addresses hitting your server and count their requests.

---

### Step-by-Step Instructions

#### Step 1: Create mock Nginx access log file
Create `access.log`:
```text
192.168.1.10 - - [08/Jul/2026:22:50:00 +0000] "GET /index.html HTTP/1.1" 200 1204
192.168.1.11 - - [08/Jul/2026:22:50:02 +0000] "GET /api/v1 HTTP/1.1" 404 234
192.168.1.10 - - [08/Jul/2026:22:50:05 +0000] "GET /index.html HTTP/1.1" 200 1204
192.168.1.12 - - [08/Jul/2026:22:50:10 +0000] "POST /login HTTP/1.1" 200 89
192.168.1.10 - - [08/Jul/2026:22:50:15 +0000] "GET /index.html HTTP/1.1" 200 1204
192.168.1.11 - - [08/Jul/2026:22:50:20 +0000] "GET /api/v1 HTTP/1.1" 200 234
```

#### Step 2: Extract IP addresses
IP is the first field (separated by space). Use `cut` or `awk`:
```bash
cat access.log | cut -d' ' -f1
```

#### Step 3: Count and sort requests by IP
To count occurrences, use `sort` and `uniq -c`:
```bash
cat access.log | cut -d' ' -f1 | sort | uniq -c | sort -rn
```
*Output:*
```text
      3 192.168.1.10
      2 192.168.1.11
      1 192.168.1.12
```

#### Step 4: Extract URL routes returning 404 Status
We want to extract the HTTP path (field 7) where the response code (field 9) is 404. Use `awk`:
```bash
cat access.log | awk '$9 == 404 {print $7}'
# Output: /api/v1
```
