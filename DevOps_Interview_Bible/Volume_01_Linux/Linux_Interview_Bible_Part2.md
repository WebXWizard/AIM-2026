# 📘 DevOps Interview Bible - Volume 1: Linux (Part 2: Q51 to Q100)

> **Domain:** Linux Networking, Storage (LVM), Production Outage Scenarios & Performance Tuning  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** Questions 51 - 100

---

## 📑 Table of Contents (Part 2)
- [Section 6: Linux Networking & Firewalls (Q51 - Q65)](#section-6-linux-networking--firewalls-q51---q65)
- [Section 7: Storage, Disk & LVM Management (Q66 - Q78)](#section-7-storage-disk--lvm-management-q66---q78)
- [Section 8: SSH Security & Hardening (Q79 - Q85)](#section-8-ssh-security--hardening-q79---q85)
- [Section 9: Real-World Production Outage Troubleshooting (Q86 - Q95)](#section-9-real-world-production-outage-troubleshooting-q86---q95)
- [Section 10: Performance Tuning & Essential Cheatsheet (Q96 - Q100)](#section-10-performance-tuning--essential-cheatsheet-q96---q100)

---

## Section 6: Linux Networking & Firewalls (Q51 - Q65)

### Q51: How do you inspect network sockets, listening ports, and active TCP connections?
**Answer:**
Modern Linux uses `ss` (Socket Statistics) which replaces legacy `netstat`.

```bash
# Display all listening TCP (-t) and UDP (-u) ports with process names (-p) and numeric IPs (-n)
sudo ss -tulpn

# Count active TCP connection states (ESTABLISHED, TIME_WAIT, SYN_SENT)
ss -ant | awk '{print $1}' | sort | uniq -c

# Show process listening on Port 80
sudo ss -tulpn | grep :80
```

---

### Q52: What is the difference between `ip` command suite and `ifconfig`?
**Answer:**
`ifconfig` and `route` belong to the deprecated `net-tools` package (unmaintained since 2009). The `iproute2` package (`ip` command) is the modern standard.

| Task | Legacy `net-tools` | Modern `iproute2` (`ip`) |
| :--- | :--- | :--- |
| **Show Interfaces & IPs** | `ifconfig` | `ip addr show` or `ip a` |
| **Show Routing Table** | `route -n` or `netstat -rn` | `ip route show` or `ip r` |
| **Enable Interface** | `ifconfig eth0 up` | `ip link set eth0 up` |
| **Add IP Address** | `ifconfig eth0:1 10.0.0.5/24` | `ip addr add 10.0.0.5/24 dev eth0` |

---

### Q53: Explain DNS Resolution configuration files in Linux (`/etc/resolv.conf`, `/etc/hosts`, `/etc/nsswitch.conf`).
**Answer:**
1. `/etc/nsswitch.conf`: Defines resolution search order (e.g. `hosts: files dns` means check `/etc/hosts` first, then DNS).
2. `/etc/hosts`: Static local IP-to-hostname mapping override file.
3. `/etc/resolv.conf`: Specifies upstream DNS Nameservers (e.g. `nameserver 8.8.8.8` or `nameserver 1.1.1.1`).

---

### Q54: How do you test DNS resolution and troubleshoot DNS latency?
**Answer:**
```bash
# Perform detailed DNS lookup for domain
dig example.com +trace

# Quick DNS lookup with query duration
dig @8.8.8.8 api.github.com

# Reverse DNS lookup (IP to Hostname)
dig -x 140.82.121.4

# Simple hostname IP lookup
nslookup example.com
```

---

### Q55: How do you verify TCP connectivity to a remote host and port?
**Answer:**
```bash
# 1. Test TCP port 443 connectivity using Netcat (nc)
nc -zvw3 db.production.internal 5432

# 2. Test TCP port using Bash built-in device socket
timeout 3 bash -c '</dev/tcp/10.0.1.50/80' && echo "Port 80 OPEN" || echo "Port 80 CLOSED"

# 3. Test HTTP response headers via curl
curl -Iv https://example.com:443
```

---

### Q56: What is `iptables` and what are the 3 main default chains?
**Answer:**
`iptables` is a firewall user-space tool that interfaces with the Linux kernel **Netfilter** packet filtering framework.

**3 Main Chains in `filter` table:**
1. **INPUT:** Controls incoming network packets destined for the local server.
2. **OUTPUT:** Controls outgoing network packets originating from the local server.
3. **FORWARD:** Controls packets routed *through* the server (essential for Docker and Kubernetes pods).

---

### Q57: Write `iptables` rules to allow SSH (22), HTTP (80), and drop all other incoming traffic.
**Answer:**
```bash
# 1. Allow loopback interface traffic
sudo iptables -A INPUT -i lo -j ACCEPT

# 2. Allow established and related connections
sudo iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT

# 3. Allow incoming SSH (Port 22)
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT

# 4. Allow incoming HTTP (Port 80)
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT

# 5. Set default policy to DROP all other incoming packets
sudo iptables -P INPUT DROP
```

---

### Q58: What is UFW (Uncomplicated Firewall) and how do you configure it on Ubuntu?
**Answer:**
UFW is a user-friendly frontend CLI wrapper around `iptables` on Ubuntu.

```bash
# Enable UFW
sudo ufw enable

# Allow SSH and Nginx Full profile
sudo ufw allow 22/tcp
sudo ufw allow "Nginx Full"

# Restrict SSH access only to specific office IP 203.0.113.50
sudo ufw allow from 203.0.113.50 to any port 22

# Check UFW status with line numbers
sudo ufw status numbered
```

---

### Q59: How does Docker manage networking using `iptables`?
**Answer:**
When Docker starts, it creates a custom `DOCKER` chain inside `iptables`.
When you run `docker run -p 8080:80 nginx`, Docker automatically inserts `iptables` DNAT (Destination Network Address Translation) rules pointing incoming traffic on host port 8080 to the internal container IP on port 80.
*Warning:* Docker bypasses standard UFW rules because it inserts rules into `iptables` before UFW chains.

---

### Q60: What is Network Address Translation (NAT) and Masquerading?
**Answer:**
* **SNAT (Source NAT):** Modifies the source IP of outgoing packets (used when private subnet servers access the public internet via NAT Gateway).
* **DNAT (Destination NAT):** Modifies the destination IP/port of incoming packets (used for port forwarding).
* **IP Masquerade:** A dynamic form of SNAT used when public IP is dynamically assigned.

```bash
# Enable IP Masquerading for outbound traffic on eth0
sudo iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
```

---

### Q61: What is `tcpdump` and how do you capture packets for troubleshooting?
**Answer:**
`tcpdump` is a command-line packet analyzer tool.

```bash
# Capture 100 packets on interface eth0 on Port 80 and save to pcap file
sudo tcpdump -i eth0 port 80 -c 100 -w web_traffic.pcap

# Read captured pcap file in ASCII format
tcpdump -r web_traffic.pcap -A

# Capture traffic between local server and host 10.0.1.25
sudo tcpdump -i any host 10.0.1.25
```

---

### Q62: Explain `TIME_WAIT` state in TCP connections and how to handle TCP socket exhaustion.
**Answer:**
`TIME_WAIT` is the mandatory 2 MSL (Maximum Segment Lifetime, ~60 seconds) wait state after an active TCP socket close to ensure lingering packets are delivered.

**Problem:** High-volume reverse proxies (like Nginx hitting backend APIs) can exhaust all ephemeral port ranges (`32768-60999`), causing `Cannot assign requested address` errors.

**Fix via Kernel Sysctl:**
```bash
# Enable reuse of TIME_WAIT sockets for outgoing connections
sudo sysctl -w net.ipv4.tcp_tw_reuse=1

# Expand ephemeral port range
sudo sysctl -w net.ipv4.ip_local_port_range="1024 65535"
```

---

### Q63: What is MTU (Maximum Transmission Unit)? What happens if MTU is mismatched?
**Answer:**
**MTU** is the maximum size (in bytes) of a single network packet frame transmitted without fragmentation. Default Ethernet MTU is **1500 bytes** (Jumbo frames use **9000 bytes**).

* **Mismatch Issue:** If a packet exceeds path MTU and has the `DF` (Don't Fragment) flag set, the packet is silently dropped (Blackhole Connection), causing random hanging during large payload file transfers or Docker overlay networking (e.g. VXLAN requires lower MTU ~1450).

---

### Q64: What is `traceroute` / `mtr` and how does it work?
**Answer:**
`traceroute` sends packets with incrementally increasing **TTL (Time to Live)** values starting from TTL=1. Each intermediate router decrements TTL, drops the packet when TTL=0, and returns an `ICMP Time Exceeded` message, exposing every hop path to destination.

* **`mtr` (My Traceroute):** Combines `ping` and `traceroute` into a real-time diagnostic output showing latency and packet loss per hop.

```bash
mtr --report --report-cycles 10 api.aws.com
```

---

### Q65: How do you check bandwidth consumption per process?
**Answer:**
```bash
# Real-time bandwidth usage per process using nethogs
sudo nethogs eth0

# Network utilization per interface using iftop
sudo iftop -i eth0
```

---

## Section 7: Storage, Disk & LVM Management (Q66 - Q78)

### Q66: What is LVM (Logical Volume Manager)? Explain PV, VG, and LV.
**Answer:**
LVM provides flexible, dynamic disk management allowing virtual storage expansion without downtime.

```text
[ Physical Disk /dev/sdb ]     [ Physical Disk /dev/sdc ]
            |                              |
            v                              v
[ Physical Volume (PV 1) ]     [ Physical Volume (PV 2) ]
            +------------------------------+
                           |
                           v
              [ Volume Group (VG: app_vg) ]
                           |
            +--------------+--------------+
            |                             |
            v                             v
[ Logical Volume (LV: data) ]  [ Logical Volume (LV: logs) ]
            |                             |
            v                             v
   Ext4 File System              XFS File System
```

1. **PV (Physical Volume):** Raw disk partition (e.g. `/dev/sdb1`, `/dev/sdc`).
2. **VG (Volume Group):** Central storage pool created by combining multiple Physical Volumes.
3. **LV (Logical Volume):** Virtual partition allocated from Volume Group, formatted with a filesystem (Ext4/XFS), and mounted.

---

### Q67: Write complete step-by-step commands to create an LVM volume and mount it.
**Answer:**
```bash
# 1. Create Physical Volume on raw disk /dev/sdb
sudo pvcreate /dev/sdb

# 2. Create Volume Group named 'datavg'
sudo vgcreate datavg /dev/sdb

# 3. Create Logical Volume named 'datalv' of size 50GB from 'datavg'
sudo lvcreate -L 50G -n datalv datavg

# 4. Format Logical Volume with Ext4 filesystem
sudo mkfs.ext4 /dev/datavg/datalv

# 5. Create Mount Directory and Mount Volume
sudo mkdir -p /mnt/data
sudo mount /dev/datavg/datalv /mnt/data
```

---

### Q68: How do you dynamically extend an LVM Logical Volume and Filesystem online without downtime?
**Answer:**
```bash
# 1. Add extra 20GB space to the Logical Volume
sudo lvextend -L +20G /dev/datavg/datalv

# 2. Resize the underlying File System (Ext4)
sudo resize2fs /dev/datavg/datalv

# (If formatted with XFS filesystem instead of Ext4, use xfs_growfs):
# sudo xfs_growfs /mnt/data
```

---

### Q69: What is `/etc/fstab` and why is `nofail` option crucial for cloud servers?
**Answer:**
`/etc/fstab` contains persistent filesystem mount configurations loaded during system boot.

```text
# Device UUID                               Mount Point    Type   Options             Dump Pass
UUID=a1b2c3d4-5678-90ab-cdef-1234567890ab  /mnt/data      ext4   defaults,nofail     0    2
```

* **`nofail` Importance:** If a secondary cloud block storage EBS volume fails to attach or is missing during boot, without `nofail`, Linux will fail boot process and hang in emergency maintenance shell!

---

### Q70: How do you find the UUID of a disk partition?
**Answer:**
```bash
# Display block device attributes including UUIDs and Filesystem types
sudo blkid
```

---

### Q71: What is the difference between `df` and `du`?
**Answer:**
* `df` (Disk Free): Queries the filesystem kernel metadata to show overall disk space utilization per mount point. Fast.
* `du` (Disk Usage): Recursively traverses directory trees and sums up space occupied by individual files. Slower.

---

### Q72: How do you find the top 10 largest files/directories consuming disk space?
**Answer:**
```bash
# Find top 10 largest files in /var directory
sudo du -ah /var | sort -rh | head -n 10

# Find files larger than 100MB across entire filesystem
sudo find / -type f -size +100M -exec ls -lh {} +
```

---

### Q73: What is swap partition vs swap file?
**Answer:**
* **Swap Partition:** Dedicated raw disk block partition assigned exclusively for swapping. Harder to resize.
* **Swap File:** A pre-allocated file created within an existing filesystem. Easy to resize dynamically without repartitioning.

---

### Q74: What is IOPS and I/O Wait (%iowait)? How do you detect disk I/O bottlenecks?
**Answer:**
* **IOPS:** Input/Output Operations Per Second supported by storage device.
* **`%iowait`:** Percentage of CPU time spent idle waiting for disk I/O requests to complete. High `%iowait` (>20%) indicates slow disk storage bottleneck.

**Detection Commands:**
```bash
# Display detailed disk throughput (KB/s, IOPS, %util) updated every 2 seconds
iostat -xz 2
```
*Look at `%util` column: If `%util` is near 100%, the storage device is saturated!*

---

### Q75: Explain RAID levels: RAID 0, RAID 1, RAID 5, RAID 10.
**Answer:**
* **RAID 0 (Striping):** High performance, 0 fault tolerance (If 1 disk fails, all data is lost).
* **RAID 1 (Mirroring):** 100% Redundancy (Data written identically to 2 disks). 50% capacity usable.
* **RAID 5 (Striping + Distributed Parity):** Tolerates 1 disk failure. Requires minimum 3 disks.
* **RAID 10 (Striping + Mirroring):** Combines speed of RAID 0 and redundancy of RAID 1. Requires minimum 4 disks.

---

### Q76: How do you safely check for bad blocks/errors on an Ext4 filesystem?
**Answer:**
Unmount filesystem first, then run `fsck`:

```bash
# Unmount drive
sudo umount /dev/sdb1

# Force check and automatically repair Ext4 filesystem
sudo fsck.ext4 -f /dev/sdb1
```

---

### Q77: What is file system journaling (e.g. Ext4 vs Ext3 vs XFS)?
**Answer:**
Journaling writes disk modification metadata into a dedicated **Journal log** before commiting changes to main storage.
If power fails mid-write, during boot, the system replays the journal in seconds to repair structure, avoiding hours of `fsck` scans.

---

### Q78: How do you wipe a disk partition securely?
**Answer:**
```bash
# Fill partition with random garbage data
sudo dd if=/dev/urandom of=/dev/sdb1 bs=4M status=progress
```

---

## Section 8: SSH Security & Hardening (Q79 - Q85)

### Q79: How does SSH Public/Private Key Authentication work under the hood?
**Answer:**

```text
[ Client (Laptop) ]                                [ Remote Linux Server ]
Holds: id_rsa (Private Key)                   Holds: ~/.ssh/authorized_keys (Public Key)
       |                                                       |
       +---> 1. Client initiates connection request ------------>|
       |<--- 2. Server sends Random Challenge string ---------+
       |                                                       
 3. Signs Challenge with Private Key
       |
       +---> 4. Sends Signature back to Server --------------->|
                                                         5. Verifies signature
                                                            using Public Key
                                                               |
                                                         [ Access Granted ]
```

---

### Q80: What permissions MUST be set on `~/.ssh` directory and `authorized_keys` file?
**Answer:**
SSH strictly enforces file permissions for security; if permissions are too open, SSH rejects login!

```bash
# Home Directory permissions
chmod 700 ~/.ssh

# Authorized keys permissions
chmod 600 ~/.ssh/authorized_keys

# Private Key (id_rsa) permissions on client
chmod 600 ~/.ssh/id_rsa
```

---

### Q81: How do you harden SSH server configuration (`/etc/ssh/sshd_config`) for Production?
**Answer:**
Edit `/etc/ssh/sshd_config`:

```ini
# Disable root login
PermitRootLogin no

# Disable password authentication (Enforce SSH Keys)
PasswordAuthentication no

# Change default port 22 to custom port
Port 2222

# Restrict allowed user logins
AllowUsers devopsdeployer adminuser

# Disable empty passwords
PermitEmptyPasswords no

# Set idle session disconnect timeout (5 minutes)
ClientAliveInterval 300
ClientAliveCountMax 0

# Disable X11 forwarding
X11Forwarding no
```

Apply changes:
```bash
sudo sshd -t  # Validate syntax first!
sudo systemctl restart sshd
```

---

### Q82: How do you set up SSH Port Forwarding / Tunnels?
**Answer:**
1. **Local Port Forwarding:** Access a private DB inside AWS VPC via Bastion Host.
   ```bash
   # Forwards local port 5433 to remote DB port 5432 via Bastion
   ssh -L 5433:private-db.aws.internal:5432 user@bastion-host.com
   ```
2. **Dynamic SOCKS Proxy:** Route web traffic securely through server.
   ```bash
   ssh -D 9090 user@remote-server.com
   ```

---

### Q83: What is SSH Jump Host (Bastion) and how to configure `~/.ssh/config`?
**Answer:**
Instead of typing complex commands to jump through a Bastion host, configure `~/.ssh/config`:

```text
Host bastion
    HostName bastion.example.com
    User ec2-user
    IdentityFile ~/.ssh/id_rsa

Host private-server
    HostName 10.0.1.50
    User ubuntu
    IdentityFile ~/.ssh/id_rsa
    ProxyJump bastion
```
*Now simply connect directly via:* `ssh private-server`

---

### Q84: What is Fail2ban and how does it prevent SSH brute-force attacks?
**Answer:**
Fail2ban scans authentication log files (`/var/log/auth.log`) for repeated failed login attempts. Upon detecting brute-force patterns (e.g. 5 failures in 10 minutes), it automatically inserts temporary `iptables` drop rules banning the attacker's IP address.

---

### Q85: How do you generate SSH key pairs using modern Ed25519 algorithm?
**Answer:**
```bash
# Generate high-security Ed25519 SSH Key Pair with email comment
ssh-keygen -t ed25519 -C "admin@company.com"
```

---

## Section 9: Real-World Production Outage Troubleshooting (Q86 - Q95)

### Q86: Production Outage 1: Server CPU is at 100%. Step-by-step diagnostic workflow.
**Answer:**
1. Run `top` or `htop` to identify the top CPU-consuming PID and user owner.
2. Check thread details: `top -H -p <PID>`.
3. Inspect system calls of the spinning PID:
   ```bash
   sudo strace -c -p <PID>
   ```
4. Verify if process is processing external traffic:
   ```bash
   sudo lsof -p <PID> | grep ESTABLISHED
   ```
5. If process is an app daemon, generate thread dump or restart service gracefully: `systemctl reload <service>`.

---

### Q87: Production Outage 2: Web app returns "502 Bad Gateway". How do you isolate the issue?
**Answer:**
"502 Bad Gateway" means Nginx proxy cannot talk to backend application upstream server.

```mermaid
graph LR
    User -->|Port 80/443| Nginx[Nginx Proxy]
    Nginx --X CONNECTION REFUSED X--> App[Node.js / Python API :5000]
```

1. Check Nginx Error Logs:
   ```bash
   tail -f /var/log/nginx/error.log
   ```
2. Verify if Backend Service is active and running:
   ```bash
   systemctl status backend-app
   ```
3. Check if Backend is listening on the expected port (e.g. 5000):
   ```bash
   sudo ss -tulpn | grep 5000
   ```
4. Test direct curl connection to backend bypassing Nginx:
   ```bash
   curl -i http://127.0.0.1:5000/health
   ```

---

### Q88: Production Outage 3: Server disk is 100% full (`df -h = 100%`). How to recover without crashing database?
**Answer:**
1. Locate culprit large files safely:
   ```bash
   sudo du -Sh /var/log | sort -rh | head -n 10
   ```
2. **CRITICAL:** Do NOT `rm` active log files directly (held open by processes)!
3. **Safe Truncation:** Clear content while keeping file handle open:
   ```bash
   sudo truncate -s 0 /var/log/nginx/access.log
   ```
4. Compress old rotated log files:
   ```bash
   gzip /var/log/app/*.log.1
   ```
5. Trigger system cleanups:
   ```bash
   docker system prune -af  # If Docker is running
   ```

---

### Q89: Production Outage 4: Server hangs with High `%iowait`. How to pinpoint the bad process?
**Answer:**
1. Run `iostat -xz 1` to check which disk device (`sda`, `nvme0n1`) has high `%util` and `await`.
2. Run `iotop -o` to display processes actively writing/reading to disk in real-time.
3. Identify process causing heavy disk thrashing (e.g. unindexed database queries or misconfigured log output).

---

### Q90: Production Outage 5: "Connection Refused" vs "Connection Timed Out". Explain the network difference.
**Answer:**
* **"Connection Refused":** The packet reached target server, but **no service is listening on target port**, or `iptables` active rule returned an explicit `REJECT` packet.
* **"Connection Timed Out":** The packet was silently dropped en route. Caused by network routing issues, cloud Security Group blocking traffic, or firewall `DROP` policy.

---

### Q91: Production Outage 6: "Too many open files" (Errno 24). How to fix permanently?
**Answer:**
The process exceeded maximum file descriptors limit (`ulimit -n`).

**Fix:**
1. Check current limits of PID:
   ```bash
   cat /proc/<PID>/limits | grep "Max open files"
   ```
2. Increase limits in `/etc/security/limits.conf`:
   ```text
   *         soft    nofile      65536
   *         hard    nofile      65536
   ```
3. For Systemd services, add to service file:
   ```ini
   LimitNOFILE=65536
   ```

---

### Q92: Production Outage 7: DNS resolution failure inside server. How to debug?
**Answer:**
1. Check `/etc/resolv.conf` for valid nameservers.
2. Test resolution against public DNS: `dig @8.8.8.8 google.com`.
3. Verify local DNS stub resolver (`systemd-resolved`):
   ```bash
   systemctl status systemd-resolved
   ```
4. Test local hosts resolution order in `/etc/nsswitch.conf`.

---

### Q93: Production Outage 8: Memory Leak detection. How to track increasing process RAM over time?
**Answer:**
1. Track RSS (Resident Set Size) memory using `ps`:
   ```bash
   ps -o pid,user,%mem,rss,cmd -p <PID>
   ```
2. Monitor memory growth periodically using a simple loop:
   ```bash
   while true; do ps -o rss= -p <PID>; sleep 10; done
   ```
3. Capture heap dump or profile memory usage using language-specific APM tools (e.g. Node `--inspect` or Valgrind).

---

### Q94: Production Outage 9: Network packet drop detection.
**Answer:**
```bash
# Display netstat drop counters
netstat -s | grep -i "buffer errors\|dropped"

# Check interface dropped packet statistics
ip -s link show eth0
```

---

### Q95: Production Outage 10: Server unresponsive to SSH input. How to recover?
**Answer:**
1. Connect via **AWS EC2 Serial Console** or Out-of-band IPMI/KVM management interface.
2. Send Magic SysRq commands to safely reboot hanging kernel without corrupting disk:
   * `REISUB` sequence via kernel console triggers sync and safe reboot.

---

## Section 10: Performance Tuning & Essential Cheatsheet (Q96 - Q100)

### Q96: What is `logrotate` and how do you configure log rotation?
**Answer:**
`logrotate` prevents disk filling by periodically truncating, compressing, and archiving log files.

#### File: `/etc/logrotate.d/nginx`
```text
/var/log/nginx/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data adm
    sharedscripts
    postrotate
        if [ -f /var/run/nginx.pid ]; then
            kill -USR1 `cat /var/run/nginx.pid`
        fi
    endscript
}
```

---

### Q97: What is Cron? How do you schedule jobs and view cron logs?
**Answer:**
Cron syntax: `[Minute] [Hour] [Day of Month] [Month] [Day of Week] [Command]`

```bash
# Edit crontab for current user
crontab -e

# Run backup script every night at 2:30 AM
30 2 * * * /usr/local/bin/backup.sh >> /var/log/backup.log 2>&1

# List cron jobs
crontab -l

# View cron execution logs
grep CRON /var/log/syslog
```

---

### Q98: Top 15 Master Commands Cheatsheet every DevOps Engineer MUST know.
**Answer:**

```bash
# 1. System Load & Uptime
uptime

# 2. Memory Breakdown
free -h

# 3. Disk Space Usage
df -h

# 4. Inode Usage
df -i

# 5. Live Process Monitor
htop

# 6. Socket & Port Listening
sudo ss -tulpn

# 7. Real-Time System Log Tail
sudo journalctl -u nginx -f -n 100

# 8. Find Files Modified in last 24h
find /var/www/ -type f -mtime -1

# 9. Find Process Holding File Open
lsof /var/log/nginx/access.log

# 10. Trace System Calls
strace -c -p <PID>

# 11. Trace Packet Routing
mtr 8.8.8.8

# 12. Check Disk I/O Bottlenecks
iostat -xz 2

# 13. Check Bandwidth Usage per Process
sudo nethogs

# 14. Synchronize Directories via SSH
rsync -avz -e ssh /local/dir/ user@remote:/remote/dir/

# 15. Check File Access ACLs
getfacl /etc/shadow
```

---

### Q99: What is `rsync` and why is it superior to `scp` for backups?
**Answer:**
`rsync` (Remote Sync) uses a delta-transfer algorithm to copy **only differences** between source and destination files, drastically saving bandwidth and time. It supports resuming interrupted transfers (`-P`) and preserving permissions (`-a`).

```bash
# Sync local directory to remote server preserving permissions, showing progress
rsync -avzP --delete /var/www/html/ ubuntu@backup-server:/backup/html/
```

---

### Q100: Top 5 Golden Rules for Linux Production Server Hardening.
**Answer:**
1. **Enforce SSH Key-Only Authentication:** Disable root direct login and password auth in `/etc/ssh/sshd_config`.
2. **Implement Firewall Restrictions (Least Privilege):** Expose ONLY mandatory ports (80, 443) to public internet; restrict SSH and DB ports to internal VPN / Bastion IP.
3. **Automate Security Patching:** Enable unattended security upgrades (`unattended-upgrades`).
4. **Configure System Resource Limits & Auditing:** Set limits on file descriptors/processes (`limits.conf`) and enable auditd logging.
5. **Separate Storage Partitions:** Keep `/var`, `/tmp`, and `/home` on separate partitions/logical volumes to prevent app log floods from corrupting the root `/` OS filesystem.
