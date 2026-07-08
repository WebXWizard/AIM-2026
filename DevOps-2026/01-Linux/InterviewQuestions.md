# ❓ Chapter 1 Interview Questions: Linux Mastery

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the inode and what metadata does it store?
**Answer**: An index node (inode) is a data structure on UNIX/Linux filesystems that stores metadata about a filesystem object (file or directory).
It stores:
* File size in bytes.
* Device ID.
* User ID (UID) of the file owner.
* Group ID (GID) of the file.
* File permissions (read, write, execute).
* Timestamps (access, modification, change).
* Pointers to disk blocks storing the actual content.
* **Note**: It does *not* store the filename. The filename is mapped to the inode number within a directory lookup table.

#### Q2. Explain the difference between a Hard Link and a Soft Link (Symlink).
**Answer**:
* **Hard Link**: A directory entry pointing directly to the same inode as the source file. Deleting the source file does not break a hard link because the data remains accessible via the hard link's inode connection. It cannot link directories or cross separate disk filesystems.
* **Soft Link (Symlink)**: A shortcut file containing a text path pointing to the source file. Deleting the source file breaks the symlink (leaving it "dangling"). It can link directories and cross filesystem boundaries.

---

### B. Intermediate Level

#### Q3. Explain the difference between `SIGTERM` (15) and `SIGKILL` (9).
**Answer**:
* **`SIGTERM` (Signal Terminate)**: The default signal sent to terminate a process. It is a graceful request. The process catches the signal, triggers shutdown handler routines, closes database connections, releases file locks, cleans up temporary files, and exits cleanly.
* **`SIGKILL` (Signal Kill)**: A force-termination signal. The kernel immediately terminates the process execution thread. The process cannot catch, ignore, or handle this signal, which can leave databases corrupted or files locked.

#### Q4. What is the Out-Of-Memory (OOM) Killer and how does it prioritize processes?
**Answer**: The OOM Killer is a Linux kernel subsystem that prevents system crashes when physical memory is fully exhausted. It selects a process and terminates it to free up memory pages. It calculates an OOM score (`/proc/<PID>/oom_score`) based on:
* The percentage of RAM consumed by the process.
* The length of time the process has been running (younger processes are prioritized).
* Process priority configurations (`nice` values).
* SRE adjustments via `/proc/<PID>/oom_score_adj`.

---

### C. Advanced Level

#### Q5. Explain how Linux Namespaces and Control Groups (cgroups) form the foundation of Docker containers.
**Answer**: Containers are not virtual machines; they are standard processes isolated by the kernel.
* **Namespaces** isolate what a process can **see**:
  * `PID`: isolates process lists (process inside thinks it is PID 1).
  * `NET`: isolates network routing, ports, and interfaces.
  * `MNT`: isolates filesystem mount points.
  * `IPC`: isolates shared memory namespaces.
  * `UTS`: isolates hostnames.
* **Control Groups (cgroups)** limit what a process can **use**:
  * It sets constraints on maximum CPU shares, RAM allocations, disk I/O, and networking bandwidth, preventing a single container from starving host resources.

#### Q6. A file is deleted using `rm`, but the disk space is not freed up. Why does this happen and how do you resolve it?
**Answer**:
* **Why**: The file's inode links were deleted, but a running process still has a file descriptor open for that file. The kernel keeps the blocks allocated on disk until the process closes the file handle.
* **How to identify**: Run `lsof +L1` or `lsof | grep deleted` to find the process ID (PID) holding the file open.
* **How to fix**:
  1. Restart the service holding the file: `sudo systemctl restart <service>`.
  2. If the service cannot be restarted, clear the file content without closing the file descriptor:
     ```bash
     echo "" > /proc/<PID>/fd/<FD-NUMBER>
     ```

---

### D. HR & Scenario Level

#### Q7. A developer tells you "My app script works locally but fails on the staging server due to a configuration mismatch." How do you handle this?
**Answer**: I follow a systematic approach:
1. **Gather Data**: Request logs and exit codes.
2. **Isolate Environment Variables**: Compare system parameters, dependencies, and environment files (`.env`) between the local workstation and the server.
3. **Verify Permissions**: Check if the script needs execution privileges (`chmod +x`) or runs as a non-root system user that lacks write access to target folders.
4. **Suggest Long-Term Fix**: Recommend containerizing the application using Docker to ensure dependency parity between dev, staging, and production environments.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which directory houses system-wide configuration files?
   * A) `/bin`
   * B) `/etc` (Correct)
   * C) `/var`
   * D) `/sys`
2. Which signal cannot be caught or ignored by a process?
   * A) SIGTERM (15)
   * B) SIGINT (2)
   * C) SIGKILL (9) (Correct)
   * D) SIGHUP (1)
3. What does `chmod 644 script.sh` set?
   * A) Read/Write for owner, Read for group and others (Correct)
   * B) Read/Write/Execute for owner, Read for others
   * C) Read for everyone
   * D) Read/Execute for everyone
4. Which namespace isolates network ports and interfaces?
   * A) PID
   * B) MNT
   * C) NET (Correct)
   * D) IPC
5. How do you find the inode number of a file?
   * A) `ls -la`
   * B) `ls -i` (Correct)
   * C) `df -h`
   * D) `cat -n`
6. Which virtual filesystem exposes real-time process details?
   * A) `/dev`
   * B) `/proc` (Correct)
   * C) `/tmp`
   * D) `/opt`
7. What does the command `kill -1 <PID>` do?
   * A) Force-kills a process
   * B) Pauses a process
   * C) Sends SIGHUP to reload configuration files (Correct)
   * D) Gracefully stops a process
8. Which mount option stops access times from writing to disk?
   * A) `defaults`
   * B) `ro`
   * C) `noatime` (Correct)
   * D) `nosuid`
9. What command lists listening ports with associated process PIDs?
   * A) `lsblk`
   * B) `sudo ss -tulpn` (Correct)
   * C) `top`
   * D) `df -h`
10. What directory is cleared on system boots?
    * A) `/var`
    * B) `/tmp` (Correct)
    * C) `/opt`
    * D) `/root`

### B. 10 Theory Questions
1. Describe the difference between monolithic and microkernel operating system architectures.
2. What are Linux page caches and how do they optimize file operations?
3. Explain the monolithic system call translation process.
4. What is the File System Hierarchy Standard (FHS) and why is it used?
5. How does virtual memory memory management allocate storage spaces?
6. Describe the role of PAM (Pluggable Authentication Modules) in system security.
7. Explain what a Zombie process is and why it exists.
8. How does the kernel init process (PID 1) clean up orphaned children?
9. Describe how the Sticky Bit works on common public directories.
10. What is the difference between stateless NACLs and stateful Security Groups?

### C. 10 Practical Terminal Tasks
1. Write a command to locate all `.log` files under `/var` larger than 100MB.
2. Write a command to display the last 50 lines of syslog in real-time.
3. Write a command to check memory utilization in human-readable megabytes.
4. Write a command to verify which process is listening on port 2222.
5. Create a system user named `deployer` with no login shell and a home directory.
6. Recursively update `/var/www/` to owner `nginx` and group `www-data`.
7. Configure a cron rule that triggers a local backup script every Sunday at midnight.
8. Extract a compressed archive `archive.tar.gz` into `/tmp/extracted/`.
9. Send a graceful shutdown signal to a process with PID 4321.
10. View the current routing tables of the system.

### D. 5 Scenario Questions
1. **Scenario**: An application server's storage disk is 100% full. You cannot create new temp files. How do you find and prune the largest log files safely?
2. **Scenario**: Nginx fails to start, displaying the error: `address already in use (98)`. How do you identify the offending process and resolve the issue?
3. **Scenario**: An automated bash script fails to execute when run via cron, but runs successfully when executed manually by the administrator. Why does this occur?
4. **Scenario**: A developer cannot access a server via SSH, receiving `Permission denied (publickey)`. What server-side SSH logs do you audit to debug the issue?
5. **Scenario**: You run a script in the background, but when you close your SSH shell, the script stops. How do you ensure it continues to run after logging out?
