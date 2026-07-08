# 🐧 Phase 1: Linux Mastery (Days 1–5)

Welcome to Phase 1 of the DevOps Mastery Roadmap. This phase builds a rock-solid foundation in Linux fundamentals, systems administration, process management, shell scripting, and network configurations.

---

## 🏗️ Linux Architecture & File System

Understanding how the OS coordinates with hardware and how data is structured is critical for troubleshooting system issues.

### System Architecture
Linux is divided into three primary layers:
1. **Hardware**: Physical components (CPU, RAM, Disks, NIC).
2. **Kernel**: The core of the OS. Manages hardware resources and provides interfaces for system software.
3. **User Space**: The environment where user applications, shells, and system daemons run.

```mermaid
graph TD
    UserApp["User Applications (Nginx, Docker, CLI)"] --> Shell["Shell Terminal (Bash, Zsh)"]
    Shell --> SCI["System Call Interface (SCI)"]
    SCI --> Kernel["Linux Kernel (Process, Memory, Device Mgmt)"]
    Kernel --> Hardware["Physical Hardware (CPU, RAM, SSD, NIC)"]
    
    style UserApp fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Shell fill:#aec7e8,stroke:#333,stroke-width:2px
    style SCI fill:#ffbb78,stroke:#333,stroke-width:2px
    style Kernel fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style Hardware fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

### File System Hierarchy Standard (FHS)
Linux organizes files in a single unified tree starting at the root directory `/`.

```text
/ (Root)
├── bin    -> Essential user command binaries (ls, cd, ping)
├── boot   -> Boot loader files, static kernel files, and initrd
├── dev    -> Device nodes representing hardware components (sda, null, random)
├── etc    -> Host-specific system-wide configuration files (nginx.conf, hosts)
├── home   -> Home directories for standard users (e.g., /home/ubuntu)
├── lib    -> Shared libraries required for binaries in /bin and /sbin
├── mnt    -> Temporary mount points for storage devices
├── proc   -> Virtual filesystem containing real-time kernel & process information
├── root   -> Home directory for the root superuser
├── sbin   -> Essential system administration binaries (iptables, reboot)
├── sys    -> Virtual filesystem exposing device driver configurations
├── tmp    -> Temporary files (cleared on system boot)
└── var    -> Variable data directories (logs, mail spools, databases)
```

---

## 🔑 Permissions & User Management

Linux implements a strict multi-user security model using User, Group, and Others designations.

### Permission Bit Model
Every file and directory has 9 permission bits, split into three triplets:
`Owner (u)`, `Group (g)`, and `Others (o)`.

```text
  d  r w x  r - x  r - -
  │  └──┬──┘└──┬──┘└──┬──┘
  │     │      │      └─ Others (Read-only) [4]
  │     │      └─ Group (Read & Execute) [5]
  │     └─ Owner (Read, Write & Execute) [7]
  └─ Directory flag
```

* **Read (r)** = 4
* **Write (w)** = 2
* **Execute (x)** = 1

### Essential Permission Commands

```bash
# Give execute rights to owner, read/execute to group, and nothing to others
chmod 750 run_script.sh

# Change owner to nginx and group to www-data recursively on a directory
sudo chown -R nginx:www-data /var/www/html/

# View permissions and ownership
ls -lh /var/www/html/
```

### User & Group Operations

```bash
# Create a system user for running services (no login shell, home directory created)
sudo useradd -r -m -s /usr/sbin/nologin appuser

# Create a developer group
sudo groupadd devs

# Add user to the docker and devs groups
sudo usermod -aG docker,devs devuser

# Review user details
id devuser
```

---

## ⚙️ Process & Service Management (systemd)

Understanding processes, job controls, and systemd units is the key to running apps reliably.

### Process State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created : Program Executed
    Created --> Ready : Loaded into Memory
    Ready --> Running : Scheduled by Kernel
    Running --> Ready : Time Slice Expired (Preemption)
    Running --> Blocked : Waiting for I/O / Resource
    Blocked --> Ready : I/O Complete
    Running --> Terminated : Execution Completed / SIGKILL
    Terminated --> [*]
```

### Process Management Commands

```bash
# List all active processes on the system
ps aux

# Find process ID (PID) of Nginx
pgrep nginx

# Check network ports bound by processes
sudo ss -tulpn

# Graceful termination (SIGTERM)
kill -15 <PID>

# Forced termination (SIGKILL)
kill -9 <PID>
```

### systemd Service Management
Manage service lifecycles using `systemctl`.

```bash
# Start a service
sudo systemctl start nginx

# Enable service to launch automatically during system boot
sudo systemctl enable nginx

# Check service status and live logs
sudo systemctl status nginx

# Restart a service after configuration updates
sudo systemctl restart nginx

# Stop a running service
sudo systemctl stop nginx
```

---

## 📝 Text Processing & Log Auditing

In DevOps, logs are the primary source of truth. You must master command-line text processing utilities to parse them quickly.

| Tool | Primary Purpose | Example Command |
| :--- | :--- | :--- |
| **grep** | Search files for lines matching a pattern | `grep -i "error" /var/log/syslog` |
| **sed** | Stream editor for filtering and transforming text | `sed -i 's/port 80/port 8080/g' nginx.conf` |
| **awk** | Pattern scanning and column processing language | `awk '{print $1, $9}' /var/log/nginx/access.log` |
| **tail** | View file updates in real time | `tail -f -n 50 /var/log/syslog` |

---

## 🛡️ Best Practices & Security

1. **Never run actions as root**: Utilize `sudo` and build minimal user permission matrices.
2. **Configure custom SSH ports**: Change the default port 22 in `/etc/ssh/sshd_config` to mitigate automated scans.
3. **Limit access via UFW/iptables**: Block all incoming traffic by default and open only required ports (`80`, `443`, etc.).
4. **Use systemd for service management**: Avoid running long-lived background jobs via raw `nohup`. Create systemd unit files instead.
5. **Rotate system logs**: Ensure `/etc/logrotate.conf` is configured to prevent disk spaces from filling up.

---

## 🐞 Troubleshooting Guide

### 1. Disk Space Exhaustion ("No space left on device")
**Symptoms**: Database errors, file writes failing, system services crashing.
```bash
# 1. Check disk utilization across filesystems
df -h

# 2. Identify top 10 largest folders/files under /var
sudo du -ah /var | sort -hr | head -n 10

# 3. Safely clear log files without deleting file descriptors
sudo cat /dev/null > /var/log/app.log
```

### 2. Service Startup Failures
**Symptoms**: `systemctl start` returns exit codes.
```bash
# 1. Display last 50 log lines for the failing service
sudo journalctl -u nginx.service -n 50 --no-pager

# 2. Check for syntax error issues in Nginx config
sudo nginx -t
```

### 3. Port Allocation Conflicts
**Symptoms**: Service fails to bind to port because it's already in use.
```bash
# 1. Identify which PID is binding to port 80
sudo ss -tulpn | grep :80

# 2. Inspect process details
ps -fp <PID>

# 3. Stop or kill the conflicting process
sudo kill -15 <PID>
```
