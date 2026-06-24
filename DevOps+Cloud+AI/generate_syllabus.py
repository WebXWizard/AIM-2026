import os

base_dir = r"c:\Users\hp\Desktop\DevOps-Role\DevOps+Cloud+AI"
os.makedirs(base_dir, exist_ok=True)

def sanitize_filename(name):
    for char in ['\\', '/', ':', '*', '?', '"', '<', '>', '|']:
        name = name.replace(char, '_')
    return name

# Core Modules 1-3
syllabus_part1 = {
    "Module-01_Introduction_to_DevOps_and_DevSecOps": [
        {
            "filename": "1. Introduction to DevOps and DevSecOps.md",
            "title": "Introduction to DevOps and DevSecOps",
            "content": """### What is DevOps?
- **DevOps Culture & Mindset**: Emphasizes shared ownership, breakdown of organizational silos, and a continuous feedback loop between software developers and IT operations.
- **Collaboration**: Streamlines communication, aligns incentives (speed of innovation vs. operational stability), and establishes joint incident response processes.
- **Automation**: Key driver to eliminate manual mistakes, reduce cycle times, and ensure delivery repeatability.
- **Release Cycles**: Promotes rapid, iterative updates instead of massive, high-risk quarterly releases.

### What is DevSecOps?
- **Shift-Left Security**: Moving security audits and gates to the earliest phases of development (e.g. IDE checkins, commit hooks).
- **Security as Code (SaC)**: Codifying compliance guidelines, scanning rules, and target vulnerabilities into build files.
- **Continuous Integration**: Automating SAST, DAST, and dependency analysis in the build pipelines.
- **Shared Ownership**: Educating developers on threat mitigation strategies to establish security responsibility early.

### Key Differences
- **DevOps**: Focuses heavily on integration, deployment speed, infrastructure scalability, and reliability metrics.
- **DevSecOps**: Integrates security directly into the pipeline, validating that code is secure and compliant before deployment.

### Evolution
- **Traditional SDLC (Waterfall)**: Highly structured, sequential, slow, and prone to long delays during integration and testing.
- **Agile**: Introduced sprint iterations, helping developers build quickly, but did not resolve deployment friction.
- **DevOps**: Merged development and operations workflows using CI/CD pipelines, automating infrastructure.
- **DevSecOps**: Consolidated security as an automated, continuous step in the loop, ensuring compliance at runtime."""
        },
        {
            "filename": "2. Real-Time Corporate DevOps Workflow with Flow Diagram.md",
            "title": "Real-Time Corporate DevOps Workflow with Flow Diagram",
            "content": """### CI/CD Pipeline Workflow
A typical enterprise pipeline lifecycle includes:
1. **Code Commit**: Developer pushes commits to Git branch.
2. **Build Trigger**: Webhook alerts the CI orchestrator to pull changes.
3. **Compilation**: Code is compiled and packaged (e.g. Jar, War, Docker Image).
4. **Unit Testing**: Suite of automated tests validates logic.
5. **Quality Gate**: Code analyzed via SonarQube for technical debt.
6. **Security Scan**: Scanning for secrets (Gitleaks) and dependency CVEs (Trivy).
7. **Artifact Storage**: Pushing stable images to Nexus.
8. **Deployment**: CD engine (ArgoCD/Helm) deploys build to Kubernetes.
9. **Production Monitoring**: Grafana/Prometheus analyzes live service metrics.

```mermaid
graph LR
    Dev[Code Commit] --> Build[Build & Package]
    Build --> Test[Unit Testing]
    Test --> Quality[SonarQube & Sec Scan]
    Quality --> Art[Push to Nexus]
    Art --> Deploy[CD Deploy to K8s]
    Deploy --> Monitor[Prometheus & Grafana]
```

### Tools Matrix
- **Sourcing**: Git, GitHub, GitLab.
- **Orchestration**: Jenkins, GitHub Actions.
- **Compilation**: Maven, NPM, NuGet.
- **Artifact Store**: Sonatype Nexus, ACR, ECR.
- **Virtualization**: Docker, Containerd.
- **Orchestrators**: Kubernetes, EKS, AKS.
- **Monitoring**: Prometheus, Grafana, ELK."""
        },
        {
            "filename": "3. DevOps Team Structure.md",
            "title": "DevOps Team Structure",
            "content": """### Roles and Responsibilities
- **SRE (Site Reliability Engineer)**: Manages production availability, platform scalability, incident response, and error budgets.
- **Platform Engineer**: Develops internal developer platforms (IDP), enabling self-service infrastructure provisioning.
- **Security Engineer**: Designs automated policy validation rules and manages centralized credential storage.

### Team Collaboration Models
- **Siloed**: Development, QA, and Operations are separated. High friction, slow cycles.
- **Fully Embedded**: Cross-functional squads with developers, SREs, and security engineers. High autonomy and fast feedback loops.
- **Platform-as-a-Product**: Platform team builds the foundational tools, and application squads consume them via self-service APIs."""
        },
        {
            "filename": "4. Deployment Strategies.md",
            "title": "Deployment Strategies",
            "content": """### Core Strategies
- **Blue-Green**: Two identical environments (Blue=Active, Green=Idle). Deploy updates to Green, verify, and switch router. Allows instant rollback.
- **Rolling**: Sequentially replaces old containers with new ones in batches (e.g. 25% at a time). Low resources but temporary version mismatch.
- **Canary**: Routes 5-10% of real users to the new version. If error rates are low, rolls out to all users. Minimizes impact of bugs.
- **Recreate**: Shuts down all old instances before booting new ones. Incurs temporary downtime but resolves database conflicts.

### Best Practices
- **Readiness Probes**: Ensure new instances are healthy before routing traffic.
- **Feature Toggles**: Separate deployment from release using flags.
- **Automated Rollbacks**: Monitor metrics (e.g. 5xx errors) and rollback if thresholds are breached."""
        }
    ],
    "Module-02_Linux_and_Shell_Scripting": [
        {
            "filename": "1. Introduction to Linux.md",
            "title": "Introduction to Linux",
            "content": """### Linux Core Architecture
- **Kernel**: The brain of the OS. Directly manages CPU, memory, processes, storage, networking, and system drivers.
- **System Call Interface (SCI)**: The intermediary translation layer allowing user-space apps to securely request services from the kernel (e.g. `fork`, `exec`, `open`).
- **User Space / Shell**: Restricted memory zones where shell terminals (bash, zsh) and user software execute.

### Filesystem Directory Structure
- `/bin`: Crucial executable binaries needed in single-user mode (e.g., `ls`, `grep`, `tar`).
- `/sbin`: Administrative command binaries (e.g., `iptables`, `ip`, `reboot`).
- `/etc`: Configuration files for system services (e.g., `/etc/nginx/nginx.conf`, `/etc/hosts`).
- `/var`: Variable data directories housing logs (`/var/log`), caches, and databases.
- `/proc`: Virtual filesystem reflecting real-time kernel metrics and process IDs.
- `/dev`: Device nodes representing hard drives (`/dev/sda`), terminals, and special files (`/dev/null`)."""
        },
        {
            "filename": "2. Virtual Machines (VMs).md",
            "title": "Virtual Machines (VMs)",
            "content": """### VM Architecture
- **Hypervisor**: Software/hardware layer (e.g., KVM, VMware, Hyper-V) that abstracts physical server hardware into virtual components (vCPU, virtual RAM, virtual disk).
- **Guest OS**: Complete operating system running inside the VM, isolated from the host.

### SSH Connectivity & Security
- **Key Generation**: Generate cryptographic key pairs:
  ```bash
  ssh-keygen -t ed25519 -f ~/.ssh/id_target -C "user@domain.com"
  ```
- **Authorized Keys**: The public key (`id_target.pub`) is placed in the guest VM's `~/.ssh/authorized_keys` file.
- **Secure Connection**:
  ```bash
  ssh -i ~/.ssh/id_target -p 22 user@server-ip
  ```
- **Port Management**: Default port is 22. In corporate environments, this is often changed to a custom port to prevent brute-force attacks. Firewalls (e.g., AWS Security Groups) must restrict source IPs for port 22."""
        },
        {
            "filename": "3. Essential Linux Commands.md",
            "title": "Essential Linux Commands",
            "content": """### File and Directory Operations
```bash
ls -lh          # List files in human-readable format with details
cp -rp src dst  # Copy recursively preserving file permissions/ownership
mv source dest  # Rename or relocate files
rm -rf path     # Delete directories and files recursively (CAUTION)
mkdir -p a/b/c  # Create nested directory trees
```

### Viewing and Editing Files
```bash
cat file.txt      # Display full file contents
less log.log      # Read logs interactively (press 'G' to jump to end, '/' to search)
tail -n 100 -f    # Follow last 100 lines of log changes in real time
vim config.json   # Powerful modal terminal text editor
```

### Monitoring Tools
```bash
ps aux | grep nginx  # View active process IDs
top -b -n 1          # Show CPU and memory rankings in snapshot mode
df -h                # Check storage space usage across directories
du -sh *             # Compute total space used by folders in current path
```"""
        },
        {
            "filename": "4. Package Management.md",
            "title": "Package Management",
            "content": """### Package Managers
- **APT (Advanced Package Tool)**: Used by Debian/Ubuntu. Resolves dependencies automatically using `.deb` archives.
- **DNF/YUM**: Used by RedHat/CentOS. Manages `.rpm` packages.

### Commands Matrix
| Task | APT (Ubuntu) | DNF (CentOS/RHEL) |
| :--- | :--- | :--- |
| **Update Index** | `sudo apt update` | `sudo dnf check-update` |
| **Upgrade All** | `sudo apt upgrade -y` | `sudo dnf upgrade -y` |
| **Install Package**| `sudo apt install <pkg>` | `sudo dnf install <pkg>` |
| **Remove Package** | `sudo apt remove <pkg>` | `sudo dnf remove <pkg>` |
| **Purge Configs** | `sudo apt purge <pkg>` | (Automatic on DNF remove) |

### Adding Custom Repositories (HashiCorp Example)
```bash
# Add HashiCorp GPG Key
curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp.gpg

# Add Repo Source Link
echo "deb [signed-by=/usr/share/keyrings/hashicorp.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list

# Update & Install Terraform
sudo apt update && sudo apt install terraform -y
```"""
        },
        {
            "filename": "5. File_Folder Permissions.md",
            "title": "File/Folder Permissions",
            "content": """### Permissions Architecture
Linux classifies permissions into Read (`r`=4), Write (`w`=2), and Execute (`x`=1) across User (Owner), Group, and Others.

### Command Syntax
```bash
# Set file to rw-r---- (640)
chmod 640 configuration.env

# Grant execute rights to the owner only
chmod u+x script.sh

# Change owner and group recursively
chown -R www-data:www-data /var/www/html/
```

### Special Modes
- **SUID (Set User ID)**: Execute binary with the permissions of the file owner (e.g. `/usr/bin/passwd` runs as root).
- **SGID (Set Group ID)**: New files inside a directory inherit the parent directory's group instead of the user's primary group.
- **Sticky Bit**: Set on directories (e.g. `/tmp`) to prevent users from deleting files owned by someone else."""
        },
        {
            "filename": "6. User and Group Management.md",
            "title": "User & Group Management",
            "content": """### User Management Commands
```bash
# Create a system user with home directory and no shell
sudo useradd -r -m -s /usr/sbin/nologin appuser

# Create standard developer user
sudo useradd -m -s /bin/bash devuser

# Modify user groups (append user to 'docker' group)
sudo usermod -aG docker devuser

# Delete user and their home directory
sudo userdel -r devuser
```

### Group Management Commands
```bash
# Create a group
sudo groupadd security

# Associate user to group
sudo gpasswd -a devuser security
```

### Security Files
- `/etc/passwd`: System user accounts configuration list.
- `/etc/shadow`: Encrypted password hashes.
- `/etc/group`: System groups listings.
- `/etc/sudoers`: Rules governing user sudo access (edit using `sudo visudo`)."""
        },
        {
            "filename": "7. Process Management.md",
            "title": "Process Management",
            "content": """### Listing Processes
- `ps aux`: Static snapshot of running processes (`a`=all users, `u`=user info, `x`=processes without a controlling tty).
- `ss -tulpn`: Displays active listening TCP/UDP sockets with process IDs.

### Job Controls
- `command &`: Run a command immediately in the background.
- `nohup command &`: Run a command that persists after terminal exits.
- `Ctrl + Z`: Pause current foreground process.
- `bg %1`: Resume paused job in background.
- `fg %1`: Bring background job 1 to foreground.

### Process Termination Signals
- **`kill -15 <PID>` (SIGTERM)**: Safe, graceful request to shut down. Lets processes clean up file handles and release memory.
- **`kill -9 <PID>` (SIGKILL)**: Immediate, uncatchable process termination by the kernel."""
        },
        {
            "filename": "8. Associate a New Elastic IP with An Existing Instance.md",
            "title": "Associate a New Elastic IP with An Existing Instance",
            "content": """### Concepts
An Elastic IP (EIP) is a static, public IPv4 address designed for dynamic cloud computing. Unlike dynamic IPs, an EIP is associated with your AWS account and can be reassigned between EC2 instances.

### AWS CLI Association Guide
```bash
# 1. Allocate an Elastic IP address
ALLOC_ID=$(aws ec2 allocate-address --domain vpc --query "AllocationId" --output text)

# 2. Associate the IP with an instance
aws ec2 associate-address --instance-id i-0123456789abcdef0 --allocation-id $ALLOC_ID

# 3. Disassociate the IP
aws ec2 disassociate-address --association-id assoc-0123456789abcdef0

# 4. Release the IP back to AWS pool (stops billing charges)
aws ec2 release-address --allocation-id $ALLOC_ID
```"""
        },
        {
            "filename": "9. Curl VS Wget Demo.md",
            "title": "Curl VS Wget Demo",
            "content": """### Detailed Comparison
- **`curl`**: A tool to transfer data from or to a server using supported protocols. Ideal for API calls, testing headers, sending custom payloads, and script-based data pipes. Prints to stdout by default.
- **`wget`**: A command-line utility for downloading files. Optimized for recursive downloads, folder mirroring, and background tasks. Writes directly to disk.

### Examples Matrix
```bash
# API POST Call with custom JSON and headers
curl -X POST https://api.site.com/v1/auth \\
     -H "Content-Type: application/json" \\
     -d '{"username":"admin", "pass":"secret"}'

# View response headers only
curl -I https://example.com

# Simple wget download
wget https://example.com/installer.sh

# Recursive download of a directory structure
wget -r -np -nH --cut-dirs=1 https://example.com/files/
```"""
        },
        {
            "filename": "10. Directory Structure.md",
            "title": "Directory Structure",
            "content": """### File System Standard
Linux organizes directories in a single tree starting at root `/`.

### Directory Reference
- `/boot`: Kernel images, initrd configuration files, and GRUB boot loader static assets.
- `/dev`: Hardware device nodes (e.g. `/dev/sda` for disk, `/dev/random` for entropy generator).
- `/lib` and `/lib64`: Essential shared libraries for binaries in `/bin` and `/sbin`.
- `/mnt`: Temporary mount directories for system administrators.
- `/sys`: Virtual filesystem representing kernel and hardware drivers state parameters.
- `/usr`: Read-only user software binaries, libraries, and docs.
- `/var/log`: System logs (syslog, auth.log, dmesg)."""
        },
        {
            "filename": "11. Shell Script Website Monitor Project.md",
            "title": "Shell Script Website Monitor Project",
            "content": """### Website Availability Monitoring Script
Save the script to `/usr/local/bin/web_monitor.sh`:

```bash
#!/bin/bash
set -euo pipefail

URL="https://example.com"
EMAIL="admin@domain.com"
STATUS_LOG="/var/log/web_monitor_status.log"

# Check HTTP status code
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 10 "$URL")

if [ "$HTTP_CODE" -eq 200 ]; then
    echo "$(date '+%F %T') - $URL is healthy (200 OK)" >> "$STATUS_LOG"
else
    echo "$(date '+%F %T') - ALERT: $URL is DOWN with HTTP code $HTTP_CODE" >> "$STATUS_LOG"
    # Send email alert
    echo "$URL is DOWN. HTTP code returned: $HTTP_CODE" | mail -s "CRITICAL: $URL Down!" "$EMAIL"
fi
```

### Automation via Cron
Run the script every 5 minutes:
```bash
# Edit crontab
sudo crontab -e

# Insert rule
*/5 * * * * /bin/bash /usr/local/bin/web_monitor.sh
```"""
        },
        {
            "filename": "12. 10 Real-Time Shell Scripts with Demo.md",
            "title": "10 Real-Time Shell Scripts with Demo",
            "content": """### Production Automation Scripts Catalog

1. **Log Cleanup**: Finds and deletes log files older than 14 days in `/var/log/app`.
2. **Disk Usage Alert**: Scans mount points and sends alert emails if usage exceeds 90%.
3. **Backup Script**: Creates compressed tarballs of `/var/www/html` and uploads to S3 bucket.
4. **Service Autostart**: Restarts critical services (e.g. nginx, docker) if they exit.
5. **CPU Monitor**: Logs CPU spikes (>80%) along with top offending process details.
6. **Docker Prune**: Running weekly to clean up dangling volumes, unused networks, and images.
7. **User Expiry Auditor**: Audits accounts and locks inactive users after 90 days of inactivity.
8. **TLS Certificate Expiry Checker**: Parses certificates and warns if expiry is within 30 days.
9. **Log Parser**: Counts unique IP occurrences and detects raw HTTP brute-force paths.
10. **System Config Sync**: Pulls new config files from a central Git repo and restarts service handlers."""
        },
        {
            "filename": "13. Linux Networking.md",
            "title": "Linux Networking",
            "content": """### OSI Model & Linux Networking
- **Layer 2 (Data Link)**: Interfaces, MAC addresses (tools: `ip link`, `arp`).
- **Layer 3 (Network)**: Routing tables, IP addressing (`ip addr`, `ip route`).
- **Layer 4 (Transport)**: Port bindings, TCP connection status (`ss`, `netstat`).

### TCP 3-Way Handshake
1. Client sends `SYN` (Synchronize).
2. Server responds with `SYN-ACK` (Synchronize-Acknowledge).
3. Client sends `ACK` (Acknowledge) to establish the session.

### DNS Records
- **A**: Maps hostname to IPv4 address.
- **AAAA**: Maps hostname to IPv6 address.
- **CNAME**: Alias pointing to another domain name.
- **MX**: Mail exchange server mapping.
- **TXT**: Text verification record (often used for SPF, DKIM, domain ownership).

### Networking Commands Reference
```bash
ip addr show                 # Display all interfaces and IP addresses
ss -tulpn                    # List active TCP/UDP ports and process IDs
nslookup api.domain.com      # Perform quick DNS resolution check
dig +trace domain.com        # Trace hierarchical DNS resolution path
```"""
        },
        {
            "filename": "14. Linux Firewall - UFW.md",
            "title": "Linux Firewall - UFW",
            "content": """### UFW Concepts
Uncomplicated Firewall (UFW) serves as a front-end client to manage Linux iptables rules.

### Configuration Commands
```bash
# Reset rules to factory defaults
sudo ufw reset

# Block all incoming traffic by default
sudo ufw default deny incoming

# Allow all outgoing traffic
sudo ufw default allow outgoing

# Allow specific services
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow specific IP to access internal MySQL database
sudo ufw allow from 10.0.0.50 to any port 3306 proto tcp

# Enable firewall
sudo ufw enable
```"""
        },
        {
            "filename": "15. Disk Management Deep Dive.md",
            "title": "Disk Management Deep Dive",
            "content": """### Partitioning and Mounting Disks
Follow this guide to format and mount raw secondary disks:

```bash
# 1. Identify disk name
lsblk

# 2. Format disk partition with EXT4 filesystem
sudo mkfs -t ext4 /dev/sdb1

# 3. Create target mount path
sudo mkdir /mnt/app_data

# 4. Get device UUID for fstab mounting
sudo blkid /dev/sdb1

# 5. Edit fstab for persistent boot configuration
# File: /etc/fstab
# Append: UUID=xxxx-xxxx /mnt/app_data ext4 defaults,nofail 0 2

# 6. Verify mounting configuration
sudo mount -a
```"""
        },
        {
            "filename": "16. NFS - Network File System.md",
            "title": "NFS - Network File System",
            "content": """### Concepts
NFS enables file sharing across multiple Linux clients. Ideal for sharing media, database backups, and configs across application servers.

### NFS Server Configuration
```bash
sudo apt install nfs-kernel-server -y
sudo mkdir -p /var/shared_storage
sudo chown -R nobody:nogroup /var/shared_storage

# Add rule in /etc/exports:
# /var/shared_storage 10.0.0.0/24(rw,sync,no_subtree_check)

sudo exportfs -a
sudo systemctl restart nfs-kernel-server
```

### NFS Client Configuration
```bash
sudo apt install nfs-common -y
sudo mkdir -p /mnt/nfs_shared
sudo mount 10.0.0.10:/var/shared_storage /mnt/nfs_shared
```"""
        },
        {
            "filename": "17. AWK _ SED _ GREP.md",
            "title": "AWK / SED / GREP",
            "content": """### Text Parsing Mechanics
- **`grep`**: Filters lines matching a pattern.
- **`sed`**: Modifies text in place (stream editor).
- **`awk`**: Structured language for column-based data parsing.

### Code Examples
```bash
# Print client IP ($1) and HTTP response status ($9) from Nginx log
awk '{print $1, $9}' /var/log/nginx/access.log

# Find errors in syslog, displaying matching lines with line numbers
grep -n "ERROR" /var/log/syslog

# Replace database server address inside configuration file
sed -i 's/db-dev/db-prod/g' config.yaml
```"""
        },
        {
            "filename": "18. Curl vs Wget.md",
            "title": "Curl vs Wget",
            "content": """### Command Syntax Comparison
- **Download a script and run it directly**:
  ```bash
  curl -fsSL https://get.docker.com | sh
  ```
- **Unattended file download with wget**:
  ```bash
  wget -c --retry-connrefused --tries=50 https://example.com/largefile.tar.gz
  ```
- **Send API PUT call using curl**:
  ```bash
  curl -X PUT -H "Content-Type: application/json" -d '{"active":true}' https://api.site.com/v1/users/1
  ```"""
        },
        {
            "filename": "19. Elastic IP Association.md",
            "title": "Elastic IP Association",
            "content": """### AWS Elastic IP Configurations
Elastic IP addresses are used for public services requiring fixed endpoints (e.g. gateway routers, NAT proxies).

### Association command using AWS CLI
```bash
aws ec2 associate-address \\
    --allocation-id eipalloc-0123456789abcdef0 \\
    --instance-id i-9876543210fedcba0 \\
    --allow-reassociation
```"""
        },
        {
            "filename": "20. Linux Troubleshooting.md",
            "title": "Linux Troubleshooting",
            "content": """### Standard Operations Runbook

#### Symptom: Disk Full (No Space Left)
1. run `df -h` to see which filesystem is full.
2. Run `du -sh /*` recursively to find directory sizes.
3. Clean log files: `cat /dev/null > /var/log/app.log`.
4. Delete temporary logs: `find /tmp -type f -atime +10 -delete`.

#### Symptom: Port Conflict
1. run `ss -tulpn` to check which process PID is listening on the port.
2. Kill the offending process: `sudo kill -9 <PID>`.

#### Symptom: High CPU / Load Average
1. View real-time resource allocations using `htop` or `top`.
2. Inspect kernel parameters and messages using `dmesg -T`."""
        },
        {
            "filename": "21. Namespaces & Cgroups.md",
            "title": "Namespaces & Cgroups",
            "content": """### Container Isolation Mechanics
- **Linux Namespaces**: Provide process isolation. Types include:
  - `pid` (Process ID isolation).
  - `net` (Network routing and interfaces).
  - `mnt` (Filesystem mount namespaces).
  - `ipc` (Interprocess communication memory segment).
  - `uts` (Hostnames and domain names).
- **Cgroups (Control Groups)**: Enforce hardware constraints. They prevent a single container from starving host resources (CPU, Memory, Disk I/O limits). Set limits in `/sys/fs/cgroup` directory."""
        },
        {
            "filename": "22. Shell Scripting Hands-on.md",
            "title": "Shell Scripting Hands-on",
            "content": """### Interactive Shell Script Examples

```bash
#!/bin/bash
set -euo pipefail

# Variable declaration
DB_NAME="production_db"

# Loop iteration
for i in {1..5}; do
    echo "Processing database batch: $i"
done

# Logical conditions check
if pg_isready -h localhost -d "$DB_NAME"; then
    echo "Database connection verified."
else
    echo "ERROR: Database is offline!" >&2
    exit 1
fi
```"""
        }
    ]
}

# Generate part 1 (Modules 1-3)
for mod_name, topics in syllabus_part1.items():
    mod_path = os.path.join(base_dir, mod_name)
    os.makedirs(mod_path, exist_ok=True)
    for topic in topics:
        sanitized_fn = sanitize_filename(topic["filename"])
        file_path = os.path.join(mod_path, sanitized_fn)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"# {topic['title']}\n\n{topic['content']}\n")

print("Generated Module 1-3 detailed files successfully.")
