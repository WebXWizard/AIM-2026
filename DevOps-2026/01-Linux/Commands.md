# 💻 Linux Commands & File Systems Deep Dive

This document covers essential Linux commands (with full syntax, options, and production examples), the Filesystem Hierarchy Standard (FHS), and critical system configuration files.

---

## 1. Filesystem Hierarchy Standard (FHS)

Linux structures all directories and files in a single parent root tree `/`.

```text
/ (Root Directory)
├── bin/          -> Essential command binaries for all users (ls, cp, cat)
├── sbin/         -> System administration binaries (fdisk, iptables, sysctl)
├── etc/          -> Host-specific system-wide configurations (hosts, sshd_config)
├── var/          -> Variable data directories (log/, cache/, run/)
│   └── log/      -> System and service log files (syslog, auth.log)
├── proc/         -> Virtual system info filesystem (process states in real-time)
├── dev/          -> Hardware device nodes (sda, null, random)
├── sys/          -> Virtual kernel configuration filesystem (cgroups, device drivers)
├── home/         -> Standard users home directory directories (e.g. /home/ubuntu)
├── root/         -> Root superuser home directory
├── tmp/          -> Temporary files (cleared during system boots)
├── opt/          -> Optional third-party application packages
└── mnt/          -> Temporary mount directories for storage partitions
```

---

## 2. Command Reference Guide

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Navigation & File Operations

#### 1. `ls` (List Directory Contents)
* **Syntax**: `ls [options] [directory_path]`
* **Common Options**:
  * `-l`: Long listing format (shows permissions, owner, size, and date).
  * `-a`: Include hidden files (filenames starting with `.`).
  * `-h`: Human-readable file sizes (e.g. 1K, 234M, 2G).
  * `-t`: Sort files by modification time (newest first).
* **Command Example**:
  ```bash
  ls -lah /var/log
  ```
* **Output**:
  ```text
  drwxr-xr-x  12 root syslog 4.0K Jul  8 22:54 .
  drwxr-xr-x  14 root root   4.0K Jun  1 10:12 ..
  -rw-r-----   1 root adm    122K Jul  8 23:05 syslog
  ```
* **Production Use Case**: Checking permissions and sizes of log directories to locate disk space bottlenecks.

#### 2. `cp` (Copy Files and Folders)
* **Syntax**: `cp [options] <source> <destination>`
* **Common Options**:
  * `-r`: Copy directories recursively.
  * `-p`: Preserve file attributes (permissions, owner, timestamps).
  * `-v`: Verbose output showing copy status.
* **Command Example**:
  ```bash
  cp -rp /etc/nginx/nginx.conf /etc/nginx/nginx.conf.bak
  ```
* **Production Use Case**: Backing up configuration files before making edits during service maintenance.

---

### B. Permissions & Ownership

#### 3. `chmod` (Change File Modes / Permissions)
* **Syntax**: `chmod [options] <mode> <file>`
* **Mode Definitions**:
  * `r` (Read) = 4, `w` (Write) = 2, `x` (Execute) = 1.
  * Octal triplets represent Owner, Group, and Others. (e.g., `755` = Owner `rwx`, Group `r-x`, Others `r-x`).
* **Common Options**:
  * `-R`: Apply permissions recursively to all subfiles and folders.
* **Command Example**:
  ```bash
  chmod 600 ~/.ssh/id_rsa
  ```
* **Production Use Case**: Securing private SSH keys so they are readable only by the owner, which is required by SSH daemons for security.

#### 4. `chown` (Change File Owner and Group)
* **Syntax**: `chown [options] [owner]:[group] <file>`
* **Common Options**:
  * `-R`: Apply ownership modifications recursively.
* **Command Example**:
  ```bash
  sudo chown -R www-data:www-data /var/www/html/
  ```
* **Production Use Case**: Assigning ownership of web document root directories to the web server user (`www-data` on Debian/Ubuntu, `nginx` on CentOS/RHEL) so the web server process can read and write files.

---

### C. System Monitoring & Log Parsing

#### 5. `grep` (Search Files for Text Matching Patterns)
* **Syntax**: `grep [options] "pattern" [file]`
* **Common Options**:
  * `-i`: Case-insensitive search.
  * `-v`: Invert search (return lines that do *not* match the pattern).
  * `-n`: Show line numbers of matching text.
  * `-R`: Search recursively inside directories.
* **Command Example**:
  ```bash
  grep -rn "502 Bad Gateway" /var/log/nginx/
  ```
* **Production Use Case**: Auditing web logs to isolate exact timestamps and configurations of server gateway errors.

#### 6. `ss` (Socket Statistics / Port Bindings)
* **Syntax**: `ss [options]`
* **Common Options**:
  * `-t`: Show TCP sockets.
  * `-u`: Show UDP sockets.
  * `-l`: Show listening ports.
  * `-p`: Display PID and process name associated with sockets.
  * `-n`: Show numeric port values instead of service names.
* **Command Example**:
  ```bash
  sudo ss -tulpn
  ```
* **Output**:
  ```text
  Netid State  Recv-Q Send-Q Local Address:Port Peer Address:Port Process
  tcp   LISTEN 0      128          0.0.0.0:80        0.0.0.0:*    users:(("nginx",pid=1024,fd=6))
  ```
* **Production Use Case**: Checking if Nginx is successfully binding to port 80 or if a port conflict is preventing service startups.

---

## 3. Configuration Files Explained Line-by-Line

### A. The SSH Daemon Configuration (`/etc/ssh/sshd_config`)

This configuration dictates SSH remote login behaviors.

```ini
Port 2222
# Line Explanation: Changes the default SSH port from 22 to 2222 to prevent automated brute-force scripts.

PermitRootLogin no
# Line Explanation: Blocks direct logins using the root user account. Administrators must log in as standard users and run sudo.

PasswordAuthentication no
# Line Explanation: Disables password authentication completely. Users can only log in using pre-configured public SSH keys.

PubkeyAuthentication yes
# Line Explanation: Enables user authentication using public-private cryptographic keys.

MaxAuthTries 3
# Line Explanation: Limits login retry attempts to 3 per connection. The connection drops if authentication fails 3 times.

X11Forwarding no
# Line Explanation: Disables X11 graphical program redirection over SSH, reducing security vulnerability surfaces.
```

### B. Storage Partition Mounting Configurations (`/etc/fstab`)

This configuration registers storage systems mounted automatically during boot.

```text
UUID=a8d8e3b-90f1-432a-bc90-f203482348  /  ext4  defaults,noatime  0  1
```
* **`UUID=...`**: Specifies the unique hard drive volume block ID to target.
* **`/`**: The target filesystem mount point (in this case, root).
* **`ext4`**: The disk filesystem formatting type.
* **`defaults`**: Applies standard options (`rw` for read/write, `suid` support, `exec` executable support, `auto` auto-mounting).
* **`noatime`**: Performance optimization. Prevents writing access timestamps back to disk every time a file is read, lowering disk I/O cycles.
* **`0`**: Backup flag (used by dump utility). `0` disables backups.
* **`1`**: Filesystem check order (fsck). `1` runs a check first (primary root check).
