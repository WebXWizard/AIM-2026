# ❓ Chapter 2 Interview Questions: Computer Networking

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. Describe the difference between TCP and UDP.
**Answer**:
* **TCP (Transmission Control Protocol)**: A connection-oriented, reliable protocol. It establishes a virtual connection using a 3-way handshake before transferring data. It guarantees data delivery, packet ordering, and implements flow and congestion control. It uses port acknowledgments, making it slower but ideal for HTTP/HTTPS, databases, and SSH.
* **UDP (User Datagram Protocol)**: A connectionless, unreliable protocol. It transmits packets (datagrams) immediately without handshakes or checks. It has minimal header overhead, making it extremely fast but vulnerable to packet loss and ordering anomalies. Ideal for DNS, live streaming, and VoIP.

#### Q2. Explain the purpose of a Subnet Mask.
**Answer**: A subnet mask is a 32-bit number used to divide an IP address into two parts:
1. The **Network Address** (identifying the logical network).
2. The **Host Address** (identifying the specific device on that network).
In CIDR notation (e.g. `/24`), it specifies the count of leading bits set to 1. For example, `/24` corresponds to a subnet mask of `255.255.255.0`.

---

### B. Intermediate Level

#### Q3. Explain the TCP 3-way handshake process.
**Answer**: The 3-way handshake establishes a reliable TCP connection:
1. **SYN (Synchronize)**: The client sends a TCP packet with the `SYN` flag set and an initial sequence number (ISN) to request a connection.
2. **SYN-ACK**: The server responds with the `SYN` and `ACK` flags set, acknowledging the client's sequence number and sending its own sequence number.
3. **ACK**: The client sends a final `ACK` packet, acknowledging the server's sequence number. The connection is now established.

#### Q4. What is the difference between stateless NACLs and stateful Security Groups in cloud environments?
**Answer**:
* **Security Group (Stateful)**: Operates at the instance hypervisor level. It tracks connection state. If you write an inbound rule allowing port 80 traffic, Nginx will automatically allow the outbound return traffic on ephemeral ports without needing a matching outbound rule.
* **Network ACL (NACL - Stateless)**: Operates at the subnet boundary level. It does not track connection state. Every packet is evaluated against rule sets. If you allow inbound port 80 traffic, you must explicitly write an outbound rule permitting traffic to return on ephemeral ports (`1024-65535`).

---

### C. Advanced Level

#### Q5. How does a Layer 7 Load Balancer differ from a Layer 4 Load Balancer?
**Answer**:
* **Layer 4 Load Balancer**: Operates at the Transport layer (TCP/UDP). It routes traffic based on IP protocol details (IP addresses and ports) without parsing packet payloads. It is highly performant and handles raw sockets, but lacks application awareness.
* **Layer 7 Load Balancer**: Operates at the Application layer. It parses the HTTP/HTTPS header payloads. This enables routing based on host headers (e.g. `api.example.com`), URI paths (`/api` vs `/static`), cookies, or user agent details, supporting SSL termination and request inspection.

#### Q6. What is a NAT Gateway and how does it protect private instance subnets?
**Answer**: A Network Address Translation (NAT) Gateway translates private IP addresses inside a VPC private subnet to a public Elastic IP address. When private instances make outbound calls (e.g. download package updates), they route traffic to the NAT Gateway. The NAT Gateway modifies the packet headers with its own public IP and forwards the request. This allows private instances to connect out to the internet, while preventing external servers from initiating inbound connections directly to those private instances.

---

### D. HR & Scenario Level

#### Q7. You configure a service to listen on port 80, but client requests time out. Walk me through your diagnostics workflow.
**Answer**: I follow a bottom-up diagnostic path:
1. **Check Server Bindings**: Run `ss -tulpn` on the server to verify the service is active and listening on port 80.
2. **Check Local Firewall**: Verify `ufw status` is not blocking port 80 locally.
3. **Test Local Port Loop**: Run `curl localhost:80` on the server to check if the server resolves the request locally.
4. **Inspect Cloud Security Groups**: Verify the AWS Security Group allows inbound TCP port 80 from `0.0.0.0/0`.
5. **Check Subnet NACLs**: Verify the Network ACL allows inbound port 80 and outbound ephemeral ports.
6. **Check Routing**: Verify the subnet Route Table contains a default route (`0.0.0.0/0`) pointing to the Internet Gateway.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which layer of the OSI model handles routing and IP addressing?
   * A) Layer 2 (Data Link)
   * B) Layer 3 (Network) (Correct)
   * C) Layer 4 (Transport)
   * D) Layer 7 (Application)
2. What port does HTTP typically run on?
   * A) 22
   * B) 80 (Correct)
   * C) 443
   * D) 8080
3. Which DNS record type maps domain names to CNAME endpoints?
   * A) A Record
   * B) MX Record
   * C) CNAME Record (Correct)
   * D) TXT Record
4. How many IP addresses are available in a `/24` subnet block?
   * A) 65,536
   * B) 1024
   * C) 256 (Correct)
   * D) 64
5. What is the private IP address range defined by RFC 1918 for Class C?
   * A) 10.0.0.0/8
   * B) 172.16.0.0/12
   * C) 192.168.0.0/16 (Correct)
   * D) 127.0.0.0/8
6. Which tool traces the network hop path to a target host?
   * A) `ping`
   * B) `traceroute` (Correct)
   * C) `dig`
   * D) `netstat`
7. What port does DNS run on by default?
   * A) 80
   * B) 53 (Correct)
   * C) 443
   * D) 21
8. Which firewall configuration is stateful?
   * A) Network ACL
   * B) Security Group (Correct)
   * C) Route Table
   * D) Internet Gateway
9. What command checks if a remote server port is open without sending data?
   * A) `ping`
   * B) `nc -zv` (Correct)
   * C) `tcpdump`
   * D) `nslookup`
10. Which layer of the OSI model does TLS/SSL encryption occur?
    * A) Presentation Layer (Correct)
    * B) Transport Layer
    * C) Data Link Layer
    * D) Session Layer

### B. 10 Theory Questions
1. Describe the difference between the OSI Model and the TCP/IP Model.
2. Explain the difference between CIDR `/16` and `/24` address blocks.
3. How does DNS resolution work recursively?
4. What are the reserved IP addresses in an AWS subnet and why?
5. Explain the role of the Internet Gateway (IGW) in a VPC.
6. What is the purpose of the 4-way handshake in terminating TCP connections?
7. Describe how a reverse proxy differs from a forward proxy.
8. Explain the difference between stateful inspection and stateless packet filtering.
9. What is an MTU (Maximum Transmission Unit) and what is the standard Ethernet value?
10. What is ARP (Address Resolution Protocol) and how does it work?

### C. 10 Practical Terminal Tasks
1. Run a command to resolve the A record of `google.com` using a specific DNS server `8.8.8.8`.
2. Trace the IP hops to `github.com` without resolving hostnames.
3. Verify if port 80 is listening on a local machine using `ss`.
4. Capture 10 packets on interface `eth0` filtering for port 80.
5. Create a local hostname mapping for `database.dev` pointing to `127.0.0.1`.
6. Test if connection to port `3306` on remote IP `10.0.1.20` is open.
7. Print the current active routing table.
8. View the system configuration file for DNS nameservers.
9. Run a ping test that sends exactly 5 requests to `8.8.8.8`.
10. Run a command to verify if a remote server supports SSL connections by querying port 443.

### D. 5 Scenario Questions
1. **Scenario**: A private instance cannot download software updates, but it is secure from external inbound connections. What networking components are missing?
2. **Scenario**: A developer configured a security group rule allowing inbound traffic on port 22, but connection times out. What NACL rules could be blocking access?
3. **Scenario**: A load balancer is configured, but clients receive `503 Service Unavailable`. How do you verify if the load balancer can reach the backend instances?
4. **Scenario**: You peer two VPCs, but instances cannot ping each other across the peered network. What route table configurations do you check?
5. **Scenario**: You change a DNS record in your cloud portal, but your workstation still resolves to the old IP. How do you troubleshoot this caching issue?
