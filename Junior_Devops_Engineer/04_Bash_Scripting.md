# DevOps Master Curriculum: Module 04 - Bash Scripting

This module provides a production-grade, deep-dive guide to Bash Scripting and Linux automation for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Bash (Bourne Again SHell) is a Unix shell and command language interpreter. A Bash script is a text file containing a sequence of commands executed by the shell interpreter in order.

### Why is it used?
In modern infrastructure, tasks like backup execution, log parsing, service health monitoring, and system bootstrapping must be automated. Bash allows DevOps engineers to glue CLI tools together, execute OS-level operations, and manage processes programmatically.

### What problem does it solve?
1. **Manual Inconsistency**: Replaces manual CLI execution, preventing typos and human errors.
2. **System Orchestration**: Bridges independent utilities (e.g., querying databases, packaging files, uploading to cloud storage) using simple flow control.
3. **Bootstrapping VM nodes**: Powers cloud VM initialization (like AWS EC2 `user_data` scripts).

### Real-World Analogy
Think of Bash scripting as a recipe card for a chef. If executing commands manually is like a chef chopping onions, frying steak, and plating food step-by-step from memory, a Bash script is the recipe card listing those instructions. If any step fails (e.g., no onions found), the card directs the chef on what to do (e.g., stop cooking or use shallots).

### Basic Architecture

```text
  [ Bash Script File (.sh) ]
              │ (Execution: ./script.sh)
              ▼
    [ Bash Interpreter ] ◄── Reads file line-by-line
              │
      ┌───────┴───────┬──────────────┐
      ▼               ▼              ▼
  [ Builtins ]   [ Functions ]   [ External Commands ] (spawns child processes)
  (cd, echo)    (custom code)    (grep, systemctl, aws)
```

---

## 2. Internal Working

### Script Execution & Subshells
When you run a script, the current shell reads the file shebang (e.g. `#!/bin/bash`) and launches a new Bash interpreter process (a child process) to execute the code.
* **Child Shells (Subshells)**: Commands enclosed in parentheses `( command )` or backticks/command substitution `$(command)` run inside a subshell. Variables modified inside a subshell do not affect the parent shell environment.
* **Source Command (`source` or `.`)**: Running `source script.sh` executes commands directly within the *current* shell process, allowing it to modify current environment variables.

### Redirection & File Descriptors
Every process in Linux opens three standard I/O channels (File Descriptors):
1. **stdin (FD 0)**: Input stream (default keyboard).
2. **stdout (FD 1)**: Output stream (default monitor).
3. **stderr (FD 2)**: Error stream (default monitor).

#### Redirect Operations
* `>`: Redirects stdout to a file (overwrites).
* `>>`: Redirects stdout to a file (appends).
* `2>&1`: Redirects stderr to stdout.
* `&>`: Redirects both stdout and stderr to a file.
* `/dev/null`: A virtual null device. Writing here discards data (`> /dev/null 2>&1` silences all outputs).

### Exit Status Codes
Every command returns an exit status code between `0` and `255` upon completion:
* `0`: Success.
* Non-zero: Error (e.g., `1` general error, `127` command not found). The last status code is stored in the special variable `$?`.

---

## 3. Production Usage

### Enterprise Automation Use Cases
* **VM Bootstrapping**: Setting up base packages, copying SSH keys, and configuring log shippers on VM start.
* **Cron Schedulers**: Running database backups and syncing files to AWS S3 buckets.
* **Container Entrypoints**: Custom logic checking database readiness before starting application daemons in containers.

### Scaling & Lockfiles (`flock`)
In production, concurrent executions of the same script can cause race conditions (e.g., two backup scripts running concurrently). SREs use lockfiles via the `flock` utility to ensure mutual exclusion:
```bash
# Acquire a lock on file /var/run/my_lock.lock. If locked, abort execution immediately.
exec 9>/var/run/my_lock.lock
flock -n 9 || { echo "Script is already running!"; exit 1; }
```

---

## 4. Hands-On Labs

### Beginner Lab: Inputs, Variables & Arithmetic
Create a script checking directory storage metrics based on user inputs.

1. Create script `disk_check.sh`:
   ```bash
   #!/bin/bash
   # disk_check.sh
   
   read -p "Enter threshold limit percentage (e.g. 80): " THRESHOLD
   CURRENT_USAGE=$(df / | awk 'NR==2 {print $5}' | cut -d% -f1)
   
   echo "Evaluating root storage. Current usage: ${CURRENT_USAGE}% (Threshold: ${THRESHOLD}%)"
   
   if [ "$CURRENT_USAGE" -gt "$THRESHOLD" ]; then
       echo "⚠️ WARNING: Disk usage exceeds threshold!"
   else
       echo "✅ Disk usage is healthy."
   fi
   ```
2. Make it executable and run:
   ```bash
   chmod +x disk_check.sh
   ./disk_check.sh
   ```

### Intermediate Lab: Loops, Arrays & API Health check
Create a script iterating over an array of endpoints and verifying their HTTP connectivity.

Create `api_check.sh`:
```bash
#!/bin/bash
# api_check.sh

ENDPOINTS=("https://github.com" "https://google.com" "https://httpbin.org/status/404")

for url in "${ENDPOINTS[@]}"; do
    STATUS_CODE=$(curl -o /dev/null -s -w "%{http_code}" --connect-timeout 5 "$url")
    if [ "$STATUS_CODE" -eq 200 ]; then
        echo "💚 OK: $url returns HTTP 200"
    else
        echo "🚨 FAIL: $url returns HTTP $STATUS_CODE"
    fi
done
```

### Advanced Lab: Safe Log Rotator with Cleanups & Traps
Create a robust backup script utilizing traps for error cleanups and exit status validation.

Create `backup.sh`:
```bash
#!/bin/bash
# backup.sh - Production-grade backup script

# Unofficial Bash Strict Mode
set -euo pipefail

BACKUP_DIR="/tmp/backup_workspace"
TARGET_DIR="/var/log"
S3_BUCKET="s3://my-production-backup-bucket"

# Cleanup function triggered on script exit (even if it crashes)
cleanup() {
    echo "🧹 Cleaning up temporary workspace: ${BACKUP_DIR}"
    rm -rf "${BACKUP_DIR}"
}
trap cleanup EXIT

# 1. Create workspace
mkdir -p "${BACKUP_DIR}"

# 2. Package logs
TAR_FILE="${BACKUP_DIR}/logs-$(date +%F).tar.gz"
tar -czf "${TAR_FILE}" -C "${TARGET_DIR}" .

# 3. Simulate push to cloud
echo "📤 Uploading ${TAR_FILE} to cloud storage ${S3_BUCKET}"
# aws s3 cp "${TAR_FILE}" "${S3_BUCKET}/" (Mocked for testing)
sleep 2

echo "🎉 Backup completed successfully!"
```

---

## 5. DevOps Perspective

* **CI/CD Pipelines**: GitLab CI or GitHub Actions runners are controlled by inline shell commands. Understanding how variables are passed and how pipeline execution breaks if a script returns a non-zero exit status is critical.
* **Docker Entrypoints**: Custom Bash script entrypoints perform DB migrations, dynamic host mapping config updates, and start process daemons.
* **Terraform Provisions**: Used in `local-exec` or `remote-exec` provisioners to kick off local scripts or remote VM configurations after infrastructure creation.

---

## 6. Troubleshooting

### Real-World Incident: Log Purging Script Deletes Root Filesystem
* **Symptom**: System server crashes. Root directory files are missing.
* **Root Cause**: A cleanup script used a variable to target the directory, but the variable was unset:
  `rm -rf $LOG_DIR/*`
  Because `LOG_DIR` was empty, the command evaluated to `rm -rf /*`, deleting the host root.
* **Recovery & Debugging Steps**:
  1. Enforce strict configuration settings at the top of all scripts:
     ```bash
     set -u # Throws an error and halts execution if an unset variable is referenced
     ```
  2. Guard cleanups by verifying variables are not empty:
     ```bash
     rm -rf "${LOG_DIR:?}/"*
     # The :? validation pattern causes script exit if variable is null or unset
     ```

### Triage Commands Cheat Sheet
* `bash -x script.sh`: Run script in debug mode, printing every command as it evaluates.
* `shellcheck script.sh`: Analyze static script code for security risks, syntax bugs, and portability issues.
* `set -o pipefail`: Ensure pipelines return the exit code of the *last command to fail*, rather than the last command in the pipe.

---

## 7. Best Practices

* **Use Bash Strict Mode**: Always prepend your scripts with:
  ```bash
  set -euo pipefail
  IFS=$'\n\t'
  ```
* **Double Quote All Variables**: Prevents word splitting and globbing errors (e.g. use `"$FILE"` instead of `$FILE`).
* **Define Default Values**: Handle empty inputs using bash substitutions:
  ```bash
  PORT="${APP_PORT:-8080}" # Assigns 8080 if APP_PORT is empty
  ```
* **Avoid Eval**: Never pass untrusted user input directly to the `eval` command to prevent execution injection.

---

## 8. Security

### Least Privilege Script Execution
* Run utility scripts as non-root users (like `nobody` or `appuser`) unless administrative operations are explicitly required.
* Limit script write permissions. If script files are writable by anyone, malicious users can inject code that runs with the executing user's privileges.

### Hardening Environment Variables
Avoid hardcoding passwords inside scripts. Retrieve credentials from environment variables or secure storage mechanisms (AWS Secrets Manager, HashiCorp Vault):
```bash
DB_PASSWORD=$(aws secretsmanager get-secret-value --secret-id db-prod --query SecretString --output text)
```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the Shebang (`#!/bin/bash`) at the top of a script?**
   - *Answer*: It is a parser directive telling the OS kernel which interpreter executable to use to parse and run the script file.
   - *Follow-up*: What happens if you omit the shebang? (Answer: The OS defaults to using the active shell of the executing user session).

2. **How do you read user input in a script?**
   - *Answer*: Using the `read` command (e.g. `read -p "Name: " USERNAME`).

3. **What is the difference between `$*` and `$@`?**
   - *Answer*: Both hold all positional arguments passed to a script. When double-quoted:
     * `"$*"` combines them all into a single string separator-spaced.
     * `"$@"` keeps them as separate distinct arguments.

4. **How do you check if a file exists inside a script?**
   - *Answer*: Using conditional test operators:
     `if [ -f "/path/to/file" ]; then ... fi`

5. **What does the command `echo $?` show?**
   - *Answer*: Prints the exit status code of the most recently executed foreground command.

6. **What is the difference between single quotes `'` and double quotes `"` in Bash?**
   - *Answer*: Single quotes treat all characters literally. Double quotes allow variable expansion (`$VAR`) and command substitution (`$(cmd)`).

7. **How do you perform arithmetic calculations in Bash?**
   - *Answer*: Using the double parentheses expansion syntax:
     `RESULT=$(( 5 + 3 ))`

8. **How do you pass arguments to a Bash script?**
   - *Answer*: Positional arguments are passed space-separated: `./script.sh arg1 arg2`. Inside the script, they are referenced as `$1`, `$2`, etc.

9. **What does `2>/dev/null` mean?**
   - *Answer*: Redirects standard error (FD 2) to the virtual null device, hiding error messages from printing to the console screen.

10. **How do you define a function in Bash?**
    - *Answer*:
      ```bash
      my_function() {
          echo "Hello $1"
      }
      ```

### Intermediate Questions (10)

11. **Explain the purpose of `set -e`, `set -u`, and `set -o pipefail`.**
    - *Answer*:
      * `set -e`: Halts execution immediately if any command returns a non-zero exit code.
      * `set -u`: Exits immediately if the script attempts to read an unset variable.
      * `set -o pipefail`: Pipelines return the exit status of the last command to fail, rather than the rightmost command.

12. **What is a subshell, and how do you trigger one?**
    - *Answer*: A child shell process spawned by the parent. It inherits environment variables but changes made inside do not persist to the parent. Triggered using parentheses `( cd /tmp && touch file )`.

13. **How do you create an array in Bash, and how do you loop through it?**
    - *Answer*:
      ```bash
      MY_ARRAY=("item1" "item2" "item3")
      for val in "${MY_ARRAY[@]}"; do
          echo "$val"
      done
      ```

14. **What is a "Trap" in Bash scripting?**
    - *Answer*: A command system that catches standard OS signals (like SIGINT, SIGTERM, EXIT) and triggers handler scripts (e.g., cleaning temporary files on script exit).

15. **Explain the difference between `[` and `[[` in test conditions.**
    - *Answer*: `[` is a POSIX standard command mapping to `test`. `[[` is an enhanced Bash keyword that supports pattern matching, regex comparisons (`=~`), and logical operations (`&&`, `||`) directly without escaping brackets.

16. **How do you run a script in the background, and how do you track it?**
    - *Answer*: Add an ampersand `&` to the end of the run command. Track it using `jobs` or reference its PID using `$!`.

17. **What is a Here Document (heredoc), and when do you use it?**
    - *Answer*: A redirection feature used to pass multi-line string payloads directly to a command:
      ```bash
      cat << EOF > file.txt
      Line 1
      Line 2
      EOF
      ```

18. **Explain the meaning of exit codes 126 and 127.**
    - *Answer*: `126` means the target file is found but is not executable. `127` means the command was not found.

19. **How do you read a text file line-by-line in Bash?**
    - *Answer*:
      ```bash
      while IFS= read -r line; do
          echo "$line"
      done < file.txt
      ```

20. **What does the command `exec` do inside a script?**
    - *Answer*: Replaces the current shell process with the specified command, inheriting its PID. The script ends because the shell process is terminated.

### Advanced Questions (21-30)

21. **How do you prevent race conditions inside concurrent cron scripts?**
    - *Answer*: Use lockfiles using the `flock` utility to block subsequent scripts from running until the active one releases the file descriptor lock.

22. **Explain standard stream redirection details under `>&3` and custom descriptors.**
    - *Answer*: You can open custom file descriptors (3-9) using `exec` to manage complex output routing, like separating script logging streams from data payload streams.

23. **What is parameter expansion? Provide three useful use cases.**
    - *Answer*: Manipulating variables on-the-fly:
      * Default value: `${VAR:-default}`
      * String length: `${#VAR}`
      * Substring removal: `${VAR%suffix}`

24. **How do you use regular expression matching inside conditional checks?**
    - *Answer*: Use the `[[` keyword with the `=~` operator:
      `if [[ "$EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]]; then ...`

25. **How do you handle options/flags parsing in scripts?**
    - *Answer*: Use the builtin `getopts` loop to process inputs like `-f` or `-p`:
      ```bash
      while getopts "f:p:" opt; do
          case $opt in
              f) FILE="$OPTARG" ;;
              p) PORT="$OPTARG" ;;
          esac
      done
      ```

26. **What is the difference between `export VAR` and `VAR`?**
    - *Answer*: `VAR` is local to the executing shell session. `export VAR` adds the variable to the environment, making it available to all child processes spawned by that shell.

27. **What is process substitution?**
    - *Answer*: A feature that allows you to treat the output of a command as a file pathway: `<(command)`. Useful for comparing outputs of two commands: `diff <(ls dir1) <(ls dir2)`.

28. **Explain the hazard of trailing backslashes in multi-line comments.**
    - *Answer*: If a backslash is followed by whitespace, the shell evaluates it as an escaped space rather than a line continuation, breaking command structures on the next line.

29. **How does Bash resolve command execution priority?**
    - *Answer*: Aliases are checked first, followed by Keywords (like if/for), Functions, Shell Builtins, and finally external commands searched recursively through the `PATH` variable.

30. **Explain how `xargs` integrates with scripts to parallelize tasks.**
    - *Answer*: `xargs` reads inputs and constructs command arrays. Using flags like `-P`, it spawns multiple processes concurrently to speed up batches (e.g., compressing files).

### Scenario-Based Questions (31-40)

31. **Your log cleaning script failed to run because the log path directory wasn't found, and deleted the script files instead. Why?**
    - *Answer*: The directory check was skipped, and relative targets evaluated to empty strings.
    - *Fix*: Enforce strict paths and verify path existence using `[ -d "$DIR" ]` before running deletions.

32. **A curl script returns HTTP 200, but the API returned an error payload. How do you trap this?**
    - *Answer*: Curl only validates transport connection status.
    - *Fix*: Check both connection exit status and parse JSON payloads for errors using `jq`.

33. **A backup script works when executed manually but fails in cron. Why?**
    - *Answer*: Cron runs in a minimal environment with basic `PATH` bindings.
    - *Fix*: Define absolute paths for all commands and export the `PATH` variable explicitly in the script header.

34. **You need to run a script on a server but do not have write access. How do you execute it directly from a remote URL?**
    - *Answer*: Curl the raw code and pipe it directly into bash:
      `curl -s https://raw.githubusercontent.com/user/repo/main/script.sh | bash`

35. **Your script checks port metrics by scraping logs but hangs indefinitely if logs stop writing. How do you force a command timeout?**
    - *Answer*: Prepend the command with the `timeout` utility:
      `timeout 10s tail -f /var/log/app.log | grep -m 1 "health"`

36. **How do you pass multi-line database query strings dynamically to a MySQL container inside a script?**
    - *Answer*: Use a Heredoc block redirected to standard input:
      `docker exec -i db mysql -u root -p"$PASS" <sql-queries.sql`

37. **Your script is running out of memory processing a 10GB text file. How do you optimize it?**
    - *Answer*: Reading the entire file into a variable exhausts RAM.
    - *Fix*: Stream the file line-by-line using a `while read` loop to keep the memory footprint minimal.

38. **A developer ran a script that updated configurations on the wrong server because an environment check variable was empty. How do you prevent this?**
    - *Answer*: Unchecked configurations.
    - *Fix*: Declare variables as readonly or assert environment variables are present before execution.

39. **How do you compare two directories inside a script to verify if they contain the same files?**
    - *Answer*: Use process substitution with `diff`:
      `diff <(cd dir1 && find . -type f | sort) <(cd dir2 && find . -type f | sort)`

40. **How do you write a script that runs a command and retries it up to 5 times if it fails?**
    - *Answer*: Loop using exit codes:
      ```bash
      for i in {1..5}; do
          command && break || echo "Retry $i..."
          sleep 2
      done
      ```

### Real Production Questions (41-50)

41. **How do you write script logs to both the console screen and a log file simultaneously?**
    - *Answer*: Pipe the output to the `tee` utility:
      `echo "Message" | tee -a /var/log/app.log`

42. **How does Nginx or Systemd use exit status codes to check daemon health?**
    - *Answer*: If an entrypoint script returns a non-zero exit code, systemd marks the unit status as "failed" and triggers restart cycles.

43. **How do you safely generate a unique temporary file path inside a script?**
    - *Answer*: Use the `mktemp` utility:
      `TEMP_FILE=$(mktemp /tmp/script-XXXXXX.tmp)`

44. **Why is it bad practice to store sensitive variables in history-tracked scripts?**
    - *Answer*: Anyone with read access to the repo can steal the keys.
    - *Fix*: Fetch them from a secret manager at runtime.

45. **How do you check if a script is running as the root user?**
    - *Answer*: Validate the user ID variable `$EUID`:
      `if [ "$EUID" -ne 0 ]; then echo "Please run as root"; exit 1; fi`

46. **How do you read a configuration file containing KEY=VALUE lines into your script environment?**
    - *Answer*: Use `source` or export values:
      `export $(grep -v '^#' config.env | xargs)`

47. **How do you check if a string contains a specific substring?**
    - *Answer*: Use regular pattern matching inside brackets:
      `if [[ "$STRING" == *"target"* ]]; then ...`

48. **How do you remove special characters from a string in Bash?**
    - *Answer*: Use parameter expansion or sed:
      `CLEAN_STRING=$(echo "$RAW_STRING" | sed 's/[^a-zA-Z0-9]//g')`

49. **How do you calculate command duration in seconds?**
    - *Answer*: Save start/end epoch times:
      `START=$(date +%s)`
      `# run command`
      `DURATION=$(( $(date +%s) - START ))`

50. **How do you make a variable unchangeable once declared?**
    - *Answer*: Prepend the declaration with the `readonly` keyword:
      `readonly API_ENDPOINT="https://api.com"`

---

## 10. Real-World Scenarios

### Scenario 1: Disk Space Scans
1. Scan storage partition percentages: `df -h`.
2. Parse thresholds: `THRESHOLD=90`.
3. If partition exceeds threshold, log alerts and trigger file deletions.

*(Complete scripting playbook is written as a mini-project).*

---

## 11. Mini Projects

### Project: SRE Log Rotation & Webhook Alerting Pipeline
Create a script `/usr/local/bin/log_monitor.sh` that checks a directory for logs, compresses logs older than 7 days, and sends a Slack webhook alert if disk usage is high.

```bash
#!/bin/bash
# log_monitor.sh - DevOps Log Rotation and Alerting Script

set -euo pipefail

TARGET_DIR="/var/log/nginx"
DISK_THRESHOLD=90
SLACK_WEBHOOK_URL="https://hooks.slack.com/services/T00/B00/X00"

# Check disk utilization
CURRENT_USAGE=$(df "$TARGET_DIR" | awk 'NR==2 {print $5}' | cut -d% -f1)

if [ "$CURRENT_USAGE" -gt "$DISK_THRESHOLD" ]; then
    echo "⚠️ Disk usage high: ${CURRENT_USAGE}%. Compressing logs..."
    
    # Compress logs older than 7 days
    find "$TARGET_DIR" -type f -name "*.log" -mtime +7 -exec gzip {} \;
    
    # Send Slack Alert (simulated webhook request)
    PAYLOAD="{\"text\": \"🚨 ALERT: Disk space on webserver is at ${CURRENT_USAGE}%! Compressing logs finished.\"}"
    curl -X POST -H 'Content-type: application/json' --data "$PAYLOAD" "$SLACK_WEBHOOK_URL" || echo "Slack unreachable"
else
    echo "Disk space healthy: ${CURRENT_USAGE}%"
fi
```

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `[[ -z "$VAR" ]]`: True if variable is empty.
* `[[ -n "$VAR" ]]`: True if variable is not empty.
* `trap cleanup EXIT`: Register cleanup function.

---

## 13. Documentation & Resources
* [GNU Bash Manual](https://www.gnu.org/software/bash/manual/)
* Recommended Book: *Classic Shell Scripting* by Arnold Robbins.

---

## 14. Interviewer Mindset
* **Expectations**: Candidates must write structured scripts, handle error exceptions safely using shell flags, and avoid common security pitfalls.
* **Red Flags**: Writing scripts that crash silently, not quoting variables, or using hardcoded credentials.

---

## 15. Resume Perspective
* **ATS Keywords**: Bash Scripting, Automation, Cron, Process Redirection, Exit Codes, Pipefail, Shellcheck, Lockfiles.
* **Resume Bullet Points**:
  - *"Authored robust system monitoring Bash scripts integrated with Slack webhooks, automated backups and reduced manual system checks by 100%."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Running commands, basic scripts with variables, and setting up crontabs.
* **Junior DevOps (1 Year)**: Parsing outputs using grep/awk, managing exit codes, writing docker entrypoint logic, and debugging using `set -x`.

---

## 17. Final Assessment

### 25 MCQs
1. **Which flag exits a script immediately if any command fails?**
   - A) set -u
   - B) set -e
   - C) set -x
   - D) set -o pipefail
   - *Answer*: B (set -e)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a script that checks if a backup directory `/var/backups` exists. If not, create it. Copy all files from `/var/log` that are larger than 50MB into the backup directory, compress them, and record a timestamped log of the operation in `/var/log/backup_history.log`.
