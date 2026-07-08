# 🧪 Phase 2 Labs: Network Diagnoses & SSH Tunneling

This document contains step-by-step practical labs and assignments to master network troubleshooting, DNS diagnostics, firewall controls, and SSH configurations.

---

## 🛠️ Lab 1: Comprehensive DNS Resolution & Diagnostics

### Goal
Query external DNS records, trace resolving hierarchies, and diagnose custom name resolution rules.

### Steps

1. **Perform Basic Domain Resolution Lookup**:
   Use `nslookup` or `dig` to find the IPv4 address (A Record) of `github.com`:
   ```bash
   dig github.com
   ```
   *Identify the target IP address and the DNS server used to resolve it.*

2. **Retrieve Specific DNS Records**:
   - Query Mail Exchange (MX) records:
     ```bash
     dig google.com MX
     ```
   - Query CNAME records for AWS domain links:
     ```bash
     dig www.amazon.com CNAME
     ```

3. **Trace DNS Resolution Path**:
   Trace queries hierarchically starting from root servers down to the authoritative zones:
   ```bash
   dig +trace github.com
   ```

4. **Verify Local Nameserver Overrides**:
   - Edit the hosts file:
     ```bash
     sudo vi /etc/hosts
     ```
   - Map a dummy hostname to localhost:
     ```text
     127.0.0.1 testapp.local
     ```
   - Verify that pinging `testapp.local` routes to `127.0.0.1`:
     ```bash
     ping -c 2 testapp.local
     ```

---

## 🔒 Lab 2: SSH Port Redirection & Dynamic Port Forwarding

### Goal
Configure SSH client keys, secure daemon logins, and create secure tunnels to access remote applications running on internal networks.

### Step-by-Step Instructions

1. **Strengthen SSH Daemon Configurations**:
   - Open SSH config file:
     ```bash
     sudo vi /etc/ssh/sshd_config
     ```
   - Modify or add the following security parameters:
     ```text
     Port 2222                 # Change SSH default port from 22 to 2222
     PermitRootLogin no        # Prevent direct root access
     PasswordAuthentication no # Force key-based authentication only
     ```
   - Save and restart SSH service:
     ```bash
     sudo systemctl restart sshd
     ```

2. **Establish a Local Port Forwarding Tunnel**:
   - Scenario: A database runs on a remote server at port `5432` and is blocked from public internet access. You need to connect to it locally.
   - Run the forwarding command on your local machine:
     ```bash
     ssh -i ~/.ssh/id_rsa -L 5433:localhost:5432 -p 2222 user@remote-ip
     ```
   - *Now, connecting to `localhost:5433` on your workstation routes traffic securely to the remote database on port `5432`.*

3. **Configure Dynamic SOCKS5 Proxy**:
   - Route all web traffic through a remote server:
     ```bash
     ssh -i ~/.ssh/id_rsa -D 8080 -p 2222 user@remote-ip
     ```
   - *Configure your browser settings to use a SOCKS5 proxy pointing to `localhost:8080`.*

---

## 📝 Assignments

### Assignment 1: Port-Forwarding verification
- Run an Nginx service listening on port 80. Configure a local SSH forwarding tunnel so a local user can view the website on their machine's local port 9090. Document the command.

### Assignment 2: Firewall Lockdown (UFW)
- Configure UFW to allow only:
  - SSH connections on port 2222.
  - HTTP traffic on port 80.
  - HTTPS traffic on port 443.
- Block all other incoming ports. Document the commands.
