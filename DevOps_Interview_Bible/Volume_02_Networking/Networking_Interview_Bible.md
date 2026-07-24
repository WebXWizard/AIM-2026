# 📘 DevOps Interview Bible - Volume 2: Networking (60 Questions)

> **Domain:** Computer Networking, TCP/IP, HTTP/S, DNS, Load Balancing & Network Security  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** 60 Questions, Commands, Architecture Diagrams & Scenarios

---

## 📑 Table of Contents
- [Section 1: OSI & TCP/IP Network Models (Q1 - Q8)](#section-1-osi--tcpip-network-models-q1---q8)
- [Section 2: IP Addressing, Subnetting & CIDR (Q9 - Q16)](#section-2-ip-addressing-subnetting--cidr-q9---q16)
- [Section 3: Transport Layer (TCP vs UDP, Handshake) (Q17 - Q28)](#section-3-transport-layer-tcp-vs-udp-handshake-q17---q28)
- [Section 4: Application Protocols (HTTP/S, TLS Handshake) (Q29 - Q40)](#section-4-application-protocols-https-tls-handshake-q29---q40)
- [Section 5: DNS Architecture & Record Types (Q41 - Q50)](#section-5-dns-architecture--record-types-q41---q50)
- [Section 6: Load Balancing & Cloud Networking (Q51 - Q60)](#section-6-load-balancing--cloud-networking-q51---q60)

---

## Section 1: OSI & TCP/IP Network Models (Q1 - Q8)

### Q1: Explain the 7 Layers of the OSI Model and their DevOps relevance.
**Answer:**

```text
7. Application Layer  ---> HTTP, HTTPS, SSH, DNS (Nginx, App Code)
6. Presentation Layer ---> SSL/TLS Encryption, JSON/Protobuf Serialization
5. Session Layer      ---> Sockets, Session Management
4. Transport Layer    ---> TCP, UDP (Ports, L4 Load Balancers like HAProxy/NLB)
3. Network Layer      ---> IP, ICMP, BGP, Routers (IP Addresses, VPC Routing)
2. Data Link Layer    ---> Ethernet, MAC Addresses, Switches (VLANs)
1. Physical Layer     ---> Physical Fiber, Cables, NICs
```

---

### Q2: What is the difference between the OSI Model and TCP/IP Model?
**Answer:**
* **OSI Model:** Theoretical 7-layer reference framework.
* **TCP/IP Model:** Practical 4-layer architecture used by the actual Internet:
  1. Application Layer (Combines OSI 5, 6, 7)
  2. Transport Layer (TCP/UDP)
  3. Internet Layer (IP, ICMP)
  4. Network Access Layer (Combines OSI 1, 2)

---

### Q3: What is Encapsulation and Decapsulation in networking?
**Answer:**
* **Encapsulation (Sender side):** As data moves down the layers, each layer prepends its own header:
  * Application Data -> **Segment** (+ TCP Header) -> **Packet** (+ IP Header) -> **Frame** (+ MAC Header) -> **Bits**.
* **Decapsulation (Receiver side):** The receiving host strips off headers layer-by-layer as data moves up to the application.

---

### Q4: What is a MAC address vs an IP address?
**Answer:**
* **MAC Address (Layer 2):** Physical 48-bit hardware address burned into the Network Interface Card (NIC). Unique per physical device (e.g. `00:1A:2B:3C:4D:5E`).
* **IP Address (Layer 3):** Logical 32-bit (IPv4) or 128-bit (IPv6) address assigned to a device on a network (e.g. `192.168.1.50`).

---

### Q5: What is ARP (Address Resolution Protocol)? How does it work?
**Answer:**
ARP resolves a known **IP Address (Layer 3)** to an unknown **MAC Address (Layer 2)** inside a local subnet.

1. Server A wants to talk to Server B (`10.0.0.5`).
2. Server A sends an **ARP Broadcast Request** to MAC `FF:FF:FF:FF:FF:FF`: *"Who has IP 10.0.0.5?"*
3. Server B responds with an **ARP Unicast Reply**: *"I have 10.0.0.5, my MAC is 00:11:22:33:44:55!"*
4. Server A caches this mapping in its local ARP table (`arp -an` or `ip neighbor`).

---

### Q6: What is ICMP and how do `ping` and `traceroute` use it?
**Answer:**
**ICMP (Internet Control Message Protocol)** is a Layer 3 diagnostic protocol:
* `ping` sends ICMP **Echo Request (Type 8)** and listens for ICMP **Echo Reply (Type 0)**.
* `traceroute` sends packets with increasing TTL values and listens for ICMP **Time Exceeded (Type 11)** messages.

---

### Q7: What is MTU vs MSS?
**Answer:**
* **MTU (Maximum Transmission Unit):** Max frame size at Layer 3 (Default Ethernet MTU = 1500 bytes).
* **MSS (Maximum Segment Size):** Max TCP payload data size at Layer 4.
  $$\text{MSS} = \text{MTU} - 20\text{ bytes (IP Header)} - 20\text{ bytes (TCP Header)} = 1460\text{ bytes}$$

---

### Q8: What is Loopback Interface (`lo` / `127.0.0.1`)?
**Answer:**
`127.0.0.1` (or `::1` in IPv6) is a virtual software network interface used by a host to send network traffic to itself without hitting physical NIC hardware.

---

## Section 2: IP Addressing, Subnetting & CIDR (Q9 - Q16)

### Q9: Explain IPv4 CIDR Notation (e.g., `/24`, `/16`, `/32`).
**Answer:**
CIDR (Classless Inter-Domain Routing) specifies the number of fixed network bits in an IP address:

* `/32`: 1 single host IP ($2^0 = 1$).
* `/24`: 256 IPs ($2^8 = 256$, 254 usable for hosts). Subnet Mask: `255.255.255.0`.
* `/16`: 65,536 IPs ($2^{16}$). Subnet Mask: `255.255.0.0`.
* `/0`: The entire IPv4 internet (`0.0.0.0/0`).

---

### Q10: What are Private IP Address ranges (RFC 1918)?
**Answer:**
IP ranges reserved exclusively for internal private networks (non-routable on the public internet):

1. **Class A:** `10.0.0.0` to `10.255.255.255` (`10.0.0.0/8` - 16 Million IPs)
2. **Class B:** `172.16.0.0` to `172.31.255.255` (`172.16.0.0/12` - 1 Million IPs)
3. **Class C:** `192.168.0.0` to `192.168.255.255` (`192.168.0.0/16` - 65k IPs)

---

### Q11: Why does AWS reserve 5 IP addresses in every VPC Subnet?
**Answer:**
In any AWS subnet (e.g., `10.0.1.0/24`), AWS reserves 5 IPs automatically:
1. `10.0.1.0`: Network Address.
2. `10.0.1.1`: VPC Router Address.
3. `10.0.1.2`: VPC DNS Resolver Address.
4. `10.0.1.3`: Reserved by AWS for future use.
5. `10.0.1.255`: Network Broadcast Address.
*Result: A `/24` subnet in AWS provides $256 - 5 = 251$ usable host IPs.*

---

### Q12: How do you calculate usable IPs for a `/20` subnet?
**Answer:**
Total bits in IPv4 = 32.
Host bits = $32 - 20 = 12$ bits.
Total IPs = $2^{12} = 4096$.
Usable host IPs = $4096 - 2 = 4094$ (or $4091$ in AWS VPC).

---

### Q13: What is Public IP vs Private IP vs Elastic IP in AWS?
**Answer:**
* **Private IP:** Internal IP address reachable only within the VPC network.
* **Public IP:** Dynamic public IP assigned automatically from AWS pool; lost upon EC2 stop/start.
* **Elastic IP (EIP):** Static, persistent public IPv4 address allocated to your AWS account that remains unchanged across EC2 reboots.

---

### Q14: What is IPv6 and why is it replacing IPv4?
**Answer:**
IPv4 provides 4.3 billion addresses (exhausted). IPv6 uses **128-bit addresses** represented in hexadecimal (e.g. `2001:0db8:85a3:0000:0000:8a2e:0370:7334`), providing $2^{128}$ ($3.4 \times 10^{38}$) unique addresses.

---

### Q15: What is a Default Gateway?
**Answer:**
The Default Gateway is the local router IP address (`0.0.0.0/0` destination) where host network adapters send all traffic destined outside the local subnet.

---

### Q16: How do you view and modify IP addresses in Linux?
**Answer:**
```bash
# Display IP addresses
ip addr show dev eth0

# Add temporary secondary IP
sudo ip addr add 10.0.1.99/24 dev eth0

# Remove secondary IP
sudo ip addr del 10.0.1.99/24 dev eth0
```

---

## Section 3: Transport Layer (TCP vs UDP, Handshake) (Q17 - Q28)

### Q17: Compare TCP vs UDP. When do you use which in DevOps?
**Answer:**

| Feature | TCP (Transmission Control Protocol) | UDP (User Datagram Protocol) |
| :--- | :--- | :--- |
| **Connection** | Connection-Oriented | Connectionless |
| **Reliability** | Guaranteed delivery, ACK, Retransmission | No guarantee, packets may drop |
| **Ordering** | In-order delivery guaranteed | Packets may arrive out of order |
| **Header Size** | 20 Bytes | 8 Bytes (Faster) |
| **Use Cases** | HTTP/S, SSH, PostgreSQL, gRPC | DNS queries, Video Streaming, VoIP, StatsD monitoring |

---

### Q18: Explain the TCP 3-Way Handshake in detail.
**Answer:**

```text
[ Client ]                                     [ Server ]
    |                                              |
    | ----- 1. SYN (Seq = X) --------------------> | (State: SYN_RECEIVED)
    |                                              |
    | <---- 2. SYN-ACK (Seq = Y, Ack = X+1) ------ | 
    |                                              |
(State: ESTABLISHED)                               |
    | ----- 3. ACK (Ack = Y+1) ------------------> | (State: ESTABLISHED)
```

1. **SYN:** Client sends `SYN` (Synchronize) packet with initial sequence number `X`.
2. **SYN-ACK:** Server responds with `SYN-ACK` packet with sequence number `Y` and acknowledgment `X+1`.
3. **ACK:** Client sends `ACK` (Acknowledge) with `Y+1`. Connection is established.

---

### Q19: Explain the TCP 4-Way Teardown (Connection Termination).
**Answer:**
```text
[ Client ]                                     [ Server ]
    | ----- 1. FIN ------------------------------> | (State: CLOSE_WAIT)
    | <---- 2. ACK ------------------------------- | 
    |                                              |
    | <---- 3. FIN ------------------------------- | (Server finishes sending data)
    | ----- 4. ACK ------------------------------> | (State: CLOSED)
(State: TIME_WAIT)
```

---

### Q20: What is a SYN Flood DDoS Attack and how do SYN Cookies mitigate it?
**Answer:**
* **SYN Flood:** Attacker sends millions of `SYN` requests with spoofed IPs. The server allocates memory for half-open connections and hangs waiting for `ACK`.
* **SYN Cookies:** Server does NOT allocate memory for `SYN` state. Instead, it encodes connection state into the `SYN-ACK` sequence number. Memory is allocated ONLY when client sends valid final `ACK`.

---

### Q21: What is TCP Window Size and Flow Control?
**Answer:**
Flow Control prevents a fast sender from overwhelming a slow receiver. The receiver advertises its **TCP Window Size** (buffer capacity) in every ACK header, telling the sender how many bytes of unacknowledged data it can send.

---

### Q22: What is TCP Congestion Control (e.g. CUBIC, BBR)?
**Answer:**
Congestion Control prevents network bottlenecks. Google's **BBR (Bottleneck Bandwidth and RTT)** algorithm measures actual throughput to maximize network delivery speed, widely used in modern cloud Linux servers.

---

### Q23: What are common TCP Connection States seen in `ss -ant`?
**Answer:**
* `LISTEN`: Server waiting for incoming connections.
* `ESTABLISHED`: Active open data connection.
* `SYN_SENT`: Client waiting for matching connection request after sending SYN.
* `TIME_WAIT`: Socket waiting after active close to catch delayed packets.
* `CLOSE_WAIT`: Server waiting for local application to close socket.

---

### Q24: What are Ephemeral Ports?
**Answer:**
Short-lived temporary ports (`32768–60999` in Linux) automatically assigned by OS client network stack when initiating outbound connections to remote servers.

---

### Q25: How do you list all active connections to a specific port (e.g. Port 443)?
**Answer:**
```bash
sudo ss -nt sport = :443 or dport = :443
```

---

### Q26: What is a Socket in Linux?
**Answer:**
A Socket is an endpoint abstraction combining:
$$\text{Socket} = \text{IP Address} + \text{Port Number} + \text{Protocol (TCP/UDP)}$$
(e.g., `192.168.1.50:80 (TCP)`).

---

### Q27: What is UDP Hole Punching?
**Answer:**
A technique used in Peer-to-Peer (P2P) networking (like VPNs / WireGuard) to establish direct communication between hosts behind NAT devices without a central relay.

---

### Q28: How does ICMP differ from TCP/UDP?
**Answer:**
ICMP operates directly on Layer 3 (IP) without using TCP or UDP port numbers (Layer 4).

---

## Section 4: Application Protocols (HTTP/S, TLS Handshake) (Q29 - Q40)

### Q29: Explain HTTP/1.1 vs HTTP/2 vs HTTP/3 (QUIC).
**Answer:**

```text
HTTP/1.1: [Req 1] -> [Res 1] | [Req 2] -> [Res 2] (Head-of-Line Blocking)
HTTP/2:   [Req 1 + Req 2 Multiplexed over 1 TCP Connection]
HTTP/3:   [Multiplexed Streams over UDP using QUIC Protocol]
```

* **HTTP/1.1:** Sequential requests over TCP (causes Head-of-Line blocking).
* **HTTP/2:** Single TCP connection with **Multiplexing**, header compression (HPACK), and Server Push.
* **HTTP/3:** Replaces TCP with **QUIC (UDP-based)** to eliminate TCP packet loss blocking across all streams.

---

### Q30: Explain the TLS/SSL 1.3 Handshake in detail.
**Answer:**

```text
[ Client Browser ]                                     [ Web Server / Nginx ]
        |                                                        |
        | ----- 1. ClientHello (Key Share, Ciphers) ------------>|
        |                                                        |
        | <---- 2. ServerHello (Key Share, Certificate) -------- |
        |                                                        |
  [ Derives Session Key ]                                [ Derives Session Key ]
        |                                                        |
        | <==== 3. Encrypted Application Data (HTTP/2) ========> |
```
*TLS 1.3 reduces handshake latency to just **1 Round Trip Time (1 RTT)** compared to 2 RTT in TLS 1.2!*

---

### Q31: What is SNI (Server Name Indication) and why is it essential for Nginx?
**Answer:**
SNI is an extension to TLS. It allows the browser to include the target **Hostname (e.g. `api.example.com`)** inside the initial unencrypted `ClientHello` packet. This enables a single Nginx reverse proxy server on 1 IP address to host multiple distinct SSL certificates for different domains.

---

### Q32: Explain HTTP Status Code ranges.
**Answer:**
* **1xx (Informational):** `101 Switching Protocols` (WebSockets).
* **2xx (Success):** `200 OK`, `201 Created`, `204 No Content`.
* **3xx (Redirection):** `301 Moved Permanently`, `302 Found`, `304 Not Modified`.
* **4xx (Client Error):** `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `429 Too Many Requests`.
* **5xx (Server Error):** `500 Internal Error`, `502 Bad Gateway`, `503 Service Unavailable`, `504 Gateway Timeout`.

---

### Q33: What is the difference between HTTP 301 and HTTP 302 Redirection?
**Answer:**
* **301 Moved Permanently:** SEO-friendly permanent redirect. Browsers cache this aggressively without re-querying original URL.
* **302 Found (Temporary Redirect):** Temporary redirect. Browsers re-query original URL on subsequent visits.

---

### Q34: What is CORS (Cross-Origin Resource Sharing)?
**Answer:**
CORS is a browser security mechanism that restricts a web page from making API requests to a different domain/port than the one that served the page.

* **Fix:** Configure backend/Nginx to return HTTP response header:
  `Access-Control-Allow-Origin: https://myfrontend.com`

---

### Q35: What is a TLS/SSL Certificate Chain (Root, Intermediate, Leaf)?
**Answer:**
1. **Leaf Certificate:** Issued directly to your domain (`example.com`).
2. **Intermediate Certificate:** Signed by Root CA to issue leaf certs.
3. **Root Certificate:** Self-signed master certificate built directly into OS/Browser trust stores.

---

### Q36: How do you inspect an SSL certificate expiry date from command line?
**Answer:**
```bash
echo | openssl s_client -servername example.com -connect example.com:443 2>/dev/null | openssl x509 -noout -dates
```

---

### Q37: What is HSTS (HTTP Strict Transport Security)?
**Answer:**
An HTTP security header (`Strict-Transport-Security: max-age=31536000`) that forces browsers to automatically convert all insecure `http://` links to secure `https://` before sending packets.

---

### Q38: What is Keep-Alive in HTTP?
**Answer:**
HTTP Keep-Alive reuses an open TCP connection to send multiple HTTP requests, eliminating TCP 3-way handshake overhead for every single file/image asset.

---

### Q39: What is WebSocket protocol? How does it differ from HTTP?
**Answer:**
HTTP is request-response driven. **WebSocket (`ws://` or `wss://`)** starts as HTTP request, upgrades via `101 Switching Protocols`, and opens a persistent **full-duplex, bi-directional TCP channel** for real-time messaging.

---

### Q40: How do you use `curl` to debug HTTP requests with timing breakdowns?
**Answer:**
```bash
curl -w "\nLookup Time: %{time_namelookup}s\nConnect Time: %{time_connect}s\nTLS Handshake: %{time_appconnect}s\nTotal Time: %{time_total}s\n" -so /dev/null https://api.github.com
```

---

## Section 5: DNS Architecture & Record Types (Q41 - Q50)

### Q41: Explain the complete DNS Resolution process step-by-step.
**Answer:**

```text
[ Browser ] ---> 1. Local Cache / /etc/hosts
    |
    v
[ Resolver (8.8.8.8) ] ---> 2. Root Server (.) ---> Returns .com TLD Server IP
    |
    +--------------------> 3. TLD Server (.com) --> Returns example.com NS IP
    |
    +--------------------> 4. Authoritative NS --> Returns A Record (93.184.216.34)
```

---

### Q42: Explain essential DNS Record Types.
**Answer:**
* **A Record:** Maps Hostname to IPv4 Address (`example.com -> 93.184.216.34`).
* **AAAA Record:** Maps Hostname to IPv6 Address.
* **CNAME (Canonical Name):** Alias pointing one hostname to another (`app.example.com -> my-elb.aws.com`).
* **MX Record:** Mail exchange server routing email.
* **TXT Record:** Plaintext record used for domain verification (SPF, DKIM, Let's Encrypt SSL verification).
* **NS Record:** Specifies Authoritative Name Servers for the domain.
* **PTR Record:** Reverse DNS lookup (IP to Hostname).

---

### Q43: What is DNS TTL (Time To Live)?
**Answer:**
TTL specifies the time duration (in seconds) that resolvers and browsers are allowed to cache a DNS record before re-querying Authoritative Name Servers.
* *DevOps Tip:* Reduce TTL to `60` seconds BEFORE performing server migrations to ensure instant IP propagation!

---

### Q44: What is the difference between CNAME Record and Alias Record in AWS Route 53?
**Answer:**
* **CNAME:** Standard DNS alias. **Cannot** be created for the Zone Apex / Root Domain (`example.com`). Incurs extra DNS lookup charge.
* **AWS Alias Record:** AWS-specific extension. **CAN** be created for Root Domain (`example.com`) pointing to AWS resources (ALB, CloudFront, S3), with zero additional DNS query charges!

---

### Q45: What is Split-Brain DNS?
**Answer:**
Configuring internal private DNS servers to return private IPs (`10.0.1.50`) for corporate users inside the office/VPC, while public DNS returns public IPs (`203.0.113.5`) for outside internet users.

---

### Q46: How do you flush local DNS cache in Linux?
**Answer:**
```bash
sudo resolvectl flush-caches
```

---

### Q47: What is DNSSEC?
**Answer:**
DNS Security Extensions add cryptographic signatures to DNS records to prevent **DNS Spoofing / Cache Poisoning** attacks.

---

### Q48: How do you trace DNS queries step-by-step?
**Answer:**
```bash
dig +trace example.com
```

---

### Q49: What is a Wildcard DNS Record?
**Answer:**
A record using `*` matching any subdomain (`*.example.com -> 10.0.0.5`).

---

### Q50: Why can't you put a CNAME record at the root domain (`example.com`)?
**Answer:**
DNS RFC standards dictate that a CNAME record cannot coexist with other records (like MX or NS records) for the exact same hostname. Since root domain requires NS and SOA records, standard CNAME is forbidden at root level.

---

## Section 6: Load Balancing & Cloud Networking (Q51 - Q60)

### Q51: Compare Layer 4 (L4) vs Layer 7 (L7) Load Balancing.
**Answer:**

```text
L4 Load Balancer: Operates at TCP/UDP level. Fast, low CPU, routes based on IP & Port.
L7 Load Balancer: Operates at HTTP/HTTPS level. Inspects URLs, Headers, Cookies.
```

| Feature | Layer 4 (L4) Load Balancer | Layer 7 (L7) Load Balancer |
| :--- | :--- | :--- |
| **OSI Layer** | Transport Layer (TCP/UDP) | Application Layer (HTTP/HTTPS) |
| **Inspection** | Inspects IP & Port only | Inspects URL path, Headers, Cookies |
| **Examples** | AWS Network Load Balancer (NLB), HAProxy L4 | AWS Application Load Balancer (ALB), Nginx |
| **Speed** | Extremely fast (Millions of RPS) | Slightly higher CPU latency |
| **SSL Termination**| No content inspection | Yes, performs SSL termination |

---

### Q52: What are common Load Balancing Algorithms?
**Answer:**
1. **Round Robin:** Distributes requests sequentially across servers.
2. **Least Connections:** Routes to server with fewest active TCP connections.
3. **IP Hash:** Hashes client IP to ensure sticky user session to same backend server.
4. **Weighted Round Robin:** Assigns higher request percentage to more powerful servers.

---

### Q53: What is SSL Termination / Offloading?
**Answer:**
Decrypting incoming HTTPS traffic at the Load Balancer / Reverse Proxy level, and forwarding plain HTTP traffic to backend servers over secure internal private VPC networks. Reduces CPU load on backend app servers.

---

### Q54: What is Sticky Sessions (Session Affinity)?
**Answer:**
Configuring the load balancer to route a specific user's subsequent HTTP requests to the exact same backend server instance (using cookies) to preserve un-synced in-memory session state.

---

### Q55: What is a Reverse Proxy vs Forward Proxy?
**Answer:**
* **Forward Proxy:** Sits in front of **clients** to protect client privacy, bypass firewalls, or filter outgoing corporate web browsing.
* **Reverse Proxy (Nginx):** Sits in front of **backend servers** to load balance, cache content, and provide SSL security.

---

### Q56: What is a VPC (Virtual Private Cloud)?
**Answer:**
An isolated virtual network dedicated to your AWS account. You define IP address ranges, subnets, route tables, network gateways, and security settings.

---

### Q57: What is Public Subnet vs Private Subnet in AWS?
**Answer:**
* **Public Subnet:** Has an explicit route in its route table pointing to an **Internet Gateway (IGW)** (`0.0.0.0/0 -> igw-xxx`). Resources receive public IPs.
* **Private Subnet:** Has NO direct route to Internet Gateway. Outbound internet access is routed via a **NAT Gateway**.

---

### Q58: What is NAT Gateway vs Internet Gateway in AWS VPC?
**Answer:**
* **Internet Gateway (IGW):** Bi-directional gateway allowing public internet traffic into Public Subnet servers.
* **NAT Gateway:** One-way gateway allowing private subnet instances to initiate **outbound** internet access (e.g. for OS patch updates) while blocking inbound internet connections.

---

### Q59: What is Security Group vs NACL (Network Access Control List) in AWS?
**Answer:**

| Feature | Security Group (SG) | Network ACL (NACL) |
| :--- | :--- | :--- |
| **Operates At** | Instance Level (EC2) | Subnet Level |
| **Statefulness** | **Stateful** (Return traffic automatically allowed) | **Stateless** (Must explicitly allow return traffic) |
| **Rules Support**| Supports **ALLOW** rules only | Supports **ALLOW** and **DENY** rules |
| **Evaluation** | Evaluates all rules before deciding | Evaluates rules in strict numerical order |

---

### Q60: What is VPC Peering vs AWS Transit Gateway?
**Answer:**
* **VPC Peering:** Direct 1-to-1 network connection between 2 VPCs. Non-transitive (Requires $N \times (N-1) / 2$ connections for full mesh).
* **AWS Transit Gateway:** Centralized hub-and-spoke router connecting hundreds of VPCs and on-premises networks cleanly.
