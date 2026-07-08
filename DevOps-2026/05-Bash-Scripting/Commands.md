# 💻 Bash Scripting Commands & Configuration Files

This document covers essential command line text utilities (with syntax, options, and production examples) and explains standard shell user configuration profiles.

---

## 1. Shell Configuration Profiles Explained

### A. The User Shell Profile (`~/.bashrc`)

This script runs automatically every time a user opens a new interactive terminal shell, setting up aliases and environment configurations.

```bash
# Force terminal color representations
force_color_prompt=yes
# Line Explanation: Instructs the shell prompt to display user, directory, and git branches in distinct colors.

alias ll='ls -alF'
# Line Explanation: Configures a persistent alias "ll". Typing ll is replaced by ls -alF, showing details for all files.

export PATH="$HOME/bin:$PATH"
# Line Explanation: Prepends $HOME/bin directory to the system PATH search variable, allowing execution of custom binaries locally.

export DOCKER_BUILDKIT=1
# Line Explanation: Sets environment variable to enable BuildKit backend enhancements for local docker builds.
```

---

## 2. Command Reference Guide

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Environment & Inputs

#### 1. `read` (Accept User Input)
* **Syntax**: `read [options] <variable_name>`
* **Common Options**:
  * `-p "prompt"`: Display a prompt string before waiting for input.
  * `-s`: Silent mode (suppresses input echo back, ideal for password typing).
* **Command Example**:
  ```bash
  read -sp "Enter DB Password: " DB_PASS
  ```
* **Production Use Case**: Prompting administrators for confirmation or sensitive API keys during manual migrations.

#### 2. `export` (Set Environment Variables)
* **Syntax**: `export <variable>=<value>`
* **Command Example**:
  ```bash
  export AWS_DEFAULT_REGION="us-east-1"
  ```
* **Production Use Case**: Configuring authentication tokens or target environments variables before running infrastructure deployment tools.

---

### B. Text Processing & Parsing

#### 3. `sed` (Stream Editor for Text Filtering)
* **Syntax**: `sed [options] 'script' [input_file]`
* **Common Options**:
  * `-i`: Modify the file in-place (updates the source file instead of printing to stdout).
  * `s/search/replace/g`: Global search and replace command script.
* **Command Example**:
  ```bash
  sed -i 's/PORT=8080/PORT=3000/g' .env
  ```
* **Production Use Case**: Automating config modifications (e.g. changing ports or IP mapping parameters) inside staging deployment pipelines.

#### 4. `awk` (Pattern Scanning and Processing Language)
* **Syntax**: `awk 'pattern {action}' [file]`
* **Common Options**:
  * `-F <delimiter>`: Set the field separator character (default is whitespace).
* **Command Example**:
  ```bash
  df -h | awk 'NR>1 {print $5 " " $1}'
  ```
* **Output**:
  ```text
  34% /dev/sda1
  12% /dev/sdb1
  ```
* **Production Use Case**: Parsing CSV databases, metrics tables, or listing disk usage percentages matching specific filesystems.

#### 5. `cut` (Remove Sections from Lines)
* **Syntax**: `cut [options] [file]`
* **Common Options**:
  * `-d <delimiter>`: Set field separator.
  * `-f <fields>`: Extract specific columns (e.g. `1`, `2-4`).
* **Command Example**:
  ```bash
  cat /etc/passwd | cut -d: -f1,7
  ```
* **Production Use Case**: Extracting username columns and shell paths from password listing tables.

---

### C. Automation Utilities

#### 6. `xargs` (Build and Execute Command Lines from Standard Input)
* **Syntax**: `xargs [options] [command]`
* **Common Options**:
  * `-I <placeholder>`: Replace occurrences of placeholder with input lines.
* **Command Example**:
  ```bash
  find /tmp -name "*.log" | xargs rm -f
  ```
* **Production Use Case**: Piping outputs of find or list commands to administrative utilities (like deleting old logs or killing multiple processes).
