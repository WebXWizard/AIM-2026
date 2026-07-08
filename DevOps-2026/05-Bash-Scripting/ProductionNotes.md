# 🏭 Production Operations & Best Practices: Bash Scripting

This document details how companies manage shell automation, enforce scripting security policies, optimize text processing loops, and avoid common execution mistakes.

---

## 1. Production Example: Standardizing Host Bootstrapping

In corporate VM scaling groups, we run **UserData bootstrap scripts** to configure instances automatically on boot:

```text
 [VM Bootstrapped] ──> [Run UserData Bash script] ──> [Pull SSH Configuration] ──> [Install App Agents] ──> [Register DNS]
```

1. **Non-Interactive Execution**: Ensure all command lines use silent/non-interactive flags (e.g. `apt-get install -y` or `pip install --quiet`) to prevent scripts from hanging waiting for inputs.
2. **Robust Log Capturing**: Redirect both stdout and stderr streams to log paths (like `/var/log/user_data.log`) to aid troubleshooting if auto-scaling groups fail.
3. **Graceful Exit Notifications**: Use webhook scripts (e.g., Slack or pager system API calls) to notify the team if bootstrap scripts crash during startup.

---

## 2. Real DevOps Scenario: Resolving Directory Traversal Disasters

### Problem
A backup automation script was written to purge temporary logs under `/opt/app/tmp`:
```bash
#!/bin/bash
# Unsafe log cleaner
rm -rf /opt/app/tmp/$TEMP_FOLDER/*
```
When executed via automated schedules, `TEMP_FOLDER` was not set, resulting in the script executing:
```bash
rm -rf /opt/app/tmp//*
```
Because of the double slash (`//`), the shell evaluated the path starting from root, deleting core system library files and corrupting the production server.

### Resolution
We resolved this by implementing strict variable validation, exit controls, and safer commands:

```bash
#!/bin/bash
# Safe, production-grade log cleaner
set -euo pipefail # Strict checking

# Verify target directory variable is populated and is not root
TARGET_DIR="${TEMP_FOLDER:-}"
if [ -z "$TARGET_DIR" ]; then
    echo "[ERROR] TEMP_FOLDER variable is empty. Aborting." >&2
    exit 1
fi

# Locate and prune files using find instead of wildcard expansions
find "/opt/app/tmp/${TARGET_DIR}" -type f -delete
```

---

## 3. Security Best Practices

1. **Never Hardcode Secrets**: Avoid embedding API keys or passwords inside scripts. Retrieve them at runtime from secure vaults (e.g. AWS Secrets Manager or HashiCorp Vault).
2. **Avoid Wildcard Command Injection**: When processing user-supplied file lists, quote variables (`"$FILE"`) to prevent files named `-rf` from being evaluated as option flags.
3. **Use Shellcheck Linter**: Run static analysis tool `shellcheck` during code reviews to identify security bugs, leaks, and unquoted strings:
   ```bash
   shellcheck bootstrap.sh
   ```

---

## 4. Performance Optimization

1. **Avoid Subshell Loops**: In shell scripting, piping find loops to read commands spawns a subshell for each line. Avoid this by using process substitution:
   ```bash
   # Inefficient (subshell loop)
   cat logs.txt | while read -r line; do ... done

   # Efficient (No subshell spawn)
   while read -r line; do ... done < logs.txt
   ```
2. **Leverage Native Tools**: Avoid spawning sed/awk processes inside loops. Instead, process data in bulk, or use native bash parameter expansion algorithms.
3. **Batch Disk Writes**: Buffer log messages locally and append them to disk in batches rather than writing disk sectors for every log entry.

---

## 5. Common Automation Mistakes

* **Not quoting variables**: Using `$MY_VAR` instead of `"$MY_VAR"`. If the variable contains space characters, the shell interprets them as separate command arguments.
* **Neglecting Shebang Paths**: Using `#!/bin/bash` on systems where bash is located in `/usr/bin/bash`. Use `#!/usr/bin/env bash` for maximum compatibility across Linux distributions.
* **Ignoring Command Exit Statuses**: Running scripts without `set -e`. If a directory creation step (`mkdir /opt/data`) fails, the script will proceed to copy files to a non-existent path, silently failing.
