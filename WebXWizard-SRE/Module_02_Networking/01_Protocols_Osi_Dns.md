# Module 2: Networking - 01: Protocols, OSI & DNS

This module covers the OSI model, TCP/IP structures, TCP vs. UDP socket exchanges, DNS resolution pathways, and routing and subnetting concepts.

---

## STEP 1: THEORY

### 1. What is Networking, OSI, TCP, and DNS?
- **OSI Model**: A 7-layer framework that standardizes how computers send data to each other over networks.
- **TCP (Transmission Control Protocol)**: A connection-oriented protocol that guarantees delivery of data packet sequences.
- **UDP (User Datagram Protocol)**: A lightweight, connectionless protocol that sends packets quickly without validation.
- **DNS (Domain Name System)**: The phonebook of the internet, translating domain names (like `google.com`) to IP addresses.

### 2. Why Was It Created?
- Before the OSI model, network equipment vendors used proprietary protocols. A DEC computer could not communicate with an IBM computer. The OSI model established a standard language.
- Before DNS, users had to write down and enter numeric IP addresses (e.g., `142.250.190.46`) to load websites.

### 3. What Problem Does It Solve?
- TCP solves packet loss. If a packet is lost on the wire, TCP automatically requests a retransmission.
- DNS solves readability, mapping thousands of complex IP endpoints to human-readable text.

### 4. Real-World Example
When you stream a live video on Twitch or YouTube, the live video stream uses **UDP** or RTMP for speed, while your chat box updates use **TCP** to guarantee every message arrives in order.

### 5. Interview Explanation
> *"The OSI Model divides network communications into 7 layers, from Physical hardware up to Application interfaces. At the transport layer, TCP provides reliability via a 3-way handshake and packet acknowledgement, whereas UDP provides low-latency datagram delivery. DNS translates names to IPs using recursive name resolution."*

---

## STEP 2: ARCHITECTURE

Here is the structural comparison of the 7-Layer OSI Model vs. the 4-Layer TCP/IP Model:

```text
       OSI MODEL (7 Layers)                      TCP/IP MODEL (4 Layers)
   +---------------------------+              +---------------------------+
 7 | Application (HTTP, DNS)   | ──────┐      | Application               |
 6 | Presentation (SSL, JSON)  | ──────┼───── | (HTTP, DNS, SSL)          |
 5 | Session (RPC, Sockets)    | ──────┘      +---------------------------+
   +---------------------------+              | Transport                 |
 4 | Transport (TCP, UDP)      | ──────────── | (TCP, UDP)                |
   +---------------------------+              +---------------------------+
 3 | Network (IP, Routers)     | ──────────── | Internet (IP)             |
   +---------------------------+              +---------------------------+
 2 | Data Link (MAC, Switches) | ──────┐      | Network Access            |
 1 | Physical (Ethernet Cable) | ──────┘      | (Ethernet, MAC)           |
   +---------------------------+              +---------------------------+
```

Here is the DNS Recursive Resolution pathway:
```text
[ Browser ] ──(1. Get google.com)──> [ Resolver (ISP/8.8.8.8) ]
                                             │   ▲
             ┌───────────────────────────────┘   │ (2. Resolves IP)
             ▼                                   │
      ┌───────────────┐
      │  DNS Servers  │ ──(a. Ask Root Name Server ".") ───────────────> [ Root ]
      │               │ <──(b. Returns TLD Name Server ".com" IP) ─────
      │               │
      │               │ ──(c. Ask TLD Name Server ".com") ─────────────> [ .com TLD ]
      │               │ <──(d. Returns Authoritative Server IP) ───────
      │               │
      │               │ ──(e. Ask Authoritative Server "google.com") ──> [ Authoritative ]
      │               │ <──(f. Returns A Record IP: 142.250.190.46) ───
      └───────────────┘
```

---

## STEP 3: HANDS-ON LAB

### 1. Execute Network Diagnostics

#### 1. Trace the path packets take to a website:
```bash
traceroute google.com
```
* **traceroute**: Trace the route packets take to network hosts, listing every router hop.
* *Expected Output*: Shows rows of hop counts, router IP addresses, and response times in milliseconds.

#### 2. Query DNS records for a domain:
```bash
dig google.com A
```
* **dig**: Domain Information Groper CLI. Queries DNS name servers.
* **A**: Specifies the DNS Address record query type.
* *Expected Output*: Detailed printout showing `ANSWER SECTION` with mapped IP addresses.

#### 3. Inspect socket connections:
```bash
ss -ta
```
* **ss**: Utility to dump socket statistics.
* **-t**: Show TCP sockets.
* **-a**: Show both listening and non-listening sockets.
* *Expected Output*: Lists socket states like `ESTAB` (Established), `LISTEN`, and ports.

---

## STEP 4: DEEP DIVE

### 1. TCP 3-Way Handshake
To establish a reliable connection, TCP hosts complete a 3-way synchronization exchange:
1. **SYN**: Client sends a SYN (Synchronize) packet with a random sequence number $A$ to the server.
2. **SYN-ACK**: Server acknowledges the request by sending SYN-ACK containing sequence number $B$ and acknowledgment number $A+1$.
3. **ACK**: Client sends ACK back containing acknowledgment number $B+1$.

```text
   Client                                  Server
     │                                       │
     │ ────────── 1. SYN (seq=A) ──────────> │ (Listen state)
     │                                       │
     │ <── 2. SYN-ACK (seq=B, ack=A+1) ───── │ (SYN-RCVD state)
     │                                       │
     │ ────────── 3. ACK (ack=B+1) ────────> │ (ESTABLISHED state)
     ▼                                       ▼
```

### 2. CIDR and Subnetting
Subnetting divides a large network IP pool into smaller, manageable sub-networks:
- An IP address consists of 32 bits (4 octets).
- In CIDR notation (`10.0.0.0/24`), the `/24` means the first 24 bits represent the Network address, and the remaining 8 bits represent Host addresses.
- $2^8 = 256$ IP addresses. Subtract 2 IPs (Network Address and Broadcast Address) which leaves **254 usable IPs**.

---

## STEP 5: TROUBLESHOOTING

### 1. DNS Resolution Fails
- **Error**: `curl: (6) Could not resolve host: myapp.internal`
- **Cause**: The DNS nameserver configuration is incorrect, or the DNS record does not exist.
- **Solution**: Test resolution using `nslookup myapp.internal` or check DNS servers declared inside `/etc/resolv.conf`.

### 2. Connection Refused
- **Error**: `curl: (7) Failed to connect to localhost port 8080: Connection refused`
- **Cause**: No process is listening on port 8080, or a firewall block rule is rejecting the packet.
- **Solution**: Confirm the process is active using `ss -tulpn | grep 8080`. If it's running, inspect network firewall rules (iptables/ufw).

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between TCP and UDP?
  - **A**: TCP is connection-oriented and guarantees delivery of packets. UDP is connectionless, fast, and does not guarantee packet delivery.
- **Q**: What DNS record type maps a domain name to an IPv4 address?
  - **A**: The **A record** (Address record).

### 2. Intermediate Questions
- **Q**: Explain the difference between CNAME and Alias records.
  - **A**: A CNAME record maps a name to another canonical name (e.g. `www.example.com` to `example.com`). An Alias record maps a name directly to a cloud provider resource (like an AWS Load Balancer) without paying a DNS lookup penalty.
- **Q**: What is the purpose of the ARP protocol?
  - **A**: Address Resolution Protocol (ARP) translates an IP address (Network Layer) to a physical MAC address (Data Link Layer) within a local network.

### 3. Advanced Questions
- **Q**: Explain the TCP `TIME_WAIT` state. Why is it necessary?
  - **A**: It occurs after a connection is closed. The socket waits briefly (typically 2 MSL - Maximum Segment Lifetime) to ensure any stray packets remaining in transit on the network are received or discarded, preventing port corruption when new connections are opened.
- **Q**: What is MTU (Maximum Transmission Unit)? What happens if a packet exceeds it?
  - **A**: MTU is the largest packet size (typically 1500 bytes) that a network interface can transmit. Packets exceeding this size are fragmented into smaller packets, or dropped if the "Don't Fragment" (DF) flag is set.

### 4. Scenario-Based Questions
- **Q**: *"A user reports that they can ping our server's public IP address, but typing our domain name in the browser fails to load the web page. How do you isolate the issue?"*
  - **A**: Since pinging the IP succeeds, the server is running and reachable. The issue lies in name resolution. Test with `dig domain.com`. If it returns no IP, check DNS registration, registrar settings, or client DNS configurations.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Cloudflare (Anycast DNS Routing)
Cloudflare uses **Anycast DNS**. They configure multiple servers globally to share the exact same IP address. Routers automatically direct user requests to the closest physical data center, ensuring DNS queries resolve in under 10 milliseconds.

---

## STEP 8: PROJECT

Let's write a script to capture network packet events on port 80:

```bash
#!/bin/bash
# capture_http.sh - Simple packet capture check

echo "=== CAPTURING HTTP PACKETS (5 COUNT) ==="
sudo tcpdump -c 5 -i any port 80 -n
echo "========================================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Run `nslookup` on `github.com` and identify its primary DNS server response.
2. Calculate the number of usable host IP addresses in a `/26` CIDR block subnet.
3. List the DNS MX (Mail Exchanger) records for a domain of your choice using `dig`.
4. Capture 10 ICMP packets using `tcpdump`.
5. View your default gateway route configurations using the `ip route` command.

### Debugging Tasks (5)
1. **Scenario**: You run a command and it fails with `traceroute: command not found`. *Fix*: Install package `inetutils-traceroute` or `traceroute` via package manager.
2. **Scenario**: You bind an app to `127.0.0.1:3000` but users cannot access it externally. *Fix*: Bind to `0.0.0.0:3000` to listen on all interfaces.
3. **Scenario**: DNS resolving fails inside a private subnet. *Fix*: Ensure your VPC DHPC options are active or a NAT Gateway is routing traffic.
4. **Scenario**: `ss -tulpn` shows no output. *Fix*: You must run socket inspector commands with root (`sudo`) privilege.
5. **Scenario**: A connection gets closed during heavy transfer. *Fix*: Adjust system TCP keepalive timeouts.

---

## STEP 10: REVISION NOTES

### Core Diagnostic Tools
- `ping <IP>`: Check connectivity.
- `traceroute <host>`: Trace network path hops.
- `dig <domain>`: Deep query DNS system.
- `ss -tulpn`: View active network socket listeners.
- `ip route`: View routing tables.
