# 📜 Chapter 5: Bash & Shell Scripting Architecture

Welcome to Chapter 5 of the **DevOps Master Handbook**. This chapter introduces shell execution mechanics, scripting parameters, variables, loops, conditional statements, and automated error-handling architectures.

---

## 1. Introduction

**Bash (Bourne Again SHell)** is a command-line shell and script language interpreter for UNIX and Linux operating systems. In DevOps, Bash scripts are the primary tools used to automate server setups, parse system logs, and wrap application deployment processes inside containers or CI/CD jobs.

---

## 2. Why do we need this?

In system administration and automation engineering:
1. **Orchestrate Complex Commands**: Package sequences of command lines into a single executable script.
2. **Handle Dynamic Logic**: Write conditional execution flows (e.g. "If disk space exceeds 90%, send warning email, else compile logs").
3. **Parse Configurations**: Extract, filter, and modify text variables inside application config files programmatically.
4. **Standardize Environments**: Automate host bootstrapping steps, ensuring packages are installed identical to staging configurations.

---

## 3. Problem it solves

Before automated shell scripting:
* **Manual Error Fatigue**: Administrators had to type dozens of setup commands manually. A single typo could take down a production server.
* **Inconsistent Deployments**: Configuration steps differed depending on who executed them, resulting in configuration drift.
* **Slow Incident Recovery**: Restoring system backups or resolving disk bottlenecks required manual administrator intervention, increasing downtime.

Bash scripts solve this by codifying operations procedures into repeatable, source-controlled, and instantly executable scripts.

---

## 4. Real-World Analogy

Think of Bash scripting as a **Cooking Recipe**:
* **The Shell Interpreter** is the chef who reads and executes the recipe instructions step-by-step.
* **Variables** are containers used to hold ingredients (e.g. `INGREDIENT="flour"`).
* **If/Else Statements** are decisions made during cooking (e.g. "If oven temperature is 350, put the cake in, else wait").
* **For Loops** are repetitive tasks (e.g. "For each egg, crack it into the bowl").
* **Functions** are pre-packaged cooking sub-tasks (e.g. "Perform whisking routine").
* **Exit Codes** are the final result of the recipe: `0` means the dish was cooked successfully, while non-zero values indicate burnt food or missing ingredients.

---

## 5. Scripting Flow & Architecture Diagrams

### Script Execution Lifecycle
When a user executes `./script.sh`, the kernel spawns a sub-shell parser process.

```text
 +-------------------------------------------------------------------------+
 |                              Linux Terminal                             |
 |                                                                         |
 |    1. User runs: ./script.sh                                            |
 |             │                                                           |
 |             ▼                                                           |
 |    2. Kernel parses Shebang line (#!/bin/bash)                          |
 |             │                                                           |
 |             ▼                                                           |
 |    3. Spawns Sub-Shell Interpreter Process                              |
 |             │                                                           |
 |             ├───────> 4. Evaluates variables and environment            |
 |             │                                                           |
 |             ├───────> 5. Executes commands sequentially                 |
 |             │                                                           |
 |             ▼                                                           |
 |    6. Exits and returns Exit Code (0 for success, 1-255 for error)      |
 |                                                                         |
 +-------------------------------------------------------------------------+
```

### Flow Diagram: Conditional Error Handling
```mermaid
graph TD
    Start["Start Script: run_backup.sh"] --> CheckUser{"Check User: Is Root?"}
    
    CheckUser -->|No| Block["Print: Must run as root"] --> Exit1["Exit with Code 1"]
    CheckUser -->|Yes| RunBackup["Execute tar compression"]
    
    RunBackup --> CheckSuccess{"Compression successful?"}
    CheckSuccess -->|Yes| LogSuccess["Log backup metadata to logfile"] --> Exit0["Exit with Code 0"]
    CheckSuccess -->|No| LogFail["Log warning: backup failed"] --> Exit2["Exit with Code 2"]
    
    style Start fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style CheckUser fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style Block fill:#d62728,stroke:#333,stroke-width:2px,color:#fff
    style RunBackup fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
    style Exit1 fill:#d62728,stroke:#333,stroke-width:2px,color:#fff
    style Exit2 fill:#d62728,stroke:#333,stroke-width:2px,color:#fff
    style Exit0 fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

---

## 6. Internal Working

1. **Shebang Evaluation**: The first line of a script (`#!/bin/bash` or `#!/usr/bin/env bash`) is the **Shebang**. When executed, the operating system kernel reads this path and launches the specified interpreter binary, passing the script file path as an argument.
2. **Sub-shell Execution**: By default, running a script spawns a new sub-shell process. Changes to environment variables inside the script do *not* affect the parent terminal shell unless the script is executed using `source` or `.`.
3. **Stream Redirection**: Shells manage three default channels: Standard Input (stdin, FD 0), Standard Output (stdout, FD 1), and Standard Error (stderr, FD 2). Bash uses redirection symbols (`>`, `2>`, `&>`) to send these streams to logs or blackholes (`/dev/null`).

---

## 7. Core Scripting Components

1. **Shebang**: Declares the runtime interpreter path.
2. **Variables**: Holds dynamic data strings, numbers, or command outputs.
3. **Positional Parameters**: Arguments passed to the script at runtime (`$1`, `$2`, `$@`).
4. **Conditional Statements**: Evaluates logical blocks (`if-else`, `case`).
5. **Loops**: Iterates over listings (`for`, `while`).
6. **Exit Codes**: Signals execution success or failure (`exit 0` to `exit 255`).

---

## 8. Installation & Setup: Minimal Script Setup

To author Bash scripts:

1. **Verify Shell Interpreter Location**:
   ```bash
   which bash
   # Returns path: /bin/bash or /usr/bin/bash
   ```
2. **Configure default editor preferences**:
   ```bash
   export EDITOR=nano
   ```
3. **Verify running environment**:
   Create a test file `test.sh` and make it executable:
   ```bash
   echo -e '#!/bin/bash\necho "Current user: $USER"' > test.sh
   chmod +x test.sh
   ./test.sh
   ```
