# Module 1: Linux - 01: Architecture & Kernel

This module covers the core foundation of the Linux operating system: its architecture, the Kernel, System Calls, Shell execution, and the Linux boot sequence.

---

## STEP 1: THEORY

### 1. What is the Linux Architecture?
Linux is a multi-user, multi-tasking operating system based on Unix. Its architecture is divided into two primary execution spaces:
- **User Space**: The restricted area where user applications, command shells, and user utilities run.
- **Kernel Space**: The privileged area where the core operating system kernel manages memory, CPU schedules, disk reads, and hardware interactions.

### 2. Why was Linux Created?
Linux was created in 1991 by Linus Torvalds as a free, open-source alternative to the expensive Unix operating system. Its primary goal was to provide an open-source kernel that developers could modify, extend, and distribute without high licensing fees.

### 3. What Problem Does It Solve?
Before Linux, operating systems were proprietary and closed-source. If a company needed a custom network protocol or specialized hardware driver, they had to wait for the vendor to build it. Linux solved this by allowing anyone to view and modify the source code, leading to its dominance in cloud computing, servers, and embedded devices.

### 4. Real-World Example
Your Android phone, smart TVs, Google cloud servers, and AWS virtual machines all run on the Linux kernel. Whenever you load a webpage, the request is processed by a web server running on Linux.

### 5. Interview Explanation
> *"Linux is a monolithic kernel divided into User Space and Kernel Space. User applications run in User Space and must make System Calls (like `sys_write` or `sys_read`) to the Kernel to access physical hardware, files, or network devices. This separation prevents a buggy user application from crashing the entire server."*

---

## STEP 2: ARCHITECTURE

Here is the system architecture showing how User Space communicates with hardware via the Kernel:

```text
+-----------------------------------------------------------------+
|                           USER SPACE                            |
|                                                                 |
|  +---------------------+   +---------------------+   +-------+  |
|  |  User Applications  |   |  Command CLI Shell  |   | Utility| |
|  |  (React, Node, Nginx)|  |     (Bash, Zsh)     |   | (curl)|  |
|  +----------+----------+   +----------+----------+   +---+---+  |
|             |                         |                  |      |
|             +-------------------------+------------------+      |
|                                       |                         |
|                                       ↓                         |
|                          System Call Interface                  |
|                           (open, read, write)                   |
+---------------------------------------|-------------------------+
                                        ↓
+-----------------------------------------------------------------+
|                          KERNEL SPACE                           |
|                                                                 |
|    +-------------------------------------------------------+    |
|    |                      Linux Kernel                     |    |
|    |                                                       |    |
|    |   +------------------+         +------------------+   |    |
|    |   | Process Manager  |         | Memory Manager   |   |    |
|    |   +------------------+         +------------------+   |    |
|    |   | File System      |         | Network Stack    |   |    |
|    |   +------------------+         +------------------+   |    |
|    |   | Driver Subsystem |         | Scheduler (CFS)  |   |    |
|    |   +------------------+         +------------------+   |    |
|    +----------------------------------|--------------------+    |
+---------------------------------------|-------------------------+
                                        ↓
+-----------------------------------------------------------------+
|                            HARDWARE                             |
|                                                                 |
|          [ CPU ]         [ Memory (RAM) ]        [ Disk ]       |
+-----------------------------------------------------------------+
```

### Components Explanation:
1. **User Space Applications**: Normal programs (like a Python script or Node server) that have restricted access to hardware.
2. **System Call Interface (SCI)**: The bridge allowing User Space to request services from Kernel Space.
3. **Kernel**: The brain of the OS. It manages:
   - **Process Manager**: Starts, stops, and schedules processes.
   - **Memory Manager**: Allocates RAM to running programs safely.
   - **File System**: Manages how files are read and written to disk.
   - **Network Stack**: Translates data packets from apps to the network card.
   - **Drivers**: Software that communicates directly with physical hardware devices.
4. **Hardware**: The physical processor, memory, network interfaces, and storage drives.

---

## STEP 3: HANDS-ON LAB

### 1. Check Kernel & System Information
Log in to your Linux instance or WSL2 environment and execute the following checks.

#### View Kernel Release Version:
```bash
uname -r
```
* **uname**: Print system information.
* **-r**: Print the kernel release version.
* *Expected Output*: `5.15.0-101-generic` (representing version 5, patch level 15, build 101).

#### View Host OS Distribution details:
```bash
cat /etc/os-release
```
* **cat**: Concatenate and display file content.
* **/etc/os-release**: System file containing operating system distribution info.
* *Expected Output*: Prints metadata containing `NAME="Ubuntu"`, `VERSION="22.04 LTS"`.

#### Verify Current Shell:
```bash
echo $SHELL
```
* **echo**: Print text or variable values.
* **$SHELL**: Environment variable containing the path to the active shell binary.
* *Expected Output*: `/bin/bash` or `/bin/zsh`.

---

## STEP 4: DEEP DIVE

### 1. User Mode vs. Kernel Mode (CPU Ring Architecture)
Modern CPUs use execution rings to enforce security boundaries:
- **Ring 0 (Kernel Mode)**: The CPU has complete, unrestricted access to all hardware and execution instructions. The Linux kernel code runs here.
- **Ring 3 (User Mode)**: Application code runs here. Hardware execution is restricted. If code in Ring 3 tries to access hardware directly, the CPU triggers a "general protection fault" and kills the process (Core Dump).

### 2. The Linux Boot Sequence
Understanding how Linux starts is a critical SRE troubleshooting skill:

```text
[ Power On ] 
     ↓
1. BIOS / UEFI (Performs Power-On Self Test - POST)
     ↓
2. Bootloader (GRUB loads the kernel into memory)
     ↓
3. Kernel Initialization (Mounts root filesystem and loads drivers)
     ↓
4. Systemd (First process PID 1 starts system services)
     ↓
5. Target / Runlevel (Reaches Multi-User Graphical or CLI State)
```

---

## STEP 5: TROUBLESHOOTING

### 1. Cannot Execute Shell Script
- **Error**: `-bash: ./myscript.sh: Permission denied`
- **Cause**: The file does not have the executable (`x`) bit set in its permissions.
- **Solution**:
  ```bash
  chmod +x myscript.sh
  ```
  This adds execute permission to the file.

### 2. Out of Memory (OOM) Killer Kills App
- **Error**: `kernel: Out of memory: Kill process 1234 (node) score 800 or sacrifice child` in syslog.
- **Cause**: The system ran out of RAM, and the kernel OOM killer terminated the process consuming the most memory to save the system from crashing.
- **Solution**: Limit your container memory, add virtual Swap space, or upscale the instance size.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the first process launched by the Linux kernel, and what is its PID?
  - **A**: The first process is `systemd` (in modern systems) or `init` (older systems). Its PID (Process ID) is always `1`.
- **Q**: What is a System Call?
  - **A**: A system call is a program's programmatic request to the kernel for a resource (e.g. reading a file, writing output to terminal).

### 2. Intermediate Questions
- **Q**: What is the difference between monolithic and microkernel architectures?
  - **A**: Monolithic kernels (Linux) run all system services (drivers, memory, network) in kernel space. Microkernels (MacOS Mach) run only basic functions in kernel space, running drivers as user-space processes.
- **Q**: What happens during a Context Switch?
  - **A**: The CPU stops executing one process, saves its state (registers and memory mapping), and loads the saved state of another process to execute it.

### 3. Advanced Questions
- **Q**: How does the kernel translate physical memory addresses to virtual memory?
  - **A**: Using the MMU (Memory Management Unit) of the CPU and Page Tables, mapping virtual address blocks to actual blocks in physical RAM.
- **Q**: What is the purpose of the `/proc` directory?
  - **A**: It is a virtual filesystem containing dynamic system information and statistics exposed by the kernel (e.g., process states, memory usage).

### 4. Scenario-Based Questions
- **Q**: *"Our server's load average is extremely high, but CPU usage is under 10%. What could be the cause?"*
  - **A**: The processes are likely blocked waiting for disk I/O or network responses. The load average counts processes waiting in the queue, including those in uninterruptible sleep state (waiting for storage).

---

## STEP 7: REAL COMPANY USE CASES

### 1. Netflix (Kernel Tuning for Bandwidth)
Netflix serves petabytes of video data. They customize and tune kernel TCP stack parameters (like read/write buffer sizes and queue lengths) directly inside the OS network driver layer to maximize data throughput on their network interfaces.

### 2. Google (custom gLinux)
Google runs its fleet on a customized version of Debian Linux called gLinux. They compile custom kernels to disable unnecessary hardware drivers, reduce vulnerabilities, and ensure optimal container virtualization performance.

---

## STEP 8: PROJECT

Let's write a shell script to automate kernel and system diagnostics:

```bash
#!/bin/bash
# system_diag.sh - Run basic system diagnostics

echo "=== SYSTEM DIAGNOSTICS ==="
echo "Date: $(date)"
echo "Kernel version: $(uname -r)"
echo "Uptime: $(uptime -p)"
echo "Memory Usage:"
free -h
echo "Root Disk Usage:"
df -h /
echo "=========================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a script that checks if `/etc/os-release` exists and prints the distro name.
2. Read the content of `/proc/meminfo` and extract only the first 3 lines using a CLI tool.
3. List the system architecture type using a flag in the `uname` command.
4. Execute `ls -la` on `/` and identify which directory is a symlink.
5. Retrieve the hostname of your machine using a shell environment variable.

### Debugging Tasks (5)
1. **Scenario**: You run a script `diag.sh` but it says `No such file or directory` even though you see it with `ls`. *Fix*: Ensure the shebang (`#!/bin/bash`) points to a valid shell path on the system.
2. **Scenario**: You run a command and it prints `permission denied` when writing to `/var/log/custom.log`. *Fix*: Run it with `sudo` or grant write permissions to your user group for `/var/log/`.
3. **Scenario**: Your script cannot resolve an environment variable. *Fix*: Ensure the variable was exported using `export VAR_NAME="value"`.
4. **Scenario**: A command outputs error text, and you want to suppress it. *Fix*: Redirect stderr to null using `command 2>/dev/null`.
5. **Scenario**: A background command suspends immediately. *Fix*: Ensure it does not require interactive stdin input; redirect stdin from `/dev/null` if needed.

---

## STEP 10: REVISION NOTES

### Cheat Sheet Commands
- `uname -a`: Print all system information.
- `cat /etc/os-release`: Get Linux distribution details.
- `uptime`: Show how long the system has been running.
- `free -h`: Show free and used memory in human-readable format.
- `df -h`: Show disk space usage.
- `dmesg`: View kernel boot messages and driver logs.
