# Interview Prep: 100 Linux Interview Q&As

This document compiles the most important Linux questions and scenarios asked in modern DevOps, SRE, and Platform Engineering interviews.

---

## 💻 1. Core Architecture & Operations

### Q1: What is the Linux kernel and what are its primary responsibilities?
- **A**: The kernel is the core program of the operating system that runs in privileged mode (Ring 0). It is the bridge between user applications and the physical hardware. Its primary responsibilities include:
  1. **Process Management**: Creating, scheduling, and terminating processes.
  2. **Memory Management**: Allocating RAM and swapping data blocks to disk.
  3. **File System Management**: Storing and retrieving file directories.
  4. **Device Management**: Providing communication drivers for hardware.
  5. **System Calls**: Exposing interfaces for user space programs.

### Q2: What happens step-by-step during the Linux boot process?
- **A**: The boot sequence consists of 5 main stages:
  1. **BIOS / UEFI**: Executes a Power-On Self Test (POST) to inspect hardware configurations and loads the bootloader from the Master Boot Record (MBR) or EFI partition.
  2. **GRUB Bootloader**: Presents the boot menu and loads the chosen kernel image and `initramfs` (initial RAM disk) into memory.
  3. **Kernel Initialization**: Detects hardware drivers, mounts the root filesystem read-only, and initiates the first process.
  4. **Systemd (PID 1)**: The parent of all user-space processes. It reads configuration targets and starts system services in parallel.
  5. **Runlevel/Target Reached**: The system enters the multi-user target state (multi-user.target for CLI or graphical.target for desktop).

### Q3: What is a System Call (syscall)? Give three examples.
- **A**: A system call is a programmatic instruction allowing an application in User Space to request services from the Kernel Space. Examples:
  - `sys_open` (to access a file descriptor).
  - `sys_fork` (to spawn a child process).
  - `sys_write` (to write output data to standard output or a file).

### Q4: Explain the difference between user space and kernel space.
- **A**: User space is the non-privileged memory region where user applications (like Node.js, Python, or shell) run. It is restricted from direct hardware access. Kernel space is the privileged memory region where the core operating system kernel and device drivers execute with full hardware authority.

---

## 📂 2. File Systems & Permissions

### Q5: What is an Inode, and what metadata does it store?
- **A**: An Inode (index node) is a physical data structure on disk representing a file system object. It stores metadata about the file, including:
  - File size in bytes.
  - Device and inode ID number.
  - Owner User ID (UID) and Group ID (GID).
  - File access permissions (rwx).
  - Timestamps (Access time, Modification time, Change time).
  - Pointers to actual data blocks on disk.
  - *Note*: The inode does not store the file name; directories map file names to inode numbers.

### Q6: What happens if a filesystem runs out of inodes but has free disk space?
- **A**: You cannot create new files, directories, or symlinks on that filesystem, and applications trying to write logs will crash with `No space left on device`. This occurs when a system accumulates millions of tiny files (like session cache files).

### Q7: Explain the difference between Hard Links and Soft (Symbolic) Links.
- **A**:
  - **Hard Link**: A direct pointer to the same inode. It shares permissions, size, and data blocks. Deleting the original file does not delete the hard link data. Cannot cross filesystems or point to directories.
  - **Soft Link (Symlink)**: A separate file that stores the text path pointing to another file. Deleting the original file breaks the symlink. Can cross filesystems and point to directories.

### Q8: What does the command `chmod +t /shared` accomplish?
- **A**: It sets the **sticky bit** on the `/shared` directory. When set, only the file owner, directory owner, or root user can delete or rename files inside that directory, even if other users have write access (e.g. `/tmp` uses the sticky bit).

### Q9: What are SUID and SGID permissions?
- **A**:
  - **SUID (Set Owner User ID)**: When set on an executable, the process runs with the permissions of the file owner (usually root) instead of the user executing it (e.g., `/usr/bin/passwd`).
  - **SGID (Set Group ID)**: When set on an executable, the process runs with the permissions of the file's group. When set on a directory, new files created inside inherit the parent directory's group ownership automatically.

---

## ⚙️ 3. Process Management & Systemd

### Q10: What is a Zombie Process, and how do you resolve it?
- **A**: A zombie process (state `Z` in `ps`) is a process that has completed execution but remains in the system process table because its parent process has not read its exit status code using `wait()`. You cannot kill a zombie with `kill -9` because it is already dead. To resolve it, kill the parent process or restart the parent service to let PID 1 clean it up.

### Q11: Explain the difference between Orphan and Zombie processes.
- **A**:
  - **Orphan**: A process whose parent has terminated while the child is still running. The kernel orphans it to PID 1 (`systemd`), which adopts and manages it.
  - **Zombie**: A process that is dead, but its entry remains in the process table waiting for its parent to read its exit code.

### Q12: What is "Niceness" in process scheduling?
- **A**: Niceness is a value from `-20` (highest priority) to `19` (lowest priority) that influences how the kernel scheduler prioritizes a process for CPU execution. A nice value of `19` is "very nice" to other processes, yielding CPU cycles. Negative values require root privileges.

### Q13: How do you find the process ID holding port 8080 active?
- **A**: Run `sudo ss -tulpn | grep 8080` or `sudo lsof -i :8080`.

---

## 🌐 4. Networking & Troubleshooting

### Q14: How do you trace packet drop hops on the network?
- **A**: Use `traceroute <destination>` (routes packets using increasing TTLs) or `mtr <destination>` (My Traceroute, which combines ping and traceroute for live statistics).

### Q15: What is the difference between `/etc/hosts` and `/etc/resolv.conf`?
- **A**:
  - `/etc/hosts`: A local static text file mapping IP addresses directly to hostnames. It takes precedence over DNS queries by default.
  - `/etc/resolv.conf`: Declares the IP addresses of external DNS nameservers (resolvers) that the system should query to resolve hostnames.

### Q16: How do you check if a remote server is listening on port 443 without using telnet?
- **A**: Run `nc -zv <remote_ip> 443` or `curl -I https://<remote_ip>`.

### Q17: What does the load average output in the `uptime` command represent?
- **A**: It shows the average number of processes in a runnable or uninterruptible sleep state (waiting for CPU or disk I/O) over the last 1, 5, and 15 minutes. On a 4-core system, a load average above 4.0 indicates cpu or storage congestion.

---

## 🛡️ 5. Practical Scenario Questions

### Q18: *"Our Nginx container is running, but CPU load average is at 15.0 on a 2-core machine, and I/O wait is extremely high. How do you troubleshoot?"*
- **A**: High I/O wait indicates the CPU is blocked waiting for disk read/write operations. 
  1. Run `iotop` to identify which processes are consuming disk read/write bandwidth.
  2. Check disk activity using `iostat -xz 1`.
  3. Verify if log rotation failed, causing logs to grow into gigabytes, or if Nginx is writing excessive error logs.

### Q19: *"A script is supposed to run every day at 1 AM via cron, but it never executes. How do you troubleshoot this?"*
- **A**:
  1. Inspect cron logs: `grep -i cron /var/log/syslog`.
  2. Ensure the cron daemon is active: `systemctl status cron`.
  3. Verify absolute paths are used inside the script; cron does not inherit your user’s `$PATH`.
  4. Ensure the script has executable permissions: `chmod +x /path/to/script.sh`.
  5. Check if the crontab syntax is correct.

### Q20: *"An application is running out of memory. How do you verify if the Linux kernel killed it?"*
- **A**: Query the kernel ring buffer logs: `dmesg -T | grep -i oom` or check system syslog files `/var/log/syslog` for "Out of memory" messages indicating the kernel OOM killer terminated the PID.
