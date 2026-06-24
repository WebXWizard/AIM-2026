# Module 1: Linux - 04: Networking & Monitoring

This module covers Linux networking commands, SSH communication, system log architectures, cron task automation, and diagnostic monitoring utilities.

---

## STEP 1: THEORY

### 1. What are Linux Networking, SSH, and Log Systems?
- **Networking Commands**: CLI tools (like `ping`, `ss`, `netstat`, `curl`) used to diagnose network connections, query open ports, and resolve DNS.
- **SSH (Secure Shell)**: A cryptographic network protocol for operating network services securely over an unsecured network (typically remote terminal administration).
- **Log System**: The journaling mechanisms (`rsyslog`, `journald`) that record kernel events, system service logs, and application logs into file paths like `/var/log`.
- **Cron Jobs**: A time-based job scheduler daemon in Linux that runs automated tasks (scripts, commands) at scheduled intervals.

### 2. Why Were They Created?
- Before SSH, administrators used `telnet`, which transmitted passwords and command sequences in plaintext over the wire, allowing attackers to sniff keys easily.
- Before system loggers, applications had to manage their own file handlers, leading to disorganized logs that were difficult to track or rotate.

### 3. What Problem Do They Solve?
- Networking tools let you identify exactly where a connection is dropping (gateway, DNS, firewall).
- Cron jobs automate routine tasks like backups, log cleaning, and service restarts so humans don't have to trigger them manually.

### 4. Real-World Example
Every midnight, a cron job script automatically runs to clean up session tokens, compress daily server access logs, and upload them to AWS S3.

### 5. Interview Explanation
> *"Networking and logging are core layers of Linux administration. SSH provides secure remote server access using public-key cryptography. Logs are centrally processed via `syslog` or `journald` and stored in `/var/log`. Cron manages scheduled automation by polling the crontab entries every minute."*

---

## STEP 2: ARCHITECTURE

Here is the connection exchange of an SSH Client-Server asymmetric handshake:

```text
    [ SSH Client ]                                   [ SSH Server ]
          │                                                │
          │ ─── 1. TCP Handshake on Port 22 ─────────────> │
          │ <── 2. Protocol Version Exchange ────────────  │
          │                                                │
          │ ─── 3. Negotiate Encryption Algorithms ──────> │
          │ <── 4. Key Exchange (Diffie-Hellman) ────────  │
          │                                                │
          │ ─── 5. Authenticate via Private Key ─────────> │
          │                                                │
          ▼                                                ▼
   [ Encrypted Session Established (Symmetric Encryption Key) ]
```

Here is how logs flow from processes to disk:
```text
  [ Processes ] ────────> [ Systemd Journald ] ───(forward)───> [ Rsyslog ]
                                                                     │
                                                                     ▼
                                                             /var/log/syslog
                                                             /var/log/auth.log
```

---

## STEP 3: HANDS-ON LAB

### 1. Networking Diagnostics & Job Scheduling

#### Check listening ports and sockets:
```bash
ss -tulpn
```
* **ss**: Utility to investigate sockets.
* **-t**: Display TCP sockets.
* **-u**: Display UDP sockets.
* **-l**: Show only listening sockets.
* **-p**: Show the process using the socket.
* **-n**: Show numerical port numbers instead of service names.
* *Expected Output*: Lists columns containing Local Address, Port, and Process Name (e.g. `127.0.0.1:8080` used by `node`).

#### Securely copy a file to a remote server:
```bash
scp -i ~/.ssh/mykey.pem file.txt ubuntu@54.210.15.30:/tmp/
```
* **scp**: Secure copy command (uses SSH for transfer).
* **-i**: Identify file (path to private key).
* **ubuntu@54.210.15.30:/tmp/**: Target username, public IP, and destination folder.

#### Schedule a Cron Job:
Open the crontab editor:
```bash
crontab -e
```
Add the following line to append system disk usage stats to a log file every 5 minutes:
```cron
*/5 * * * * df -h >> /home/ubuntu/disk_usage.log
```
* *Syntax*: Minute (`*/5` for every 5th minute), Hour (`*`), Day of Month (`*`), Month (`*`), Day of Week (`*`), followed by the command to execute.

---

## STEP 4: DEEP DIVE

### 1. Network Socket States
When debugging applications, look at socket states in `netstat` or `ss`:
- **LISTEN**: The server container is ready to accept incoming connections on that port.
- **ESTABLISHED**: Active connection between client and server.
- **TIME_WAIT**: Connection closed, but the socket is reserved briefly to ensure any delayed packets are received.

### 2. Log Rotation
Applications generate gigabytes of logs daily. If left unchecked, logs will fill the system disk and crash the server. Linux uses the `logrotate` utility to automatically:
- Compress old logs (e.g., `.log` to `.log.1.gz`).
- Delete logs older than a specific threshold (e.g., 30 days).
- Create a fresh, empty log file to continue writing.

---

## STEP 5: TROUBLESHOOTING

### 1. SSH Connection Timeout
- **Error**: `ssh: connect to host 54.210.15.30 port 22: Connection timed out`
- **Cause**: Firewall or AWS Security Group is blocking inbound traffic on port 22.
- **Fix**: Check AWS Security Group rules and verify your public IP is allowed.

### 2. Cron Job Does Not Execute
- **Error**: The cron task failed to run, but running the script manually works.
- **Cause**: Cron runs in a minimal environment shell and does not inherit your user’s `$PATH`.
- **Fix**: Use absolute paths for all commands inside the cron file (e.g., use `/usr/bin/python3` instead of just `python3`).

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What port does SSH use by default?
  - **A**: Port `22`.
- **Q**: What utility displays your network interface configurations and IP address?
  - **A**: `ip addr` (or `ifconfig` in older systems).

### 2. Intermediate Questions
- **Q**: What is the difference between `curl` and `wget`?
  - **A**: `curl` is designed to send and receive data via various protocols (HTTP, FTP, etc.) and outputs to stdout by default. `wget` is a dedicated CLI tool to download files recursively from HTTP/FTP directly to disk.
- **Q**: How do you review log events specifically for user authorization and SSH login histories?
  - **A**: Read the file `/var/log/auth.log` (on Ubuntu/Debian) or `/var/log/secure` (on RHEL/CentOS).

### 3. Advanced Questions
- **Q**: Explain the connection states differences between `TCP` and `UDP` at the socket level.
  - **A**: TCP is connection-oriented, requiring a 3-way handshake (`SYN`, `SYN-ACK`, `ACK`) before sending data and tracking packets. UDP is connectionless; it fires packets without checking if the receiver is active, resulting in lower overhead but no reliability.
- **Q**: How would you troubleshoot a server showing extremely high packet latency and dropped connections?
  - **A**: Run `ping` to test latency, `traceroute` to identify which network hop is dropping packets, and `tcpdump` to capture raw packets for inspection in Wireshark.

### 4. Scenario-Based Questions
- **Q**: *"We set up a cron job to sync database backups to S3, but we never get logs when it fails. How do you configure it so errors are saved?"*
  - **A**: Redirect standard error to a log file: `0 2 * * * /usr/local/bin/sync.sh >> /var/log/backup.log 2>&1`. The `2>&1` redirects stderr (2) to stdout (1), capturing both in the file.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Uber (Bastion Hosts / SSH Gateways)
Uber manages thousands of microservices. Engineers do not connect directly to backend databases. They connect to highly secured **Bastion Hosts** using multi-factor SSH keys. The bastion records and audits all commands before proxying them to internal databases.

---

## STEP 8: PROJECT

Let's write a script to monitor memory usage and schedule it with Cron:

```bash
#!/bin/bash
# mem_monitor.sh - Alerts if memory usage exceeds 85%

THRESHOLD=85
CURRENT_MEM=$(free | grep Mem | awk '{print $3/$2 * 100.0}' | cut -d. -f1)

if [ "$CURRENT_MEM" -gt "$THRESHOLD" ]; then
    echo "CRITICAL: Memory usage is at ${CURRENT_MEM}% on $(hostname)" >> /var/log/system_alerts.log
fi
```
*Save to `/usr/local/bin/mem_monitor.sh` and set crontab: `*/5 * * * * /usr/local/bin/mem_monitor.sh`*.

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Generate an SSH key pair using `ssh-keygen` and view the public key fingerprint.
2. Find the process currently using port 80 or 8080 using `ss` or `lsof`.
3. Check the last 20 login attempts in `/var/log/auth.log` using `grep`.
4. Ping `google.com` exactly 5 times and print the average latency.
5. Create a cron task that runs every Monday at 3 AM.

### Debugging Tasks (5)
1. **Scenario**: You run `ping google.com` and get `Temporary failure in name resolution`. *Fix*: Check DNS configuration in `/etc/resolv.conf`.
2. **Scenario**: You cannot copy files via SCP: `Permission denied (publickey)`. *Fix*: Provide the correct path to the private key matching the server's authorized keys.
3. **Scenario**: Disk space is full from a `/var/log/syslog` file that is 50GB. *Fix*: Truncate the file using `> /var/log/syslog` (do not delete the file itself, or services will fail to write to it) and configure `logrotate`.
4. **Scenario**: A cron job script fails because it cannot find the `aws` CLI tool. *Fix*: Declare the absolute path to AWS (e.g., `/usr/local/bin/aws`) inside the script.
5. **Scenario**: SSH logins are extremely slow. *Fix*: Disable DNS reverse lookups in SSH config by setting `UseDNS no` in `/etc/ssh/sshd_config` and restarting ssh.

---

## STEP 10: REVISION NOTES

### Core Networking & Log Commands
- `ip addr`: View network interface IP addresses.
- `ss -tulpn`: Check listening TCP/UDP ports.
- `curl -I <URL>`: Fetch HTTP header response.
- `tail -n 100 /var/log/syslog`: Read last 100 system logs.
- `journalctl -xe`: Read recent systemd errors.
- `ssh-copy-id ubuntu@<IP>`: Copy public key to remote host.
