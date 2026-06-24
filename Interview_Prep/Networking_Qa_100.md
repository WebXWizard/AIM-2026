# Interview Prep: 100 Networking Interview Q&As

This document compiles the most important network engineering, reverse proxy, Nginx, and cloud network architecture questions asked in DevOps, SRE, and Cloud Engineer interviews.

---

## 🌐 1. OSI & TCP/IP Foundation

### Q1: What are the layers of the OSI model? Briefly describe the role of each.
- **A**: The 7 layers (from Layer 7 to Layer 1) are:
  7. **Application**: Interface for user communication (HTTP, DNS, SSH).
  6. **Presentation**: Translates, encrypts, and compresses data (SSL/TLS, JSON).
  5. **Session**: Manages and terminates connections between applications (RPC, Sockets).
  4. **Transport**: Coordinates host data delivery (TCP, UDP).
  3. **Network**: Manages routing and IP address lookup (IP, Routers).
  2. **Data Link**: Handles physical hardware addressing (MAC, Switches).
  1. **Physical**: Transmits raw bits over cables and wireless frequencies (Ethernet).

### Q2: Detail the sequence of flags exchanged during a TCP 3-Way Handshake.
- **A**:
  1. **SYN (Synchronize)**: Client transmits a packet containing a random sequence number `X` to the server.
  2. **SYN-ACK**: The server acknowledges by sending a packet containing a random sequence number `Y` and sets the acknowledgment number to `X+1`.
  3. **ACK (Acknowledge)**: Client responds by sending an ACK packet setting the sequence to `X+1` and acknowledgment to `Y+1`.

### Q3: What is the differences between TCP and UDP?
- **A**:
  - **TCP**: Connection-oriented. Requires a handshake, tracks packets, retransmits lost packets, guarantees order, has high overhead. Used for web page requests (HTTP), database connections, SSH.
  - **UDP**: Connectionless. Fires packets immediately without verification, does not guarantee order, low overhead. Used for video streaming, online gaming, DNS.

### Q4: Explain DNS Recursive Resolution.
- **A**: When a browser requests a domain name:
  1. It checks the local host cache and ISP DNS Resolver.
  2. The Resolver queries the global **Root Server** (`.`), which returns the IP of the **TLD Server** (`.com`).
  3. The Resolver queries the **TLD Server**, which returns the IP of the **Authoritative Server** for the domain.
  4. The Resolver queries the **Authoritative Server**, which returns the final **A Record IP address** mapping.
  5. The Resolver returns the IP to the client, caching it for future lookups.

---

## 🔒 2. Proxies, SSL & Cloud Networking

### Q5: What is Nginx, and why is it preferred over Apache for load balancing?
- **A**: Nginx is an event-driven, asynchronous web server and reverse proxy. Unlike Apache, which spawns a separate process or thread for every connection (blocking model), Nginx uses a non-blocking, event loop model. A single Nginx master process coordinates a small number of worker processes that handle thousands of concurrent connections with minimal memory usage.

### Q6: Explain what SSL/TLS termination is. Why is it used?
- **A**: SSL/TLS termination is the process of decrypting encrypted HTTPS traffic at the reverse proxy (or load balancer) before forwarding the request to backend application servers over unencrypted HTTP.
  - *Why*: It offloads CPU-intensive cryptographic calculations from the backend servers, and simplifies certificate management by hosting certificates on a single entry point.

### Q7: What is the difference between GP2 and GP3 storage volumes in AWS EBS?
- **A**: 
  - **GP2 (General Purpose 2)**: Couples volume size with performance (IOPS). Small volumes get very low IOPS unless you buy more disk space.
  - **GP3 (General Purpose 3)**: Decouples size and performance. You can increase IOPS and throughput without purchasing more storage space, reducing cost.

### Q8: What are Security Groups vs. NACLs in an AWS VPC?
- **A**:
  - **Security Group (SG)**: Stateful firewall applied at the Instance level. SPECIFY ALLOW RULES ONLY. Response traffic is automatically allowed back.
  - **Network Access Control List (NACL)**: Stateless firewall applied at the Subnet level. MUST SPECIFY ALLOW & DENY RULES for inbound and outbound.

---

## 🛡️ 3. Scenario & Troubleshooting

### Q9: *"Nginx is proxying to our backend API, but users are complaining about getting 502 Bad Gateway. What are the common causes and how do you resolve it?"*
- **A**: A `502 Bad Gateway` means Nginx is running but cannot connect to the backend application socket.
  1. Check if the backend application process (e.g. Node API) is actually running: `systemctl status api` or `docker ps`.
  2. Verify that Nginx is pointing to the correct port/IP of the backend application in its `proxy_pass` directive.
  3. Check if local firewalls (like SELinux or iptables) are blocking connections between Nginx and the backend.

### Q10: *"Two VPCs in different regions have overlapping IP ranges (CIDRs). Can you peer them? How do you connect them?"*
- **A**: No, you cannot peer VPCs with overlapping CIDR blocks because routing tables cannot resolve conflicting paths. To connect them, you must:
  1. Recreate one of the VPCs with non-overlapping IP blocks.
  2. Or use Private NAT setups or PrivateLink to expose specific services across the boundary without peering the entire network.
