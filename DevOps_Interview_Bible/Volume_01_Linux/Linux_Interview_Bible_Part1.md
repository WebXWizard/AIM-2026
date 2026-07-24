# 📘 DevOps Interview Bible - Volume 1: Linux (Part 1: Q1 to Q50)

> **Domain:** Linux Operating System Administration & Architecture  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** Questions 1 - 50 (Architecture, File System, Permissions, Process & Memory Management, Systemd & Services)

---

## 📑 Table of Contents (Part 1)
- [Section 1: Linux Architecture & Kernel Fundamentals (Q1 - Q10)](#section-1-linux-architecture--kernel-fundamentals-q1---q10)
- [Section 2: Linux Boot Process & Init Systems (Q11 - Q15)](#section-2-linux-boot-process--init-systems-q11---q15)
- [Section 3: File System, Inodes & Link Management (Q16 - Q28)](#section-3-file-system-inodes--link-management-q16---q28)
- [Section 4: User, Group & Permission Management (Q29 - Q38)](#section-4-user-group--permission-management-q29---q38)
- [Section 5: Process, Thread & Memory Management (Q39 - Q50)](#section-5-process-thread--memory-management-q39---q50)

---

## Section 1: Linux Architecture & Kernel Fundamentals (Q1 - Q10)

### Q1: What is the Linux Kernel, and what are its core responsibilities?
**Answer:**
The Linux Kernel is the core program of the OS that acts as a secure bridge between hardware resources (CPU, Memory, Disk, Network devices) and user space applications.

**Core Responsibilities:**
1. **Process Management:** Scheduling tasks across CPU cores using the Completely Fair Scheduler (CFS).
2. **Memory Management:** Managing virtual memory, paging, swap space, and handling OOM (Out Of Memory) conditions.
3. **Device Driver Management:** Providing a uniform interface for hardware devices.
4. **System Calls Interface (Syscalls):** Offering safe access to kernel functions for user applications (e.g. `read()`, `write()`, `fork()`, `execve()`).
5. **Network Stack & Security:** Managing network sockets, packet filtering (netfilter/iptables), and namespace isolation.

---

### Q2: What is the difference between User Space and Kernel Space?
**Answer:**
Linux enforces a strict hardware-assisted memory isolation model using CPU protection rings (Ring 0 and Ring 3):

```text
+-------------------------------------------------------------+
|                      USER SPACE (Ring 3)                     |
|  [ Nginx ]   [ Node.js App ]   [ Docker CLI ]   [ Bash ]   |
+-------------------------------------------------------------+
                              | System Calls (e.g. open, read, socket)
                              v
+-------------------------------------------------------------+
|                     KERNEL SPACE (Ring 0)                    |
|  [ Process Scheduler ] [ Virtual Memory ] [ Drivers ] [ Net ] |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                        HARDWARE                             |
|              [ RAM ]   [ CPU ]   [ SSD/Disk ]   [ NIC ]     |
+-------------------------------------------------------------+
```

* **Kernel Space (Ring 0):** Unrestricted access to CPU instructions, physical memory addresses, and raw hardware. Only the Linux kernel runs here.
* **User Space (Ring 3):** Restricted sandbox where user applications run. Cannot directly access hardware; must execute **System Calls** to request kernel services.

---

### Q3: What is a System Call (Syscall) and how do applications invoke it?
**Answer:**
A system call is a controlled entry point into the kernel space executed by a user program. When an application needs to read a file (`read`), create a socket (`socket`), or spawn a process (`clone`), it triggers a software interrupt or CPU instruction (`syscall` on x86_64) transitioning CPU execution from Ring 3 to Ring 0.

**Key Commands to trace syscalls:**
```bash
# Trace system calls executed by a command
strace -c ls -l

# Trace specific network-related system calls on a running process PID 1234
strace -e trace=network,open,read -p 1234
```

---

### Q4: Explain the Linux Filesystem Hierarchy Standard (FHS).
**Answer:**
Linux organizes files in a single root tree `/`. Key directories include:

* `/bin` & `/sbin`: Essential system binaries for all users (`/bin`) and root/admin commands (`/sbin`).
* `/etc`: System-wide configuration files (e.g. `/etc/nginx/nginx.conf`, `/etc/fstab`, `/etc/passwd`).
* `/var`: Variable data files like log files (`/var/log`), mail queues, and web data (`/var/www`).
* `/proc`: Pseudo filesystem exposing live kernel and process metrics (`/proc/cpuinfo`, `/proc/meminfo`, `/proc/<PID>/`).
* `/sys`: Pseudo filesystem exposing kernel device driver state and cgroups.
* `/tmp`: Temporary files cleared upon reboot.
* `/dev`: Device files representing hardware (e.g., `/dev/sda`, `/dev/null`, `/dev/urandom`).

---

### Q5: What is `/proc` directory and why is it critical for DevOps monitoring?
**Answer:**
`/proc` is a **virtual/pseudo filesystem** generated in RAM dynamically by the Linux Kernel. It contains zero bytes on physical disk. It exposes kernel data structures to user space in plaintext.

**Key Monitoring Files in `/proc`:**
```bash
cat /proc/cpuinfo         # Detailed CPU architecture info
cat /proc/meminfo         # RAM, Swap, Buffer, Cache breakdown
cat /proc/loadavg         # System load average (1m, 5m, 15m)
cat /proc/net/dev         # Network interface packet counters
cat /proc/sys/net/ipv4/ip_forward  # Packet forwarding status
cat /proc/1234/cmdline    # Command line used to start process PID 1234
cat /proc/1234/limits     # Resource limits (fd, memory) for PID 1234
```

---

### Q6: What is `/dev/null`, `/dev/zero`, and `/dev/urandom`?
**Answer:**
These are special character device files managed by the kernel:

1. `/dev/null` (**The Black Hole**): Discards all data written to it. Used to silence unwanted command output.
   ```bash
   curl https://example.com > /dev/null 2>&1
   ```
2. `/dev/zero` (**Zero Generator**): Produces continuous null bytes (`\0`). Used for creating blank file images or benchmarking.
   ```bash
   # Create a 1GB zero-filled file
   dd if=/dev/zero of=/tmp/1gb_file bs=1M count=1000
   ```
3. `/dev/urandom` (**Non-blocking Cryptographic Random Generator**): Provides random seed bytes for generating SSH keys, passwords, and tokens.

---

### Q7: What is the difference between monolithic kernel and microkernel? Where does Linux fit?
**Answer:**
* **Monolithic Kernel (Linux):** All core kernel services (networking, file system drivers, process scheduling, memory allocation) execute inside a single monolithic memory space (Ring 0). This provides maximum performance and high speed.
* **Microkernel (e.g. Mach/Minix):** Keeps only basic IPC and scheduling in kernel space; runs device drivers and filesystems as isolated user space programs. More resilient to driver crashes, but slower due to context switching overhead.
* *Note:* Linux is a **modular monolithic kernel** — it runs in a single address space but can load/unload Kernel Modules (`.ko` files) dynamically at runtime without rebooting.

---

### Q8: How do you inspect and manage Kernel Modules?
**Answer:**
Kernel modules allow adding support for hardware, filesystems, or firewall rules on the fly.

```bash
# List all currently loaded kernel modules
lsmod

# Display information about a specific module (e.g., overlay for Docker)
modinfo overlay

# Dynamically load a kernel module
sudo modprobe overlay

# Remove a kernel module
sudo modprobe -r overlay
```

---

### Q9: What is Kernel Panic and how do you troubleshoot it?
**Answer:**
A **Kernel Panic** is an unrecoverable fatal safety state triggered when the kernel encounters a critical error (e.g., corrupted kernel memory, missing root filesystem driver during boot, broken hardware).

**Troubleshooting Steps:**
1. Boot into **Single User Mode / Rescue Mode** via GRUB loader.
2. Inspect kernel crash logs using `dmesg` or `/var/log/kdump/` (if `kdump` is configured).
3. Verify `/etc/fstab` for invalid device UUID mounts.
4. Check recent kernel updates or incompatible third-party kernel driver modules.

---

### Q10: What is Sysctl (`/etc/sysctl.conf`) and how is it used in DevOps tuning?
**Answer:**
`sysctl` is used to inspect and modify Linux kernel parameters at runtime.

**Common Production DevOps Sysctl Optimizations:**
```bash
# Apply sysctl settings live without reboot
sudo sysctl -p

# Enable IP forwarding (Required for Kubernetes/Docker routing)
sysctl -w net.ipv4.ip_forward=1

# Protect against SYN flood DDoS attacks
sysctl -w net.ipv4.tcp_syncookies=1

# Reduce aggressive swap usage (Swappiness: 0-100, default 60, recommended 10 for DB servers)
sysctl -w vm.swappiness=10

# Increase maximum file descriptors system-wide
sysctl -w fs.file-max=2097152
```

---

## Section 2: Linux Boot Process & Init Systems (Q11 - Q15)

### Q11: Explain the 6 Stages of the Linux Boot Process in detail.
**Answer:**

```text
[ 1. BIOS/UEFI ] ---> [ 2. MBR/GRUB ] ---> [ 3. Kernel Load ]
                             |
                             v
[ 6. Runlevel/Target ] <-- [ 5. Systemd/Init ] <-- [ 4. Initramfs ]
```

1. **BIOS / UEFI:** Performs POST (Power-On Self-Test), initializes hardware, and identifies the boot device (Disk, NVMe, Network).
2. **MBR / GRUB Bootloader:** MBR reads sector 0. **GRUB 2** (Grand Unified Bootloader) presents boot options, loads kernel image (`vmlinuz`) and initramfs into RAM.
3. **Kernel Initialization:** Kernel decompresses itself, initializes CPU/Memory, mounts root filesystem in read-only mode.
4. **Initramfs (Initial RAM Filesystem):** Temporary root filesystem in RAM containing necessary storage drivers (e.g. NVMe, RAID, LVM drivers) required to mount the real root disk `/`.
5. **Init / Systemd (PID 1):** The root parent process of the system (PID 1) executes `/sbin/init` or `/lib/systemd/systemd`.
6. **Default Target / Runlevel:** Systemd brings up services matching the default target (`multi-user.target` or `graphical.target`).

---

### Q12: What is PID 1 and why is it special in Linux and Docker containers?
**Answer:**
**PID 1** (Systemd or Init) is the very first user space process started by the kernel.

**Special Responsibilities of PID 1:**
1. **Adopting Orphan Processes:** When a parent process dies before its child, PID 1 adopts the child process and reaps its exit status when it terminates to prevent **Zombie processes**.
2. **Signal Handling:** PID 1 ignores default termination signals (`SIGINT`, `SIGTERM`) unless explicit handlers are registered.
3. **Container Impact:** In Docker, if your application runs as PID 1 without an init system (like `tini` or `dumb-init`), it will fail to reap zombies and ignore graceful stop signals sent by `docker stop`.

---

### Q13: Compare SysVinit vs Systemd. Why did Systemd win?
**Answer:**
* **SysVinit (Old):** Sequential shell-script execution (`/etc/init.d/`). Slow startup, no native dependency ordering, difficult process tracking.
* **Systemd (Modern Standard):**
  * **Parallel Service Execution:** Boots services concurrently.
  * **Socket Activation:** Listens on network ports before starting services to speed up startup.
  * **Cgroups Process Tracking:** Groups process trees into cgroups so child processes cannot escape service shutdown.
  * **Unified Logging:** Centralized binary logging via `journalctl`.

---

### Q14: How do you create a custom Systemd Service for a DevOps application?
**Answer:**
Create a unit file at `/etc/systemd/system/myapp.service`:

```ini
[Unit]
Description=My DevOps Express Node.js Service
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=devopsuser
WorkingDirectory=/var/www/myapp
ExecStart=/usr/bin/node /var/www/myapp/server.js
Restart=always
RestartSec=5
Environment=NODE_ENV=production PORT=5000
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```

**Commands to reload and manage service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now myapp
sudo systemctl status myapp
```

---

### Q15: What are Systemd Targets and how do you change them?
**Answer:**
Targets replace traditional SysVinit runlevels:

* `multi-user.target` (Equivalent to Runlevel 3): Non-graphical multi-user CLI mode (Default for headless cloud servers).
* `graphical.target` (Equivalent to Runlevel 5): Full GUI mode.
* `rescue.target` (Equivalent to Runlevel 1): Single-user maintenance mode.

```bash
# Check current default target
systemctl get-default

# Set default target to multi-user CLI
sudo systemctl set-default multi-user.target

# Change target immediately without rebooting
sudo systemctl isolate rescue.target
```

---

## Section 3: File System, Inodes & Link Management (Q16 - Q28)

### Q16: What is an Inode in Linux? What information does it store?
**Answer:**
An **Inode (Index Node)** is a 128 or 256-byte data structure on disk that stores metadata about a file.

**What an Inode STORES:**
* File Size
* File Permissions (rwx) & Attributes
* File Owner (UID) and Group (GID)
* Timestamps: **atime** (Access), **mtime** (Modify), **ctime** (Change)
* Link count (Number of hard links pointing to this inode)
* Pointer to physical disk blocks where file contents reside

**What an Inode DOES NOT STORE:**
* The actual **file name** or folder directory path (File names are mapped to Inode numbers in directory blocks).

```bash
# Inspect Inode number of a file
ls -i /etc/passwd
# Output: 131234 /etc/passwd

# Check free inode usage on mounted filesystems
df -i
```

---

### Q17: Real-world Scenario: `df -h` shows disk space available, but "No space left on device" error occurs. Why?
**Answer:**
**Root Cause: Inode Exhaustion.**
The filesystem has run out of available **Inodes**, even though storage block space (`df -h`) is available. This typically happens when millions of tiny files (like uncleaned mail queues, session files, or small log files) are created.

**Resolution Commands:**
```bash
# 1. Check inode consumption
df -i

# 2. Find directories containing the highest number of small files
find /var/spool/ -xdev -printf '%h\n' | sort | uniq -c | sort -nr | head -n 10

# 3. Safely remove millions of old session files
find /var/tmp/sessions/ -type f -mtime +7 -delete
```

---

### Q18: What is the difference between Hard Links and Soft Links (Symlinks)?
**Answer:**

```text
[ Hard Link ] ---> Points directly to Inode 12345 <--- [ Original File ]
                                                           |
[ Soft Link ] ---> Points to File Name ("/app/file.txt") ---+
```

| Feature | Hard Link | Soft Link (Symlink) |
| :--- | :--- | :--- |
| **Inode Number** | Same Inode as original file | Unique Inode |
| **Cross-Filesystem** | Cannot span across different filesystems | Can cross filesystem boundaries |
| **Directories** | Cannot link to directories | Can link to directories |
| **Original File Deleted** | Content remains intact as long as link count > 0 | Soft link breaks (dangling link) |

**Creation Commands:**
```bash
# Create Hard Link
ln /app/config.txt /app/config_hard.txt

# Create Soft Link
ln -s /app/config.txt /app/config_soft.txt
```

---

### Q19: Explain File Timestamps: `atime`, `mtime`, and `ctime`.
**Answer:**
* **`atime` (Access Time):** Last time the file content was **read** (e.g. via `cat`, `grep`, or script execution).
* **`mtime` (Modification Time):** Last time the file **content** was modified/written to.
* **`ctime` (Change Time):** Last time the file **metadata/inode** was updated (e.g. changing permissions `chmod`, owner `chown`, or moving file).

```bash
# View all 3 timestamps using stat
stat /etc/hosts
```

---

### Q20: How do `noatime` and `relatime` mount options boost database disk performance?
**Answer:**
By default, whenever a file is read, Linux performs a write operation to disk to update `atime`. On high-performance database servers (e.g. PostgreSQL, MySQL), reading data millions of times causes excessive unnecessary disk writes.

* **`noatime`:** Disables access time updates completely.
* **`relatime`:** Updates `atime` only if `mtime` is newer than `atime` or if more than 24 hours have passed.

**Configuration in `/etc/fstab`:**
```text
UUID=xxxx-xxxx-xxxx  /var/lib/postgresql  ext4  defaults,noatime  0  2
```

---

### Q21: What are File Descriptors (FD)? Explain `0`, `1`, and `2`.
**Answer:**
In Linux, "Everything is a file". When a process opens a file, socket, or pipe, the kernel assigns an integer called a **File Descriptor (FD)**.

* **FD 0 (stdin):** Standard Input (Keyboard / Data Stream).
* **FD 1 (stdout):** Standard Output (Normal terminal output).
* **FD 2 (stderr):** Standard Error (Error messages).

**Redirection Examples:**
```bash
# Redirect both stdout and stderr to log file
./app.sh > app.log 2>&1

# Silence stderr completely
./app.sh 2> /dev/null
```

---

### Q22: How do you check which process is holding a deleted file open and occupying disk space?
**Answer:**
When a file is deleted with `rm`, its inode directory link is removed. However, if a running application (like Nginx or Java) still has an open file descriptor pointing to it, the disk space is **NOT freed** until the process stops or closes the descriptor.

**Troubleshooting Commands:**
```bash
# Find deleted files held by open processes
sudo lsof +L1

# Alternative search via /proc
sudo ls -l /proc/*/fd/* | grep "(deleted)"

# Truncate the file descriptor to free space without restarting process PID 5678 and FD 4
echo "" > /proc/5678/fd/4
```

---

### Q23: Explain File Permissions in Linux (`rwx` octal notation).
**Answer:**
Permissions apply to **User (u)**, **Group (g)**, and **Others (o)**:

| Symbol | Permission | Numeric Value | Description |
| :--- | :--- | :---: | :--- |
| **r** | Read | 4 | Read file content / List directory files |
| **w** | Write | 2 | Modify file content / Create-Delete files in directory |
| **x** | Execute | 1 | Execute binary/script / Enter (`cd`) directory |

```bash
# Example: chmod 755 script.sh
# User: 4+2+1 = 7 (rwx)
# Group: 4+0+1 = 5 (r-x)
# Others: 4+0+1 = 5 (r-x)
chmod 755 script.sh
```

---

### Q24: What is `umask` and how is the default file creation permission calculated?
**Answer:**
`umask` (User Mask) defines default permissions subtracted when new files or directories are created.

* **Base Max File Permission:** `666` (`rw-rw-rw-`) — Files are non-executable by default.
* **Base Max Directory Permission:** `777` (`rwxrwxrwx`).

**Calculation Example:**
If `umask` is `022`:
* New File Permission = `666` - `022` = `644` (`rw-r--r--`).
* New Directory Permission = `777` - `022` = `755` (`rwxr-xr-x`).

---

### Q25: What are Special Permissions: `SUID`, `SGID`, and `Sticky Bit`?
**Answer:**

1. **SUID (Set User ID - Numeric 4000):** File executes with the privileges of the file **owner**, not the user running it (e.g. `/usr/bin/passwd`).
   ```bash
   chmod u+s /usr/bin/custom_tool   # Displays as -rwsr-xr-x
   ```
2. **SGID (Set Group ID - Numeric 2000):** Files created inside a directory inherit the **group ownership** of the parent directory.
   ```bash
   chmod g+s /shared/folder         # Displays as -rwxr-sr-x
   ```
3. **Sticky Bit (Numeric 1000):** Prevents users from deleting or renaming files owned by others inside a shared directory (e.g. `/tmp`).
   ```bash
   chmod +t /shared/tmp_dir         # Displays as -rwxrwxrwt
   ```

---

### Q26: What are POSIX ACLs (Access Control Lists) and when do you use them?
**Answer:**
Standard Linux permissions allow assigning rights to only ONE user and ONE group. **ACLs** allow granting custom granular permissions to multiple specific users or groups on a single file/directory.

```bash
# Grant user 'john' read-write permissions on app.log without changing main file owner
setfacl -m u:john:rw app.log

# View current ACL permissions
getfacl app.log

# Remove ACLs
setfacl -x u:john app.log
```

---

### Q27: What is the difference between `chown`, `chgrp`, and `chmod`?
**Answer:**
* `chown`: Changes the file **User Owner** (and optionally Group).
  ```bash
  chown devops:webgroup application.py
  ```
* `chgrp`: Changes ONLY the file **Group Owner**.
  ```bash
  chgrp webgroup application.py
  ```
* `chmod`: Changes file **Access Permissions** (`rwx`).
  ```bash
  chmod 600 application.py
  ```

---

### Q28: How do you make a file immutable in Linux so even `root` cannot delete or edit it?
**Answer:**
Use extended file attributes with `chattr`.

```bash
# Make file immutable (+i)
sudo chattr +i /etc/resolv.conf

# Verify attributes
lsattr /etc/resolv.conf
# Output: ----i--------- /etc/resolv.conf

# Test deletion (Fails even for root!)
rm -f /etc/resolv.conf
# Output: Operation not permitted

# Remove immutable flag
sudo chattr -i /etc/resolv.conf
```

---

## Section 4: User, Group & Permission Management (Q29 - Q38)

### Q29: What are `/etc/passwd`, `/etc/shadow`, and `/etc/group` files?
**Answer:**
* `/etc/passwd`: Publicly readable list of user accounts, UID, GID, home directory, and default shell.
  ```text
  jenkins:x:1001:1001:Jenkins CI User:/var/lib/jenkins:/bin/bash
  ```
* `/etc/shadow`: Restricted file (readable only by root) containing encrypted salted password hashes and password expiration policies.
* `/etc/group`: Contains group definitions and group memberships.

---

### Q30: How do you add a system user without login access for running a background daemon?
**Answer:**
System daemons (like Nginx, Redis, Prometheus) should never have shell access for security hardening.

```bash
# Create a system user without home directory (-M) and shell disabled (-s /sbin/nologin)
sudo useradd -r -s /sbin/nologin -M prometheus
```

---

### Q31: How do you grant a user `sudo` privileges safely without asking for password in scripts?
**Answer:**
Edit `/etc/sudoers` securely using `visudo`:

```bash
sudo visudo
```

Add configuration entry at the end:
```text
# Allow user 'deployer' to execute systemctl restart nginx without password prompt
deployer ALL=(ALL) NOPASSWD: /bin/systemctl restart nginx
```

---

### Q32: What is the difference between `su - username` and `su username`?
**Answer:**
* `su username` (Non-login shell): Switches user context but **retains the current environment variables**, working directory, and PATH of the original user.
* `su - username` (Login shell): Switches user and **reinitializes a clean environment**, loading the target user's `~/.bashrc`, `~/.bash_profile`, `PATH`, and changing working directory to target user's home directory.

---

### Q33: How do you lock or disable a user account in Linux immediately?
**Answer:**
```bash
# Lock password of user 'john'
sudo usermod -L john

# Expire user account immediately
sudo chage -E 0 john

# Unlock user account
sudo usermod -U john
```

---

### Q34: How do you list all active user sessions currently logged into the server?
**Answer:**
```bash
# Show who is logged in and what they are executing
w

# Show logged in users
who

# Show history of last user logins
last -n 10
```

---

### Q35: How do you force a user to change their password upon their next login?
**Answer:**
```bash
sudo chage -d 0 username
```

---

### Q36: How do you set resource limits (RAM, CPU, open files) per user?
**Answer:**
Resource limits are defined in `/etc/security/limits.conf`:

```text
# Limit max open files for user 'jenkins'
jenkins    soft    nofile    65536
jenkins    hard    nofile    1048576

# Limit max processes for all users in 'developers' group
@developers hard    nproc     2048
```

---

### Q37: What is `sudo` vs `su`? Why is `sudo` preferred in enterprise DevOps environments?
**Answer:**
* `su` (Switch User): Requires sharing the root password with team members. No audit trail of individual actions.
* `sudo` (Superuser Do): Allows users to run root commands using **their own personal password**. Provides a centralized audit log in `/var/log/auth.log` or `/var/log/secure`.

---

### Q38: How do you audit commands executed via `sudo`?
**Answer:**
Inspect security authentication logs:

```bash
# Debian / Ubuntu
grep 'COMMAND=' /var/log/auth.log

# RHEL / CentOS / Rocky Linux
grep 'COMMAND=' /var/log/secure
```

---

## Section 5: Process, Thread & Memory Management (Q39 - Q50)

### Q39: What is a Process and what are Process States in Linux?
**Answer:**
A process is an active instance of an executing program with allocated memory and system resources.

**Process States:**
* **R (Running / Runnable):** Executing on CPU or waiting in run queue.
* **S (Interruptible Sleep):** Waiting for an event/resource (e.g. I/O or network socket).
* **D (Uninterruptible Sleep):** Waiting for direct disk/hardware I/O. Cannot be killed with `kill -9` until I/O completes!
* **Z (Zombie):** Terminated process whose parent has not yet read its exit status (`waitpid`).
* **T (Stopped):** Suspended by signal (`SIGSTOP` or Ctrl+Z).

---

### Q40: What is a Zombie Process and how do you fix it?
**Answer:**
A **Zombie Process** is a process that has completed execution but still retains an entry in the Process Table. It consumes 0 CPU and 0 RAM, but consumes a **PID slot**.

```text
[ Child Process Exits ] ---> Sends SIGCHLD signal ---> [ Parent Process ]
                                                            |
                                      Fails to execute waitpid()
                                                            |
                                                            v
                                                  [ Zombie Process Remains ]
```

**How to Fix:**
1. You **CANNOT kill a zombie process directly** with `kill -9` (because it is already dead!).
2. Send `SIGCHLD` signal to the parent process to prompt it to reap the zombie:
   ```bash
   kill -s SIGCHLD <PARENT_PID>
   ```
3. If the parent process is buggy and ignores `SIGCHLD`, kill the **parent process**. PID 1 will adopt the zombie and clean it up immediately.

---

### Q41: What is an Orphan Process?
**Answer:**
An **Orphan Process** is a running child process whose parent process was terminated before the child finished.
In Linux, orphan processes are automatically adopted by **PID 1 (init/systemd)**, which reaps them gracefully upon completion.

---

### Q42: Explain System Load Average (`1min`, `5min`, `15min`) from `uptime` or `top`.
**Answer:**
Load average measures the average number of processes in **Runnable state (R)** or **Uninterruptible Disk I/O Sleep state (D)** queued for the CPU over 1, 5, and 15 minute intervals.

**How to Interpret Load Average:**
* Divide the load average number by the total number of **CPU cores** (`nproc`).
* **Single Core CPU:**
  * Load = `1.0`: CPU is at 100% capacity.
  * Load = `3.0`: CPU is bottlenecked; 2 processes are constantly waiting in queue.
* **8-Core CPU:**
  * Load = `8.0`: CPU cores are fully utilized at 100%. Healthy.
  * Load = `16.0`: CPU is overloaded by 200%.

---

### Q43: What is the difference between `kill`, `pkill`, and `killall`?
**Answer:**
* `kill <PID>`: Sends a signal to a specific process by its **Process ID (PID)**.
  ```bash
  kill -15 1234
  ```
* `pkill <pattern>`: Sends a signal to processes matching a **name pattern or criteria**.
  ```bash
  pkill -9 -u jenkins node
  ```
* `killall <name>`: Kills **all processes** matching the exact name.
  ```bash
  killall nginx
  ```

---

### Q44: What are the most critical Linux Signals to know?
**Answer:**

| Signal Name | Number | Function | Catchable / Overrideable? |
| :--- | :---: | :--- | :---: |
| **SIGHUP** | 1 | Reload configuration without restarting process | Yes |
| **SIGINT** | 2 | Interrupt from keyboard (Ctrl + C) | Yes |
| **SIGTERM** | 15 | Graceful termination signal (Default for `kill`) | Yes |
| **SIGKILL** | 9 | Forceful immediate termination by kernel | **NO** |
| **SIGSTOP** | 19 | Pause/Suspend process execution | **NO** |

*Best Practice:* Always send `SIGTERM (15)` first to allow the app to flush logs and close DB connections. Use `SIGKILL (9)` only as a last resort.

---

### Q45: What is Out Of Memory (OOM) Killer in Linux?
**Answer:**
When physical RAM and Swap are 100% exhausted, the kernel invokes the **OOM Killer** (`mm/oom_kill.c`) to prevent a total system kernel panic.
It calculates an `oom_score` for every process based on RAM usage percentage and run duration, and sends `SIGKILL (9)` to the process with the highest score.

**How to view OOM Killer events:**
```bash
dmesg -T | grep -i "oom-killer"
# Or search syslog
grep -i "killed process" /var/log/syslog
```

---

### Q46: How do you protect a critical process (like Database or Nginx) from OOM Killer?
**Answer:**
Adjust the process `oom_score_adj` value between `-1000` (Never kill) and `+1000` (Kill first):

```bash
# Protect PostgreSQL PID 1234 from OOM Killer
echo -1000 | sudo tee /proc/1234/oom_score_adj
```

---

### Q47: What is the difference between Buffers and Cached Memory in `free -m`?
**Answer:**

```bash
free -h
#              total        used        free      shared  buff/cache   available
# Mem:          15Gi       4.2Gi       2.1Gi       120Mi       8.7Gi       10.5Gi
```

* **Buffers:** Temporary memory buffer for raw **disk blocks** (metadata, write operations waiting to flush to disk).
* **Cached Memory:** RAM used to store recently read **file page contents** (Page Cache). If an app needs RAM, the kernel reclaims `buff/cache` memory instantly without latency.
* **Available Memory:** The true estimate of memory available for starting new applications without swapping.

---

### Q48: What is Swap Space? What is Swappiness?
**Answer:**
* **Swap Space:** A designated area on a disk (partition or file) used when physical RAM is full. The kernel moves inactive memory pages to disk.
* **`vm.swappiness`:** A kernel parameter (0 to 100) controlling how aggressively the kernel swaps memory pages to disk.
  * `swappiness = 60`: Default general balance.
  * `swappiness = 10`: Recommended for production databases/Kubernetes nodes to prevent disk I/O performance degradation.

```bash
# Check current swappiness value
cat /proc/sys/net/ipv4/ip_forward
cat /proc/sys/vm/swappiness

# Create a 2GB Swap file on the fly
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

### Q49: How do you inspect real-time process CPU and Memory usage?
**Answer:**
```bash
# Interactive real-time process viewer
htop

# Batch mode top sorted by Memory usage
top -b -o %MEM -n 1 | head -n 20

# List top 5 CPU consuming processes using ps
ps aux --sort=-%cpu | head -n 6

# List top 5 Memory consuming processes using ps
ps aux --sort=-%mem | head -n 6
```

---

### Q50: What is Nice value and Process Priority?
**Answer:**
Linux process priority ranges from **-20 (Highest Priority)** to **19 (Lowest Priority)**. The default nice value is `0`.

```bash
# Launch a background backup script with lowest CPU priority (nice 19)
nice -n 19 ./backup.sh

# Change priority of an already running process PID 4321 to high priority (-10)
renice -n -10 -p 4321
```
