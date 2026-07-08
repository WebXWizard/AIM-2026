# 💻 Networking Commands & Configuration Files

This document covers essential command-line tools for network diagnostics and explains the configuration files governing local domain resolution and DNS servers lookup.

---

## 1. Local Network Configuration Files Explained

### A. Hostname Mapping Resolver (`/etc/hosts`)

This file maps hostnames to IP addresses locally. The operating system checks this file *before* querying DNS servers.

```text
127.0.0.1       localhost
# Line Explanation: Maps loopback IP (127.0.0.1) to localhost. Used for local loop test loops.

10.0.2.15       database.internal
# Line Explanation: Maps local private IP (10.0.2.15) to custom domain database.internal. Permits connecting to database engines using a friendly name.
```

### B. DNS Nameservers configuration (`/etc/resolv.conf`)

This file configures the DNS IP addresses that the operating system queries to resolve domain names.

```text
nameserver 8.8.8.8
# Line Explanation: Tells the resolver library to direct DNS queries to Google's public DNS nameserver IP (8.8.8.8) using port 53.

nameserver 1.1.1.1
# Line Explanation: Backup DNS nameserver (Cloudflare public DNS IP). Evaluated if the first server does not respond within the timeout window.

search internal.domain.com
# Line Explanation: Appends this suffix to short hostnames during DNS searches (e.g. querying "webserver" will search "webserver.internal.domain.com").
```

---

## 2. Command Reference Guide

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Domain Resolution & Diagnostic Queries

#### 1. `dig` (Domain Information Groper)
* **Syntax**: `dig [options] <domain> [record_type]`
* **Common Options**:
  * `+trace`: Traces the hierarchical DNS resolution path from root servers down to the authoritative servers.
  * `+short`: Returns only the resolved IP address, disabling long details logs.
* **Command Example**:
  ```bash
  dig github.com A
  ```
* **Output**:
  ```text
  ;; ANSWER SECTION:
  github.com.		60	IN	A	140.82.113.3
  ```
* **Production Use Case**: Checking if external DNS records have propagated or verifying target CNAME endpoints for load balancers.

#### 2. `nslookup` (Name Server Lookup)
* **Syntax**: `nslookup <domain>`
* **Command Example**:
  ```bash
  nslookup google.com
  ```
* **Production Use Case**: Quick validation of hostname resolution from a target server terminal.

---

### B. Connectivity & Routing Analysis

#### 3. `ping` (Verify Host Connectivity)
* **Syntax**: `ping [options] <host>`
* **Common Options**:
  * `-c <count>`: Number of ICMP Echo requests to send before exiting.
  * `-i <seconds>`: Interval wait time between packets.
* **Command Example**:
  ```bash
  ping -c 4 8.8.8.8
  ```
* **Production Use Case**: Testing network reachability and packet round-trip time (RTT) latencies to target nodes.

#### 4. `traceroute` (Trace Network Path Hops)
* **Syntax**: `traceroute [options] <host>`
* **Common Options**:
  * `-n`: Display IP addresses numerically instead of hostname mappings (speeds up run times).
  * `-p <port>`: Target port parameters.
* **Command Example**:
  ```bash
  traceroute -n google.com
  ```
* **Production Use Case**: Identifying which network router node or gateway bottleneck is dropping packets during packet transfers.

---

### C. Port Testing & Packet Capture

#### 5. `nc` (Netcat - The Network Swiss Army Knife)
* **Syntax**: `nc [options] <ip> <port>`
* **Common Options**:
  * `-z`: Scan listening ports without sending payload bytes.
  * `-v`: Verbose output (connection status details).
  * `-l`: Run in listening mode to accept incoming port connections.
* **Command Example**:
  ```bash
  nc -zv 192.168.1.50 443
  ```
* **Output**:
  ```text
  Connection to 192.168.1.50 443 port [tcp/https] succeeded!
  ```
* **Production Use Case**: Verifying firewall rules by checking if security groups permit connection to database ports from application subnets.

#### 6. `tcpdump` (Command-Line Packet Analyzer)
* **Syntax**: `tcpdump [options] [filter_rules]`
* **Common Options**:
  * `-i <interface>`: Target network interface interface (e.g. eth0).
  * `-n`: Do not resolve hostnames or ports (shows IPs and raw numbers).
  * `-c <count>`: Exit after capturing a specific count of packets.
* **Command Example**:
  ```bash
  sudo tcpdump -i eth0 port 443 -n -c 5
  ```
* **Production Use Case**: Capturing raw packets on app interfaces to debug API communication problems or TLS handshake errors.
