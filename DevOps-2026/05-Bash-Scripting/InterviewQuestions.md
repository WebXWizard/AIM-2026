# ❓ Chapter 5 Interview Questions: Bash Scripting

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the shebang line and why is it important at the top of a script?
**Answer**: The shebang (`#!/bin/bash` or `#!/usr/bin/env bash`) is the first line of a script. It instructs the operating system kernel which interpreter to use when executing the file. If omitted, the system defaults to the user's current shell, which can result in syntax errors if the script uses Bash-specific commands on a POSIX-strict shell (like dash).

#### Q2. Explain how to pass arguments into a script.
**Answer**: Arguments passed to a script are captured as positional parameters:
* `$1`, `$2`, ... `$9`: Store the first, second, through ninth arguments.
* `$0`: Stores the name of the script itself.
* `$#`: Stores the total count of arguments passed.
* `$@`: Represents a list of all arguments passed.

---

### B. Intermediate Level

#### Q3. Explain the difference between `set -e`, `set -u`, and `set -o pipefail`.
**Answer**: These commands are critical for writing robust scripts:
* **`set -e`**: Aborts script execution immediately if any command returns a non-zero exit status.
* **`set -u`**: Aborts execution if the script attempts to evaluate an unbound/undefined variable, preventing bugs (e.g. running `rm -rf $MY_VAR/` where `MY_VAR` is empty, deleting the root directory).
* **`set -o pipefail`**: By default, a pipeline returns the exit status of the *last* command in the pipe. Enabling `pipefail` ensures that if *any* command in the pipeline fails, the entire pipeline returns a non-zero exit code.

#### Q4. What is the difference between single quotes (`'`) and double quotes (`"`) in Bash?
**Answer**:
* **Double Quotes (`"`)**: Support variable expansion (e.g. `"$USER"`) and backtick/command substitution, but escape raw symbols.
* **Single Quotes (`'`)**: Treat all characters literally, disabling variable expansion and command substitutions (e.g. `'$USER'` prints the literal string `$USER`).

---

### C. Advanced Level

#### Q5. How do you implement robust locking in a bash script to prevent concurrent execution runs?
**Answer**: We can implement locking using the **`flock`** utility, which leverages kernel-level file locks.
```bash
# File: run_job.sh
exec 200>/var/lock/my_job.lock
if ! flock -n 200; then
    echo "Another instance is running. Exiting."
    exit 1
fi
# Core script execution runs here
```
* **Explanation**: The shell opens file descriptor 200 pointing to `/var/lock/my_job.lock`. `flock -n 200` attempts to acquire a non-blocking lock on file descriptor 200. If another process holds the lock, the command fails immediately, preventing concurrent runs.

#### Q6. What is dynamic command substitution and what is the difference between backticks and `$()`?
**Answer**: Command substitution allows a command's output to replace the command name on the command line.
* **`$(command)`**: The modern syntax. It supports clean nesting (e.g. `$(cat $(find . -name "*.txt"))`) and handles escaping predictably.
* **\`command\`** (Backticks): The legacy syntax. It does not nest easily and requires complex backslash escaping.

---

### D. HR & Scenario Level

#### Q7. A backup script fails on the staging server, but you are not getting details from the logs. How do you troubleshoot the execution path?
**Answer**: I follow a structured approach:
1. **Enable Debug Mode**: Run the script manually with the `-x` flag to print each command and its evaluated arguments as they execute:
   ```bash
   bash -x backup.sh
   ```
2. **Review Exit Codes**: Inspect the return status of failed commands.
3. **Verify Environment Variables**: Check if variables (like database paths or API tokens) are defined on the server shell.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which command option forces a script to exit if any command fails?
   * A) `set -u`
   * B) `set -e` (Correct)
   * C) `set -x`
   * D) `set -o pipefail`
2. How do you capture the exit code of the last executed command?
   * A) `$#`
   * B) `$@`
   * C) `$?` (Correct)
   * D) `$$`
3. What is the shebang pattern to launch a script using the user's default Bash path?
   * A) `#!/bin/sh`
   * B) `#!/usr/bin/env bash` (Correct)
   * C) `#/bin/bash`
   * D) `#!/usr/bin/bash`
4. Which quote type disables all variable evaluation and expansions?
   * A) Double quotes (`"`)
   * B) Single quotes (`'`) (Correct)
   * C) Backticks (\`)
   * D) Parentheses (`()`)
5. Which stream channel handles Standard Error (stderr) by default?
   * A) 0
   * B) 1
   * C) 2 (Correct)
   * D) 3
6. What does `2>&1` do?
   * A) Redirects stdin to stdout
   * B) Redirects stderr to stdout (Correct)
   * C) Deletes error logs
   * D) Closes socket channels
7. Which loop repeats commands as long as a condition evaluates to true?
   * A) For
   * B) While (Correct)
   * C) Until
   * D) Case
8. How do you check if a variable `MY_VAR` is empty?
   * A) `[ -z "$MY_VAR" ]` (Correct)
   * B) `[ -n "$MY_VAR" ]`
   * C) `[ "$MY_VAR" == "" ]`
   * D) `[ -f "$MY_VAR" ]`
9. What command outputs a script's execution trace as it runs?
   * A) `bash -e`
   * B) `bash -x` (Correct)
   * C) `bash -u`
   * D) `bash -n`
10. Which command processes standard input line-by-line and builds command executions?
    * A) `sed`
    * B) `awk`
    * C) `xargs` (Correct)
    * D) `cut`

### B. 10 Theory Questions
1. Describe the difference between running a script via `./script.sh` and `source ./script.sh`.
2. What are positional parameters in Bash and how do you shift them?
3. Explain the difference between `set -u` and `set -o pipefail`.
4. How do you declare local variables inside a bash function and why is it important?
5. Describe how `stdout` and `stderr` can be redirected to `/dev/null`.
6. Explain what the exit codes `0`, `1`, and `127` represent.
7. How does the `case` statement evaluate logical patterns?
8. Explain the difference between `[[` (double brackets) and `[` (single brackets) in conditional tests.
9. Describe how arithmetic expansion `$(( expression ))` evaluates math operations.
10. What is a sub-shell and how does it inherit environment variables?

### C. 10 Practical Terminal Tasks
1. Write a script snippet to check if a file `/etc/nginx/nginx.conf` exists.
2. Write a loop to print numbers from 1 to 5.
3. Redirect standard error of a backup script to `/var/log/backup.err`.
4. Write a command to extract the third column of `/etc/passwd`.
5. Replace the string "localhost" with "production-db" in a config file using `sed`.
6. Write a function named `log_msg` that prints formatted timestamps.
7. Write a script condition checking if the script arguments count is equal to 2.
8. Parse the output of `free -h` to print only the total available memory.
9. Write a command that finds all files ending in `.tmp` and deletes them using `xargs`.
10. Check if the exit code of the last run command was a failure.

### D. 5 Scenario Questions
1. **Scenario**: A developer wrote a script containing `rm -rf $TARGET_DIR/*`. Due to a typo, `TARGET_DIR` was not set, causing the script to delete files starting from the root directory. How do you secure this script using safety checks?
2. **Scenario**: You have a script executing a pipeline `curl http://api.com | grep "success" | tee output.log`. If the `curl` command fails, the pipeline still returns success. How do you force it to fail?
3. **Scenario**: An automated cron job executes a script, but fails with `sh: command not found` for utilities like `aws` or `docker`. Why does this occur and how do you resolve it?
4. **Scenario**: You want to verify if an IP address is reachable. Write a script logic that pings the target once, prints a success message if online, and exits with code 0, otherwise exits with code 1.
5. **Scenario**: You run a deployment script, but it hangs waiting for a prompt response. How do you automate inputs to interactive command lines inside a script?
