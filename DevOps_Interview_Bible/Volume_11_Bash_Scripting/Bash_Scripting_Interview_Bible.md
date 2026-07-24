# 📘 DevOps Interview Bible - Volume 11: Bash Scripting (50 Questions)

> **Domain:** Bash Shell Scripting, Text Processing (awk, sed, grep), Production Automation & Robust Error Handling  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** 50 Questions, Code Snippets & Production Scripts

---

## 📑 Table of Contents
- [Section 1: Bash Fundamentals & Special Variables (Q1 - Q12)](#section-1-bash-fundamentals--special-variables-q1---q12)
- [Section 2: Conditionals, Comparisons & File Operators (Q13 - Q22)](#section-2-conditionals-comparisons--file-operators-q13---q22)
- [Section 3: Loops, Array Processing & Text Utilities (grep, sed, awk) (Q23 - Q35)](#section-3-loops-array-processing--text-utilities-grep-sed-awk-q23---q35)
- [Section 4: Functions, Robust Error Handling & Defensive Scripting (Q36 - Q44)](#section-4-functions-robust-error-handling--defensive-scripting-q36---q44)
- [Section 5: Real-World Production Automation Scripts (Q45 - Q50)](#section-5-real-world-production-automation-scripts-q45---q50)

---

## Section 1: Bash Fundamentals & Special Variables (Q1 - Q12)

### Q1: What is a Shebang (`#!/bin/bash`) and why is it mandatory at the top of scripts?
**Answer:**
The **Shebang** (`#!`) tells the OS kernel which interpreter executable to use to parse and execute the script file.
* `#!/bin/bash`: Uses Bash shell interpreter.
* `#!/usr/bin/env bash` (RECOMMENDED): Uses `env` to find `bash` dynamically in the system `$PATH`, ensuring portability across different Linux/macOS distributions.

---

### Q2: Explain Special Bash Variables: `$0`, `$1`, `$@`, `$*`, `$#`, `$?`, `$$`.
**Answer:**

```bash
./script.sh arg1 arg2
```

| Variable | Description |
| :--- | :--- |
| **`$0`** | Name of the script executable (`./script.sh`). |
| **`$1`, `$2`** | First and second positional arguments passed to script. |
| **`$@`** | Array of all positional arguments passed (Preserves individual quotes). |
| **`$*`** | Single string containing all arguments concatenated with space. |
| **`$#`** | Total number of positional arguments passed. |
| **`$?`** | **Exit Status Code of the last executed command** (`0` = Success, non-zero = Error). |
| **`$$`** | Process ID (PID) of the currently running script. |

---

### Q3: What is the difference between Single Quotes (`'...'`) and Double Quotes (`"..."`) in Bash?
**Answer:**
* **Single Quotes (`'...'`):** Preserves raw literal text. Disables variable expansion (`$VAR`) and command substitution (`$(cmd)`).
* **Double Quotes (`"..."`):** Allows variable expansion, command substitution, and wildcard protection.

```bash
NAME="DevOps"
echo 'Hello $NAME'  # Output: Hello $NAME
echo "Hello $NAME"  # Output: Hello DevOps
```

---

### Q4: What is Command Substitution (`$(command)` vs `` `command` ``)?
**Answer:**
Executes a subshell command and returns its standard output.
* Modern Syntax (RECOMMENDED): `TODAY=$(date +%Y-%m-%d)` (Supports nesting: `$(cmd1 $(cmd2))`).
* Legacy Syntax (AVOID): `` TODAY=`date +%Y-%m-%d` ``.

---

### Q5: How do you declare variables and constants in Bash?
**Answer:**
```bash
# Standard Variable (No spaces around '=')
PORT=8080

# Read-Only Constant
readonly API_KEY="secret-12345"
```

---

### Q6: What is Parameter Expansion default fallback syntax (`${VAR:-default}`)?
**Answer:**
* `${VAR:-default}`: If `VAR` is unset/empty, return `default` value without altering `VAR`.
* `${VAR:=default}`: If `VAR` is unset/empty, set `VAR` to `default` value and return it.
* `${VAR:?error_msg}`: If `VAR` is unset/empty, exit script immediately with `error_msg`.

```bash
DB_HOST="${1:-localhost}"  # Use 1st argument if passed, else fallback to 'localhost'
```

---

### Q7: How do you perform Integer Arithmetic calculations in Bash?
**Answer:**
Using `$(( expression ))`:

```bash
A=10
B=20
SUM=$(( A + B ))
echo "Sum is: $SUM"
```
*Note: For floating-point decimal arithmetic, pipe to `bc`*: `echo "scale=2; 10 / 3" | bc`.

---

### Q8: What is Environment Variable vs Shell Variable?
**Answer:**
* **Shell Variable:** Defined in current script scope only (`FOO="bar"`). Not inherited by child subshells.
* **Environment Variable:** Exported globally (`export FOO="bar"`). Inherited by child processes and commands.

---

### Q9: How do you check string length in Bash?
**Answer:**
```bash
STR="DevOps"
echo ${#STR}  # Output: 6
```

---

### Q10: How do you extract a substring in Bash?
**Answer:**
`${VAR:offset:length}`

```bash
TEXT="Infrastructure"
echo ${TEXT:0:6}  # Output: Infra
```

---

### Q11: What is Export Command (`export`)?
**Answer:**
Promotes a local shell variable to an environment variable passed to spawned child processes.

---

### Q12: How do you source an external environment file (`source .env`)?
**Answer:**
```bash
source .env
# Or shortcut operator:
. .env
```

---

## Section 2: Conditionals, Comparisons & File Operators (Q13 - Q22)

### Q13: Compare single bracket `[ ... ]` vs double bracket `[[ ... ]]` test expressions.
**Answer:**
* **`[ ... ]` (POSIX standard):** Legacy test command. Requires strict variable quoting (`[ "$VAR" = "val" ]`).
* **`[[ ... ]]` (Modern Bash - RECOMMENDED):** Advanced test expression. Supports pattern matching (`== *.sh`), regex matching (`=~`), logical operators (`&&`, `||`), and does NOT break on unquoted empty variables!

---

### Q14: Explain File Test Operators in Bash (`-f`, `-d`, `-e`, `-s`, `-x`).
**Answer:**

```bash
if [[ -f "/etc/nginx/nginx.conf" ]]; then
    echo "File exists and is a regular file"
fi
```

| Operator | Description |
| :---: | :--- |
| **`-e`** | Path **exists** (file or directory). |
| **`-f`** | Path exists and is a **regular file**. |
| **`-d`** | Path exists and is a **directory**. |
| **`-s`** | File exists and has a size **greater than zero bytes** (not empty). |
| **`-x`** | File exists and is **executable**. |
| **`-r`** | File exists and is **readable**. |
| **`-w`** | File exists and is **writable**. |

---

### Q15: Compare Integer Numeric Comparison Operators vs String Comparison Operators.
**Answer:**

| Comparison Type | Numeric (Integers) | String |
| :--- | :---: | :---: |
| **Equal** | `-eq` | `==` or `=` |
| **Not Equal** | `-ne` | `!=` |
| **Greater Than** | `-gt` | `>` |
| **Less Than** | `-lt` | `<` |
| **Greater or Equal** | `-ge` | N/A |
| **Less or Equal** | `-le` | N/A |

```bash
# Integer check:
if [[ $COUNT -gt 5 ]]; then ... fi

# String check:
if [[ "$STATUS" == "ACTIVE" ]]; then ... fi
```

---

### Q16: How do you check if a string variable is empty (`-z`) or non-empty (`-n`)?
**Answer:**
```bash
if [[ -z "$MY_VAR" ]]; then
    echo "Variable is EMPTY or UNSET"
fi

if [[ -n "$MY_VAR" ]]; then
    echo "Variable contains text"
fi
```

---

### Q17: Write an `if-elif-else` conditional block.
**Answer:**
```bash
if [[ $HTTP_CODE -eq 200 ]]; then
    echo "SUCCESS"
elif [[ $HTTP_CODE -eq 404 ]]; then
    echo "NOT FOUND"
else
    echo "SERVER ERROR: $HTTP_CODE"
fi
```

---

### Q18: Write a `case` statement for command-line arguments.
**Answer:**

```bash
case "$1" in
    start)
        echo "Starting service..."
        ;;
    stop)
        echo "Stopping service..."
        ;;
    restart|reload)
        echo "Reloading service..."
        ;;
    *)
        echo "Usage: $0 {start|stop|restart}"
        exit 1
        ;;
esac
```

---

### Q19: How do you perform Regular Expression matching inside `[[ ... ]]`?
**Answer:**
Use `=~` operator:

```bash
EMAIL="user@company.com"
if [[ "$EMAIL" =~ ^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$ ]]; then
    echo "Valid Email Format"
fi
```

---

### Q20: What is Short-Circuit Logical evaluation (`&&` and `||`)?
**Answer:**
* `cmd1 && cmd2`: Executes `cmd2` ONLY if `cmd1` succeeds (exit code 0).
* `cmd1 || cmd2`: Executes `cmd2` ONLY if `cmd1` fails (exit code non-zero).

```bash
# Create directory if missing, or exit on failure
mkdir -p /tmp/build && cd /tmp/build || exit 1
```

---

### Q21: How do you check if a process ID (PID) is running?
**Answer:**
```bash
if kill -0 $PID 2>/dev/null; then
    echo "Process PID $PID is RUNNING"
fi
```

---

### Q22: How do you check if a command CLI tool (e.g. `docker`) is installed on system?
**Answer:**
```bash
if command -v docker >/dev/null 2>&1; then
    echo "Docker CLI is installed"
else
    echo "Docker CLI missing!"
fi
```

---

## Section 3: Loops, Array Processing & Text Utilities (grep, sed, awk) (Q23 - Q35)

### Q23: Write a `for` loop iterating over a list of items and files.
**Answer:**
```bash
# Item list iteration
for SERVERS in web1 web2 db1; do
    echo "Pinging $SERVERS..."
done

# File globbing iteration
for LOGFILE in /var/log/nginx/*.log; do
    echo "Processing $LOGFILE..."
done
```

---

### Q24: How do you safely read a file line-by-line using a `while` loop?
**Answer:**
Always use `IFS= read -r line`:

```bash
while IFS= read -r LINE || [[ -n "$LINE" ]]; do
    echo "Line: $LINE"
done < "servers.txt"
```
*Why `IFS= read -r`: Prevents trimming leading/trailing whitespace (`IFS=`) and disables backslash escaping (`-r`).*

---

### Q25: How do you declare and iterate over Indexed Arrays in Bash?
**Answer:**

```bash
# Declare array
SERVERS=("10.0.0.1" "10.0.0.2" "10.0.0.3")

# Append item
SERVERS+=("10.0.0.4")

# Loop through all array elements (${SERVERS[@]})
for IP in "${SERVERS[@]}"; do
    echo "Server IP: $IP"
done

# Print array length
echo "Total servers: ${#SERVERS[@]}"
```

---

### Q26: What is `grep` and key flags for DevOps?
**Answer:**
Search text for patterns:
* `grep -i "error" app.log`: Case-insensitive.
* `grep -rn "PORT" /etc/`: Recursive search with line numbers.
* `grep -v "DEBUG" app.log`: Invert match (Exclude lines matching "DEBUG").
* `grep -E "^(ERROR|CRITICAL)"`: Extended Regex search.
* `grep -c "FAIL"`: Count matching lines.

---

### Q27: What is `sed` (Stream Editor) and how do you perform string replacements in files?
**Answer:**
`sed` modifies text streams.

```bash
# Print modified output to stdout (replace 'staging' with 'production' globally)
sed 's/staging/production/g' config.env

# In-place file edit (-i) creating a backup file (.bak)
sed -i.bak 's/port: 80/port: 443/g' config.yaml
```

---

### Q28: How do you delete lines containing a pattern using `sed`?
**Answer:**
```bash
# Delete all empty lines and comments from file
sed -i '/^#/d; /^$/d' /etc/nginx/nginx.conf
```

---

### Q29: What is `awk` and how do you print specific column fields from output?
**Answer:**
`awk` is a powerful pattern scanning and text processing language.

```bash
# Print 1st (IP) and 9th (Status Code) columns from Nginx access log
awk '{print $1, $9}' /var/log/nginx/access.log

# Print system users with UID >= 1000 from /etc/passwd (using ':' delimiter -F)
awk -F: '$3 >= 1000 {print $1, $3}' /etc/passwd
```

---

### Q30: How do you calculate total sum of a column using `awk`?
**Answer:**
```bash
# Sum total bytes sent (5th column) from log file
awk '{sum += $5} END {print "Total Bytes:", sum}' access.log
```

---

### Q31: How do you sort and count duplicate occurrences using `sort` and `uniq`?
**Answer:**
```bash
# Find top 5 IP addresses sending highest requests in access log
awk '{print $1}' access.log | sort | uniq -c | sort -nr | head -n 5
```

---

### Q32: What is `xargs` and how do you pass pipe output as arguments?
**Answer:**
Converts standard input into arguments for other commands.

```bash
# Find all .log files and delete them in parallel (using 4 threads -P 4)
find /var/log/app -name "*.log" | xargs -P 4 rm -f
```

---

### Q33: How do you translate characters using `tr`?
**Answer:**
```bash
# Convert string to uppercase
echo "hello devops" | tr '[:lower:]' '[:upper:]' # Output: HELLO DEVOPS

# Remove all newlines
cat list.txt | tr -d '\n'
```

---

### Q34: What is `cut` command?
**Answer:**
Extracts sections from lines of files.

```bash
# Extract 1st field delimited by comma
echo "john,devops,admin" | cut -d',' -f1 # Output: john
```

---

### Q35: How do you parse JSON responses in shell using `jq`?
**Answer:**
```bash
# Extract 'status' field from JSON API payload
curl -s https://api.github.com/status | jq -r '.status'
```

---

## Section 4: Functions, Robust Error Handling & Defensive Scripting (Q36 - Q44)

### Q36: How do you declare and call Functions in Bash?
**Answer:**

```bash
# Declaration
log_info() {
    local MESSAGE="$1"
    echo "[INFO] $(date +'%Y-%m-%d %H:%M:%S') - $MESSAGE"
}

# Invocation (Pass arguments separated by spaces)
log_info "Deployment pipeline started"
```
*Best Practice: Always use `local` for variables declared inside functions!*

---

### Q37: How do you return values from a Bash function?
**Answer:**
Bash functions return an **Exit Status Code (0-255)** via `return`. To return strings, print to stdout and capture via command substitution:

```bash
get_db_host() {
    echo "db.production.internal" # Return string value
}

DB_HOST=$(get_db_host)
```

---

### Q38: What is Strict Mode (`set -euo pipefail`) in Bash and why is it MANDATORY for DevOps scripts?
**Answer:**
Adding `set -euo pipefail` at the top of every script enforces defensive error safety:

```bash
set -euo pipefail
```

1. **`set -e` (Exit on Error):** Script exits immediately if any command returns a non-zero failure exit code.
2. **`set -u` (Unset Variables):** Script exits immediately if an undeclared/uninitialized variable is referenced (prevents `rm -rf /$UNSET_VAR` disaster!).
3. **`set -o pipefail` (Pipeline Errors):** The exit status of a pipeline (`cmd1 | cmd2`) reflects the exit code of the *first failing command*, rather than defaulting to the last command.

---

### Q39: What is `trap` command and how do you handle signals / cleanup on script exit?
**Answer:**
`trap` catches system signals (`SIGINT`, `SIGTERM`, `EXIT`) and executes a cleanup function automatically.

```bash
#!/usr/bin/env bash
set -euo pipefail

TMP_DIR=$(mktemp -d)

cleanup() {
    echo "Cleaning up temporary folder: $TMP_DIR"
    rm -rf "$TMP_DIR"
}

# Trigger cleanup function on script EXIT, Ctrl+C (INT), or SIGTERM
trap cleanup EXIT INT TERM

# Script logic uses $TMP_DIR safely...
```

---

### Q40: What is `mktemp` and why should you use it for temporary files?
**Answer:**
Creates a secure, unique temporary file or directory inside `/tmp` with restricted file permissions (`0600`), avoiding race condition security vulnerabilities.

```bash
TMP_FILE=$(mktemp /tmp/build_XXXXXX.log)
```

---

### Q41: How do you suppress output (`stdout` / `stderr`) of a command?
**Answer:**
```bash
# Silence stdout and stderr completely
command > /dev/null 2>&1
```

---

### Q42: How do you print messages to `stderr` instead of `stdout` inside a script?
**Answer:**
```bash
echo "ERROR: Database connection failed!" >&2
```

---

### Q43: What is `tee` command?
**Answer:**
Reads standard input and writes it simultaneously to stdout AND to one or more files.

```bash
./build.sh 2>&1 | tee -a build.log
```

---

### Q44: How do you lock a Bash script so only ONE instance runs at a time (`flock`)?
**Answer:**
Prevents concurrent execution of cron jobs:

```bash
exec 200>/var/run/my_cron.lock
flock -n 200 || { echo "Script already running!"; exit 1; }
```

---

## Section 5: Real-World Production Automation Scripts (Q45 - Q50)

### Q45: Script 1: Server Health Check & Slack Notification Script.
**Answer:**

```bash
#!/usr/bin/env bash
set -euo pipefail

THRESHOLD=85
SLACK_WEBHOOK_URL="https://hooks.slack.com/services/XXX/YYY/ZZZ"

DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | tr -d '%')

if [[ "$DISK_USAGE" -gt "$THRESHOLD" ]]; then
    PAYLOAD="{\"text\": \"⚠️ WARNING: Server Disk Usage is critical at ${DISK_USAGE}% on $(hostname)!\"}"
    curl -X POST -H 'Content-type: application/json' --data "$PAYLOAD" "$SLACK_WEBHOOK_URL"
fi
```

---

### Q46: Script 2: Automated MySQL / PostgreSQL Database Backup Script with S3 Upload.
**Answer:**

```bash
#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="/tmp/db_backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/db_backup_${TIMESTAMP}.sql.gz"
S3_BUCKET="s3://my-company-db-backups"

mkdir -p "$BACKUP_DIR"

cleanup() {
    rm -f "$BACKUP_FILE"
}
trap cleanup EXIT

echo "Starting Database Backup..."
PGPASSWORD="${DB_PASSWORD}" pg_dump -h localhost -U postgres appdb | gzip > "$BACKUP_FILE"

echo "Uploading backup to AWS S3..."
aws s3 cp "$BACKUP_FILE" "${S3_BUCKET}/"

echo "Backup upload successful!"
```

---

### Q47: Script 3: Log Rotation & Old File Cleanup Automation Script.
**Answer:**

```bash
#!/usr/bin/env bash
set -euo pipefail

LOG_DIR="/var/log/myapp"
RETENTION_DAYS=7

if [[ ! -d "$LOG_DIR" ]]; then
    echo "Directory $LOG_DIR does not exist." >&2
    exit 1
fi

echo "Deleting log files older than $RETENTION_DAYS days in $LOG_DIR..."
find "$LOG_DIR" -type f -name "*.log" -mtime +$RETENTION_DAYS -exec rm -vf {} +
echo "Cleanup completed."
```

---

### Q48: Script 4: Retry Logic Wrapper for Flaky Network API Commands.
**Answer:**

```bash
#!/usr/bin/env bash
set -euo pipefail

retry_command() {
    local MAX_RETRIES=5
    local DELAY=3
    local COUNT=1

    until "$@"; do
        if [[ $COUNT -ge $MAX_RETRIES ]]; then
            echo "Command failed after $MAX_RETRIES attempts!" >&2
            return 1
        fi
        echo "Attempt $COUNT failed! Retrying in $DELAY seconds..."
        sleep $DELAY
        COUNT=$((COUNT + 1))
    done
}

# Usage example: Retry curl command
retry_command curl -sf https://api.production.internal/health
```

---

### Q49: Script 5: Process Auto-Restart Watchdog Script.
**Answer:**

```bash
#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="nginx"

if ! systemctl is-active --quiet "$SERVICE_NAME"; then
    echo "$(date): $SERVICE_NAME is DOWN! Attempting restart..." >&2
    systemctl restart "$SERVICE_NAME"
    if systemctl is-active --quiet "$SERVICE_NAME"; then
        echo "$(date): $SERVICE_NAME successfully restarted."
    else
        echo "$(date): CRITICAL - Failed to restart $SERVICE_NAME!" >&2
    fi
fi
```

---

### Q50: Script 6: SSL Certificate Expiry Alert Script.
**Answer:**

```bash
#!/usr/bin/env bash
set -euo pipefail

DOMAIN="example.com"
EXPIRY_DAYS=30

EXPIRY_DATE=$(echo | openssl s_client -servername "$DOMAIN" -connect "${DOMAIN}:443" 2>/dev/null | openssl x509 -noout -enddate | cut -d= -f2)
EXPIRY_EPOCH=$(date -d "$EXPIRY_DATE" +%s)
NOW_EPOCH=$(date +%s)

SECONDS_LEFT=$((EXPIRY_EPOCH - NOW_EPOCH))
DAYS_LEFT=$((SECONDS_LEFT / 86400))

echo "SSL Certificate for $DOMAIN expires in $DAYS_LEFT days."

if [[ $DAYS_LEFT -lt $EXPIRY_DAYS ]]; then
    echo "WARNING: SSL Certificate for $DOMAIN is expiring soon!" >&2
    exit 1
fi
```
