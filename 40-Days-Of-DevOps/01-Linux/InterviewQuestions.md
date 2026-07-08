# ❓ Phase 1 Interview Questions: Linux Mastery (100+ Questions)

This compilation contains 100+ interview questions, ranging from foundational concepts to advanced scenario-based engineering challenges.

---

## 📂 Section 1: Linux Fundamentals & File System (1–25)

#### 1. What is the Linux kernel and what is its primary function?
The kernel is the core layer of the Linux operating system. It interfaces directly with the hardware (CPU, memory, disk, network adapters) and exposes standard, secure system calls that user applications (shells, databases, Nginx) use to execute operations.

#### 2. Explain the difference between user space and kernel space.
* **Kernel Space**: The privileged area of memory where the core OS kernel executes. It has full, unrestricted access to the CPU, hardware, and physical RAM.
* **User Space**: The restricted memory zone where standard applications and user scripts run. They must use system calls (SCI) to request hardware interactions from the kernel.

#### 3. What is a System Call?
A system call (syscall) is an interface or API that allows a user-space application to request services from the kernel (e.g., `fork`, `execve`, `open`, `write`).

#### 4. What is the File System Hierarchy Standard (FHS)?
It is a standard detailing how directories and files must be organized in Linux systems (e.g., configurations in `/etc`, logs in `/var/log`, binaries in `/bin`).

#### 5. What is the difference between `/bin` and `/sbin`?
* `/bin` contains basic binaries used by all system users (e.g., `cat`, `ls`, `grep`).
* `/sbin` contains system administration binaries primarily executed by the root user (e.g., `fdisk`, `iptables`, `sysctl`).

#### 6. What is `/proc` and how is it used?
`/proc` is a virtual, pseudo-filesystem populated by the kernel in real time. It acts as an interface to internal kernel data and metrics (e.g., CPU stats, active process settings in `/proc/<PID>/`).

#### 7. How does `/dev` work?
`/dev` houses device nodes representing system hardware components (e.g., `/dev/sda` for a hard drive, `/dev/urandom` for generating random bytes).

#### 8. What is the difference between `/tmp` and `/var/tmp`?
* `/tmp` contents are temporary and are cleared during system boots or at short intervals.
* `/var/tmp` is preserved during boots and contains data that must survive system restarts.

#### 9. What is an Inode (index node)?
An inode is a metadata record containing file properties (file size, owner ID, group ID, permissions, creation date, and block pointers) but **excluding the filename**. Filenames are mapped to inodes in directory tables.

#### 10. What happens if a file system runs out of inodes but has disk space?
You cannot create new files, directories, or symlinks on that partition, even if there are gigabytes of free disk space. You must delete small files to free up inodes.

#### 11. What is the difference between a Hard Link and a Symbolic Link (Symlink)?
* **Hard Link**: Points directly to the same inode as the source file. It cannot cross filesystems and cannot link directories. If the source file is deleted, the hard link remains functional.
* **Symlink (Soft Link)**: A shortcut file containing a path pointer to the target file. It can cross filesystems and link directories. If the target is deleted, the symlink breaks.

#### 12. How do you find the inode number of a file?
Run `ls -i filename`.

#### 13. What is the virtual file `/dev/null`?
Known as the "bit bucket," it discards all input sent to it and returns end-of-file (EOF) instantly when read. Commonly used to silence console outputs: `command > /dev/null 2>&1`.

#### 14. What is `/dev/zero`?
A special virtual file that yields a continuous stream of null bytes (`\0`) when read. Often used to initialize storage drives or swap spaces.

#### 15. How do you identify the active Linux kernel version?
Run `uname -r`.

#### 16. What is the Linux Page Cache?
An optimization mechanism where the kernel caches read/write operations of files in unused physical RAM to reduce slow disk I/O cycles.

#### 17. What is swap space and when is it used?
Swap space is a designated partition or file on the disk used as virtual memory when physical RAM is fully occupied. Pages of inactive memory are moved to swap to free up physical RAM.

#### 18. What is the "Sticky Bit" and where is it applied?
It is a permission bit applied to directories (e.g., `/tmp`). When active, only the owner of a file (or root) can delete or rename files in that directory, even if other users have write access.

#### 19. What is SUID (Set Owner User ID)?
A special permission bit that makes an executable run with the permissions of the file owner rather than the user running it (e.g., `/usr/bin/passwd` runs as root).

#### 20. What is SGID (Set Group ID)?
* On files: Executables run with the group rights of the file's group.
* On directories: Any new files/subfolders created inside will inherit the group ID of the parent folder instead of the user's primary group.

#### 21. What does the command `umask` do?
`umask` (User Mask) defines the default permissions stripped from newly created files and directories (e.g., default file permissions are `666 - umask`, and directories are `777 - umask`).

#### 22. What is the difference between `locate` and `find`?
* `find` searches live file directories in real time. It is highly accurate but slower.
* `locate` queries a pre-indexed database (`/var/lib/mlocate`). It is fast but can return stale data if not updated using `updatedb`.

#### 23. What is Logrotate and how does it prevent disk issues?
A utility that rotates, compresses, and prunes system log files. It prevents logs from growing indefinitely and filling up system drives.

#### 24. What is a block device vs a character device?
* **Block Device**: Transfers data in fixed blocks (e.g., hard drives, USBs).
* **Character Device**: Transfers data as a stream of single characters/bytes (e.g., keyboard, serial ports).

#### 25. How do you check which file systems are currently mounted?
Run `mount` or read `/proc/mounts`.

---

## 🔑 Section 2: Users, Groups, and Permissions (26–50)

#### 26. Where are user account records stored?
In `/etc/passwd`.

#### 27. Where are encrypted user password hashes stored?
In `/etc/shadow`.

#### 28. What file defines the groups available on a Linux system?
`/etc/group`.

#### 29. How do you grant sudo privileges to a new user?
Add the user to the `sudo` group (on Debian/Ubuntu) or the `wheel` group (on RedHat/CentOS) via `usermod -aG sudo username`, or add a custom rule in `/etc/sudoers` using `visudo`.

#### 30. Why should you never edit `/etc/sudoers` directly with standard text editors?
If you make a syntax mistake in `/etc/sudoers`, it can lock all users out of root (`sudo`) access. `visudo` validates the file's syntax before saving it.

#### 31. Explain what `chmod 755 file.sh` means.
- Owner (7 = 4+2+1): read, write, execute.
- Group (5 = 4+0+1): read, execute.
- Others (5 = 4+0+1): read, execute.

#### 32. What permission numeric code corresponds to `rw-r-----`?
`640` (Owner: 4+2, Group: 4, Others: 0).

#### 33. How do you recursively modify files to `644` and directories to `755`?
```bash
find /path/to/dir -type f -exec chmod 644 {} +
find /path/to/dir -type d -exec chmod 755 {} +
```

#### 34. What is the purpose of the `chown` command?
`chown` changes user and group ownership of files and folders: `chown user:group filename`.

#### 35. What is the difference between `su` and `sudo`?
* `su` (Switch User) opens a shell as another user (usually root) and requires that user's password.
* `sudo` runs a single command with root privileges and validates using the current user's password.

#### 36. What is a system user account in Linux?
An account created specifically to run system services (e.g., `prometheus`, `nginx`) with no interactive login shell (`/usr/sbin/nologin` or `/dev/null`) and minimal system permissions.

#### 37. How do you disable a user account in Linux?
Lock the password hash in `/etc/shadow` by running `passwd -l username`, or set the shell to `/usr/sbin/nologin`.

#### 38. What does `chroot` do?
`chroot` changes the root directory for the current running process and its children. It isolates execution, preventing the process from accessing files outside the designated root.

#### 39. What are Linux POSIX ACLs?
Access Control Lists extend standard Unix permissions by letting you assign permissions to specific users or groups individually: `setfacl` and `getfacl`.

#### 40. How do you delete a user and remove their home folder?
Run `userdel -r username`.

#### 41. What is the purpose of `/etc/skel`?
A template directory containing default profile configurations (`.bashrc`, `.profile`). The files are copied into a new user's home folder when their account is created.

#### 42. How do you see all users currently logged into a Linux server?
Run `who` or `w`.

#### 43. What does the `id` command show?
It shows the active user ID (UID), primary group ID (GID), and additional groups the user belongs to.

#### 44. What is a primary group vs secondary groups?
* **Primary Group**: Assigned automatically when a file is created by that user.
* **Secondary Groups**: Supplementary groups the user belongs to, granting extra file system permissions.

#### 45. How do you change the primary group of a user?
Run `usermod -g groupname username`.

#### 46. What does the `passwd` command do?
Changes password credentials for user accounts: `passwd username`.

#### 47. Explain the format of `/etc/passwd`.
It contains colon-separated values: `username:password_flag:UID:GID:comment:home_directory:login_shell`.

#### 48. What UID is reserved for the root superuser?
`0`.

#### 49. How do you list all groups a user belongs to?
Run `groups username`.

#### 50. What is `/etc/login.defs`?
A configuration file defining default parameters for user account creation (password age limits, UID/GID ranges).

---

## ⚙️ Section 3: Process Management, systemd & Signals (51–75)

#### 51. What is a Process ID (PID)?
A unique numeric identifier assigned by the Linux kernel to every active process.

#### 52. What is parent PID (PPID)?
The PID of the process that spawned (parented) the current process.

#### 53. Explain the difference between `ps aux` and `ps -ef`.
Both list active processes.
- `ps aux` uses BSD syntax (`a`=all users, `u`=user format, `x`=processes without a controlling tty).
- `ps -ef` uses standard System V syntax (`-e`=every process, `-f`=full format).

#### 54. What is the difference between foreground and background processes?
- **Foreground**: Interactive processes that block shell control until execution ends.
- **Background**: Run asynchronously, allowing the shell to accept new commands immediately.

#### 55. How do you run a command in the background?
Append an ampersand (`&`) to the command: `python3 server.py &`.

#### 56. What does the `nohup` command do?
Stands for "No Hang Up." It lets a command run in the background even if the SSH session or terminal is terminated. It redirects stdout/stderr to `nohup.out` by default.

#### 57. Explain how to pause and resume a process.
1. Press `Ctrl + Z` to pause the active foreground process.
2. Run `bg` to resume it in the background, or `fg` to resume it in the foreground.

#### 58. What is a Zombie Process?
A process that has finished execution but still has an entry in the kernel's process table because its parent has not read its exit status via the `wait()` syscall. It consumes no memory or CPU but occupies a PID.

#### 59. What is an Orphan Process?
A process whose parent process has terminated. The system's init process (PID 1) automatically adopts it to collect its exit status when it finishes.

#### 60. What is PID 1 in Linux?
The system initialization daemon (`systemd` or `sysvinit`). It is the parent of all processes and runs until the system is shut down.

#### 61. How does the kernel handle Zombie processes?
Zombie processes cannot be killed with `SIGKILL` because they are already dead. You must signal the parent process to read the exit status, restart the parent process, or terminate it so PID 1 adopts the zombie and cleans it up.

#### 62. What is the OOM (Out Of Memory) Killer?
A kernel safety mechanism that terminates processes to free up RAM when the system runs dangerously low on physical memory.

#### 63. How does the kernel decide which process to kill during OOM events?
It uses an algorithm to compute an OOM score (`oom_score`) based on memory consumption, process priority, and runtime length. The process with the highest score is terminated.

#### 64. What is the difference between systemd and SysVinit?
* **systemd**: Launches services in parallel to speed up boots, manages services with unit files, handles logs via journald, and supports dynamic hotplugging.
* **SysVinit**: Sequential shell scripts in `/etc/init.d/`. Slow and lacks built-in resource control.

#### 65. What is a systemd unit file?
A declarative configuration file detailing service properties, dependencies, and execution instructions (e.g., `/etc/systemd/system/nginx.service`).

#### 66. How do you view logs for a systemd service?
Run `journalctl -u service_name`.

#### 67. How do you limit CPU and RAM for a systemd service?
Add limits under the `[Service]` block of the service's unit file:
```ini
CPUQuota=50%
MemoryLimit=500M
```

#### 68. What does `systemctl daemon-reload` do?
Forces systemd to reload its configuration cache and parse any new or modified unit files on disk.

#### 69. What is a Linux Signal?
An asynchronous notification sent by the kernel or a user process to inform another process of an event (e.g., terminate, reload, pause).

#### 70. What is the difference between `SIGTERM` (15) and `SIGKILL` (9)?
* **SIGTERM (15)**: The default termination request. The process can catch it, clean up resources, save state, and shut down gracefully.
* **SIGKILL (9)**: The kernel immediately terminates the process. It cannot be caught or ignored. It can leave files corrupted or connections dangling.

#### 71. What is `SIGHUP` (1)?
Stands for "Hang Up." Commonly used to instruct a daemon to reload its configuration files without stopping the active service (e.g., `kill -1 nginx`).

#### 72. What are load averages in `top` / `uptime`?
They show the average system load over 1, 5, and 15 minutes. It represents the number of processes in a runnable state (using CPU) or blocked (waiting for disk I/O).

#### 73. How do you interpret load average on a 4-core CPU?
- A load of `4.0` means the CPU cores are fully utilized.
- A load of `8.0` means the CPU is overloaded, and processes are waiting for CPU cycles.
- A load of `2.0` means the system has 50% idle CPU capacity.

#### 74. What does the `nice` command do?
Launches a process with a specific priority (niceness level). Niceness values range from `-20` (highest priority) to `19` (lowest priority).

#### 75. What does the `renice` command do?
Alters the priority of an already running process: `renice -n 10 -p <PID>`.

---

## 🌐 Section 4: Networking & Troubleshooting (76–100+)

#### 76. How do you check which network interfaces are active?
Run `ip link show` or `ifconfig`.

#### 77. What is the `/etc/hosts` file?
A local file that maps hostnames to IP addresses. It is checked before querying external DNS servers.

#### 78. What configuration file stores the DNS nameservers used by the system?
`/etc/resolv.conf`.

#### 79. How do you test if a remote server is listening on port 443?
Run `nc -zv <IP> 443` or `telnet <IP> 443`.

#### 80. What does the command `netstat -tulpn` (or `ss -tulpn`) show?
It shows active listening sockets:
- `-t`: TCP ports
- `-u`: UDP ports
- `-l`: Listening ports
- `-p`: Associated Process ID (PID) and program name
- `-n`: Numeric port/IP formatting instead of names

#### 81. How do you view live network traffic on an interface?
Run `tcpdump -i eth0` or use the interactive tool `iptraf`.

#### 82. What is the purpose of the `traceroute` command?
It tracks the network path (routers and hops) taken by packets to reach a destination. It helps identify where network packets are being dropped.

#### 83. What is the difference between TCP and UDP?
* **TCP (Transmission Control Protocol)**: Connection-oriented, reliable, guarantees packet delivery and ordering (uses handshake).
* **UDP (User Datagram Protocol)**: Connectionless, fast, does not guarantee delivery or packet ordering (used for DNS, streaming).

#### 84. Explain the TCP 3-way handshake.
1. **SYN**: Client sends connection request to server.
2. **SYN-ACK**: Server acknowledges request and sends response.
3. **ACK**: Client confirms receipt, establishing the connection.

#### 85. What is the loopback IP address?
`127.0.0.1` (localhost).

#### 86. How do you check the system routing table?
Run `ip route` or `route -n`.

#### 87. What does the command `iptables` do?
A command-line tool used to configure the IPv4 packet filtering rules in the Linux kernel firewall.

#### 88. What is UFW?
Uncomplicated Firewall (UFW) is a user-friendly frontend command client for managing iptables rule sets.

#### 89. How do you verify internet connectivity using commands?
Ping a reliable public DNS address: `ping -c 4 8.8.8.8`.

#### 90. Explain the use of the `dig` command.
Used to query DNS servers and view resolution details (records like A, CNAME, MX, TXT): `dig google.com`.

#### 91. What is the default port for SSH?
`22`.

#### 92. How do you connect to a server using a specific SSH key?
Run `ssh -i /path/to/key.pem user@ip-address`.

#### 93. How do you copy a file to a remote server securely?
Use `scp`: `scp file.txt user@ip-address:/tmp/`.

#### 94. What is rsync and why is it preferred over scp for large datasets?
`rsync` (Remote Sync) is a file transfer tool that uses a delta-transfer algorithm. It only copies the differences between files, supports compression, and can resume interrupted transfers.

#### 95. What command shows system hardware messages during boot?
`dmesg`.

#### 96. What is the difference between `curl` and `wget`?
* `curl` is a library and tool designed to transfer data to or from a server. It prints output to stdout and is highly customizable for API calls.
* `wget` is a dedicated file downloader that downloads files directly to disk and supports recursive downloading.

#### 97. What does "No space left on device" mean when `df -h` shows free space?
It means the filesystem has either run out of inodes, or there are deleted files that are still being held open by running processes.

#### 98. How do you find files held in memory by deleted processes?
Run `lsof +L1` or `lsof | grep deleted`. You can free up this disk space by restarting the associated service.

#### 99. How do you check system uptime and load average?
Run `uptime`.

#### 100. How do you debug why an application service is failing to resolve DNS hostnames?
1. Check if `/etc/resolv.conf` has valid nameservers (e.g., `8.8.8.8`).
2. Run `dig google.com` or `nslookup google.com` to test DNS queries.
3. Verify firewall rules aren't blocking outbound UDP traffic on port 53.

#### 101. What does `set -e` do in a bash script?
Instructs the script to exit immediately if any command returns a non-zero exit status (error). This prevents errors from cascading.
