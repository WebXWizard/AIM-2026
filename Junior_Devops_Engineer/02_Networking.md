# DevOps Master Curriculum: Module 02 - Networking

This module provides a production-grade, deep-dive guide to Networking for aspiring platform and DevOps engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is Networking?
Networking is the practice of connecting computers, servers, containers, and cloud resources together to share data, services, and instructions. In modern cloud architecture, networking is software-defined (SDN), meaning physical cables and switches are abstracted into APIs, software routing, and virtual firewalls.

### Why is it used in DevOps?
In microservice architectures, applications do not run on a single monolithic server. They are broken down into hundreds of decoupled containers running across multiple virtual machines. DevOps engineers must manage how these containers talk to each other (Pod networking), how external users access them (Ingress/Load Balancing), how they find services (DNS resolution), and how to secure them from public exposure (VPCs/Firewalls).

### What problem does it solve?
Networking solves three primary challenges:
1. **Connectivity**: Allowing distributed servers and containers to transfer payloads reliably.
2. **Isolation & Security**: Segmenting resources (e.g., placing databases in a private subnet where they cannot be accessed directly from the public internet).
3. **High Availability**: Routing traffic around failed servers using load balancers and DNS failover records.

### Real-World Analogy
Think of networking as the global postal system. 
* The **IP Address** is your physical street address.
* The **Subnet** is your local neighborhood boundary.
* The **Router** is the regional postal sorting facility that knows which highway to send mail down.
* The **TCP Handshake** is a registered letter delivery: you send a letter ("Are you there?"), they sign for it ("Yes, I am here, sign this return receipt"), and you confirm receipt ("Received, let's start talking").
* The **DNS Server** is the phone book that translates a person's name (e.g., `google.com`) into their physical street address (e.g., `142.250.190.46`).

### Basic Architecture: OSI vs. TCP/IP Model
Network communication is structured using layered models. The theoretical **OSI Model** has 7 layers, while the practical **TCP/IP Model** has 4 layers:

```text
    OSI MODEL (7 Layers)                      TCP/IP MODEL (4 Layers)
┌─────────────────────────┐                 ┌─────────────────────────┐
│ Layer 7: Application    │ ◄── HTTP/DNS ──►│                         │
├─────────────────────────┤                 │ Layer 4: Application    │
│ Layer 6: Presentation   │ ◄── TLS/SSL  ──►│                         │
├─────────────────────────┤                 ├─────────────────────────┤
│ Layer 5: Session        │ ◄── Sockets  ──►│ Layer 3: Transport      │
├─────────────────────────┤                 ├─────────────────────────┤
│ Layer 4: Transport      │ ◄── TCP/UDP  ──►│ Layer 2: Internet       │
├─────────────────────────┤                 ├─────────────────────────┤
│ Layer 3: Network        │ ◄── IP/ICMP  ──►│                         │
├─────────────────────────┤                 │ Layer 1: Network Access │
│ Layer 2: Data Link      │ ◄── Ethernet ──►│                         │
├─────────────────────────┤                 │                         │
│ Layer 1: Physical       │ ◄── Fiber/Cables│                         │
└─────────────────────────┘                 └─────────────────────────┘
```

---

## 2. Internal Working

### TCP Socket Handshake & Termination Flow
The Transmission Control Protocol (TCP) is connection-oriented, ensuring ordered, error-checked delivery of packets. 

#### Three-Way Handshake (Establish Connection)
Before any data transmits, the client and server exchange three control packets:
1. **SYN**: Client sends a SYN (Synchronize) packet with a random sequence number $A$ to the server.
2. **SYN-ACK**: Server replies with a SYN-ACK packet, acknowledging the client's sequence number ($A+1$) and sending its own sequence number $B$.
3. **ACK**: Client sends an ACK (Acknowledge) packet, acknowledging the server's sequence number ($B+1$). The socket state becomes `ESTABLISHED`.

```text
       Client                                Server
         │                                     │
         │ ──── SYN (Seq=A) ─────────────────► │ [SYN_RECEIVED]
         │                                     │
  [SYN_SENT] ◄── SYN-ACK (Seq=B, Ack=A+1) ──── │
         │                                     │
         │ ──── ACK (Ack=B+1) ───────────────► │
         │                                     │
   [ESTAB]                                     │ [ESTAB]
```

#### Four-Way Termination (Close Connection)
Closing a connection requires four steps because TCP is full-duplex (either side can close its transmitting end independently):
1. **FIN**: Client sends a FIN (Finish) packet to close its sending channel. (Client enters `FIN_WAIT_1`).
2. **ACK**: Server sends an ACK to acknowledge the FIN. (Server enters `CLOSE_WAIT`, Client enters `FIN_WAIT_2`). Server can still send remaining data.
3. **FIN**: Once the server is done sending data, it sends its own FIN packet. (Server enters `LAST_ACK`).
4. **ACK**: Client sends an ACK. (Client enters `TIME_WAIT` state for $2 \times \text{MSL}$ (Maximum Segment Lifetime, usually 60-240 seconds) to catch delayed packets before destroying the socket). Server enters `CLOSED`.

```text
       Client                                Server
         │                                     │
         │ ──── FIN ─────────────────────────► │ [CLOSE_WAIT]
[FIN_WAIT_1]                                   │
         │ ◄─── ACK ────────────────────────── │
[FIN_WAIT_2]                                   │
         │                                     │ (Sends remaining data...)
         │ ◄─── FIN ────────────────────────── │ [LAST_ACK]
         │                                     │
         │ ──── ACK ─────────────────────────► │
[TIME_WAIT]                                    │ [CLOSED]
```

### IP Addressing, CIDR, & Subnet Calculation Math
An IPv4 address consists of 32 bits divided into four 8-bit octets (e.g., `192.168.1.1`). 

#### CIDR Notation (Classless Inter-Domain Routing)
CIDR replaces traditional IP classes with a slash followed by the number of bits reserved for the network prefix (e.g., `10.0.0.0/16`).
* **Subnet Mask**: Defines which portion of the IP belongs to the network and which belongs to the host. A `/24` prefix has a mask of `255.255.255.0` (24 binary 1s followed by 8 binary 0s).
* **Usable Host Math**: The formula to calculate available hosts in a CIDR block is $2^{(32 - N)} - 2$ (where $N$ is the subnet prefix, and we subtract $2$ for the Network Address and Broadcast Address).
* **AWS Exception**: In AWS subnets, **5 IP addresses are reserved** per subnet:
  * `.0`: Network address.
  * `.1`: AWS VPC Router.
  * `.2`: AWS DNS server mapping.
  * `.3`: Future AWS features.
  * `.255`: Broadcast address.
  * **Actual Usable Hosts in AWS Subnet**: $2^{(32 - N)} - 5$.

#### Subnet Math Example (/26 Subnet)
* Total bits for hosts: $32 - 26 = 6$ bits.
* Total IPs: $2^6 = 64$ IPs.
* Non-cloud usable hosts: $64 - 2 = 62$.
* AWS usable hosts: $64 - 5 = 59$.

### DNS Resolution Cycle
When an application requests `api.example.com`, the OS performs a recursive lookup:

```text
  [ Client Application ] ──(1. Check /etc/hosts & cache)──► [ DNS Resolver (ISP/8.8.8.8) ]
                                                                       │
    ┌──────────────────────────────────────────────────────────────────┴──┐
    ▼ (2. Query ".")                                                      ▼ (4. Query ".com")
  [ Root Servers ]                                                      [ TLD Nameservers ]
    │ ▲                                                                   │ ▲
    └─┼──(3. Returns ".com" IP)                                           └─┼──(5. Returns "example.com" NS IP)
      │                                                                     │
      ▼ (6. Query "example.com")                                            │
  [ Authoritative DNS ] ────────────────────────────────────────────────────┘
    │ ▲
    └─┼──(7. Returns A Record: 203.0.113.50)
      ▼
  [ DNS Resolver ] ──(8. Cache & return IP to Client)──► [ Client App connects to 203.0.113.50 ]
```

### Routing Tables & Gateway Forwarding
Every OS and cloud network partition contains a **Route Table**. It determines where IP packets are sent based on the destination IP match.
* **Longest Prefix Match**: If multiple rules match a destination IP, the router selects the rule with the longest prefix (most specific subnet mask).
* **0.0.0.0/0 (Default Route)**: Matches all destinations not explicitly defined in the route table. It routes traffic to the default gateway (e.g., an Internet Gateway or NAT Gateway).

---

## 3. Production Usage

### Enterprise VPC Deployments
Modern enterprise deployments separate environments into tiered layers inside a **VPC (Virtual Private Cloud)**:

```text
                             VPC (10.0.0.0/16)
┌─────────────────────────────────────────────────────────────────────────┐
│  Public Subnet A (10.0.1.0/24)          Public Subnet B (10.0.2.0/24)   │
│ ┌─────────────────────────────┐        ┌─────────────────────────────┐  │
│ │   ALB (Application Load     │        │    NAT Gateway (Elastic IP) │  │
│ │   Balancer - Public IP)     │        │                             │  │
│ └──────────────┬──────────────┘        └──────────────┬──────────────┘  │
└────────────────┼──────────────────────────────────────┼─────────────────┘
                 │ (Routes to HTTP/8080)                │ (Outbound traffic only)
┌────────────────┼──────────────────────────────────────┼─────────────────┐
│  Private Subnet A (10.0.10.0/24)        Private Subnet B (10.0.11.0/24) │
│ ┌──────────────▼──────────────┐        ┌──────────────▼──────────────┐  │
│ │   App Server (EC2/ECS)      │        │    App Server (EC2/ECS)      │  │
│ └──────────────┬──────────────┘        └──────────────┬──────────────┘  │
└────────────────┼──────────────────────────────────────┼─────────────────┘
                 │ (Routes to DB/5432)                  │
┌────────────────┼──────────────────────────────────────┼─────────────────┐
│  Database Subnet A (10.0.20.0/24)      Database Subnet B (10.0.21.0/24) │
│ ┌──────────────▼──────────────┐        ┌──────────────▼──────────────┐  │
│ │   RDS PostgreSQL Master     │◄──────►│    RDS PostgreSQL Replica   │  │
│ └─────────────────────────────┘        └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

1. **Public Subnet**: Directly connected to the Internet Gateway. Hosts here have Public IPs. Typically hosts Load Balancers, NAT Gateways, and Bastion hosts.
2. **Private Subnet**: No direct path from the public internet. Hosts have private IPs only. Outbound internet access is enabled *only* via a **NAT Gateway** located in the public subnet.
3. **Database Subnet**: Isolated private subnets. Only allow ingress from the App Server security groups on the specific database port (e.g., `5432` for PostgreSQL).

### Production Scaling Considerations
* **TCP Port Exhaustion (TIME_WAIT)**: When a web server or proxy makes outbound requests (e.g., querying an API or database) at a high rate, it consumes source ports (usually ephemeral range `32768-60999`). If connections open and close rapidly, sockets sit in the `TIME_WAIT` state for 120 seconds. This can exhaust all ~28,000 ephemeral ports, causing new connections to fail with `Cannot assign requested address`.
  * *Fix*: Implement connection pooling, reduce TCP keepalive times, or enable `tcp_tw_reuse` in the kernel.
* **Keep-Alive Settings**: Reusing TCP sockets across multiple HTTP requests reduces the overhead of performing 3-way handshakes repeatedly. Set Nginx `keepalive_timeout` to `65s` to balance resource retention against connection overhead.

---

## 4. Hands-On Labs

### Beginner Lab: Network Diagnostics & Verification
Practice using basic command-line utilities to inspect local network configurations and verify remote targets.

1. **Check local interfaces and IP configuration**:
   ```bash
   # Show network interfaces and assigned IPs
   ip addr show
   
   # Or using older net-tools format
   ifconfig
   ```
2. **Inspect routing table paths**:
   ```bash
   # Display kernel routing table
   ip route show
   
   # Confirm default gateway (usually listed as "default via...")
   ```
3. **Diagnose DNS resolution queries**:
   ```bash
   # Lookup IP address of a hostname
   nslookup github.com
   
   # Query detailed DNS records including nameservers and query times
   dig github.com A
   ```
4. **Identify active listening ports**:
   ```bash
   # List listening TCP (t), UDP (u), numerical (n) sockets with PID owner (p)
   sudo ss -tulpn
   
   # Or using netstat
   sudo netstat -tulpn
   ```

### Intermediate Lab: Linux Routing & Port Forwarding
Set up a basic software-defined firewall configuration on a Linux VM using `iptables` and custom NAT routing rules.

1. **Enable IP Forwarding inside the Linux kernel**:
   ```bash
   sudo sysctl -w net.ipv4.ip_forward=1
   # Make it permanent by editing /etc/sysctl.conf and adding: net.ipv4.ip_forward = 1
   ```
2. **Configure NAT (Network Address Translation) masquerading** on public interface `eth0`:
   ```bash
   sudo iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
   ```
3. **Set up Port Forwarding (DNAT)**. Route traffic arriving on port 80 to an internal app container running on port 8080:
   ```bash
   sudo iptables -t nat -A PREROUTING -p tcp --dport 80 -j DNAT --to-destination 127.0.0.1:8080
   ```
4. **Save iptables rules permanently**:
   ```bash
   sudo apt-get install iptables-persistent -y
   sudo netfilter-persistent save
   ```

### Advanced Lab: Dual-Tier Subnet Planning & DNS Mocking
Create a custom isolated DNS and subnet lookup structure for testing multi-tier architectures.

1. **Host-Based DNS Override**:
   Add custom DNS definitions directly to `/etc/hosts` to mock endpoints locally without buying domains:
   ```bash
   sudo bash -c 'echo "127.0.0.1 db.internal.local api.internal.local" >> /etc/hosts'
   ```
2. **Run a lightweight local DNS server** with `dnsmasq`:
   ```bash
   sudo apt-get install dnsmasq -y
   
   # Configure /etc/dnsmasq.conf to route all '*.local' queries to a specific IP:
   sudo bash -c 'echo "address=/.local/192.168.100.10" >> /etc/dnsmasq.conf'
   
   sudo systemctl restart dnsmasq
   ```
3. **Verify the routing lookup** using `dig` targeted at the local resolver:
   ```bash
   dig @127.0.0.1 test.local
   ```

---

## 5. DevOps Perspective

### Integration with CI/CD
Self-hosted CI/CD runners (like GitHub Actions runners running in private subnets) make outbound connections to GitHub APIs to poll for jobs. They do not require inbound public Internet access (port 22 or 80 can remain closed), improving the security profile of the build environment.

### Integration with Containers & Kubernetes
Kubernetes delegates networking to CNI (Container Network Interface) plugins (e.g., Calico, Flannel, Cilium). 
* **Pod IP Allocation**: Every Pod receives a unique IP address in the cluster. Pods can communicate with other Pods directly without NAT.
* **Services abstraction**: Since Pods are ephemeral, Kubernetes `Service` objects provide a static virtual IP address (`ClusterIP`). `kube-proxy` uses kernel `iptables` or IPVS rules to load balance traffic destined for the service IP to the actual backend Pod IPs.

### Integration with AWS, IaC & Terraform
VPCs and routing policies are defined as code using Terraform to ensure reproducibility. Below is a minimal example configuration for a secure VPC layout:

```hcl
# main.tf
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = { Name = "production-vpc" }
}

resource "aws_subnet" "public_a" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = "us-east-1a"
  map_public_ip_on_launch = true

  tags = { Name = "public-subnet-a" }
}

resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.10.0/24"
  availability_zone = "us-east-1a"

  tags = { Name = "private-subnet-a" }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "main-igw" }
}

resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = { Name = "public-route-table" }
}

resource "aws_route_table_association" "public_assoc" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public_rt.id
}
```

---

## 6. Troubleshooting

### Real-World Incident 1: EKS Pod fails to connect to RDS Database
* **Symptom**: Pod log outputs read: `Connection timed out: db.production.local:5432`.
* **Root Cause**: The DB instance Security Group only permitted incoming connections from the EC2 worker node's host private IP range, but the pod was running with a distinct overlay Pod CIDR block (`192.168.0.0/16`) managed by the CNI.
* **Debugging & Recovery Steps**:
  1. Test network connectivity from inside the application pod:
     ```bash
     nc -zv db.production.local 5432
     # If it hangs until timeout, the block is at Layer 3/4 (Security Group, Route, or NACL).
     # If it returns "Connection refused", the database service is down or not listening on that port.
     ```
  2. Inspect AWS Security Group associated with the RDS instance.
  3. Add an Ingress rule allowing the EKS cluster security group or the specific Pod CIDR range on port `5432`.

### Real-World Incident 2: High Latency and Packet Drops (MTU Mismatch)
* **Symptom**: Web transactions are slow or fail completely when large payloads (like images or CSV exports) are requested, but small REST queries work fine.
* **Root Cause**: An MTU (Maximum Transmission Unit) mismatch. A VPN or tunnel adds encapsulation headers, reducing the usable MTU below the standard `1500` bytes. The network drops packets exceeding the path MTU if the "Don't Fragment" (DF) flag is set.
* **Debugging & Recovery Steps**:
  1. Run ping tests with various payload sizes to find the limit:
     ```bash
     ping -M do -s 1472 google.com
     # -M do specifies "Don't Fragment"
     # If it says "Frag needed and DF set", lower the size (-s) until it passes.
     ```
  2. Adjust the interface MTU settings:
     ```bash
     sudo ip link set dev eth0 mtu 1420
     ```

### Triage Commands Cheat Sheet
* `curl -Iv https://example.com`: Inspect raw HTTP headers and TLS negotiation steps.
* `nc -zvw3 10.0.10.25 3306`: Verify TCP connectivity to MySQL with a 3-second timeout limit.
* `tcpdump -i any port 53 -n`: Sniff DNS lookup queries in real-time.
* `mtr -r -c 10 1.1.1.1`: Run dynamic traceroute to identify hop latency averages.

---

## 7. Best Practices

* **Layer-Based Segregation**: Never put app servers or databases in public subnets. Keep them in private subnets, exposing only load balancers to public routes.
* **Least Privilege Firewalls**: Security Groups must never use generic rules like `0.0.0.0/0` for admin ports (e.g., port 22 or 3306). Bind them to specific Bastion IPs or VPN CIDR ranges.
* **VPC Flow Logs Enabled**: Always turn on VPC Flow Logs. They record metadata on all IP traffic inside the VPC, facilitating security audits and connectivity debugging.
* **Local DNS Caching**: Configure local caches (like `systemd-resolved` or CoreDNS) inside hosts and containers to prevent outbound DNS query amplification.

---

## 8. Security

### Hardening Network Protocols
1. **Disable Insecure SSL/TLS Protocols**: Force Nginx or ALB configurations to support TLS 1.2 and TLS 1.3 only, disabling outdated SSLv3, TLS 1.0, and TLS 1.1:
   ```nginx
   ssl_protocols TLSv1.2 TLSv1.3;
   ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256;
   ```
2. **Apply Default Deny NACLs**: Configure Network ACLs (which are stateless) at the subnet boundary to block all traffic by default, whitelisting only essential ephemeral and service ports.
3. **SSH Tunneling (Bastion Host)**: Do not assign public IPs to developers' VM instances. Force secure routing via a Bastion host using SSH jump tunnels:
   ```bash
   ssh -J admin@bastion-public-ip developer@app-private-ip
   ```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the difference between TCP and UDP?**
   - *Answer*: TCP is connection-oriented, reliable, and guarantees packet delivery and ordering via flow control and retransmissions. UDP is connectionless, fast, and does not guarantee delivery or packet ordering.
   - *Follow-up*: Which one would you use for monitoring metric streams? (Answer: UDP, because minor packet loss is acceptable to prioritize speed and low overhead).

2. **What are the 7 layers of the OSI Model?**
   - *Answer*: Physical, Data Link, Network, Transport, Session, Presentation, Application.
   - *Follow-up*: At which layer do Security Groups operate? (Answer: Layer 4, the Transport Layer, since they filter TCP/UDP ports).

3. **What is the difference between IPv4 and IPv6?**
   - *Answer*: IPv4 uses 32-bit addresses written in decimal (4.3 billion address limit). IPv6 uses 128-bit addresses written in hexadecimal, providing virtually infinite addresses.
   - *Follow-up*: Why does IPv6 improve routing efficiency? (Answer: It has simplified packet headers, reducing overhead on router CPUs).

4. **What is the difference between a Public IP and a Private IP?**
   - *Answer*: Public IPs are globally unique and routable across the public internet. Private IPs are reserved (under RFC 1918) for internal local networks and cannot be routed on the public internet directly.
   - *Follow-up*: What are the RFC 1918 private ranges? (Answer: `10.0.0.0/8`, `172.16.0.0/12`, and `192.168.0.0/16`).

5. **What is DNS (Domain Name System)?**
   - *Answer*: DNS is the database system that maps human-readable domain names (e.g., `google.com`) to machine-routable IP addresses (e.g., `142.250.190.46`).
   - *Follow-up*: Which port and transport protocol does DNS use by default? (Answer: Port 53, using UDP for standard queries and TCP for zone transfers).

6. **What is a MAC address?**
   - *Answer*: A Media Access Control address is a unique, physical hardware identifier burned into a network interface card (NIC) at Layer 2 (Data Link).
   - *Follow-up*: Can a MAC address change when a VM restarts? (Answer: Usually no, but in cloud environments, virtual MACs are allocated dynamically to ENIs (Elastic Network Interfaces)).

7. **What is a Subnet Mask?**
   - *Answer*: A bitmask that separates an IP address into its network ID component and host ID component.
   - *Follow-up*: What is the subnet mask of a `/28` block? (Answer: `255.255.255.240`).

8. **What are the default ports for HTTP, HTTPS, SSH, DNS, and Database servers like MySQL and PostgreSQL?**
   - *Answer*: HTTP (80), HTTPS (443), SSH (22), DNS (53), MySQL (3306), PostgreSQL (5432).
   - *Follow-up*: Why do we change the default SSH port on public servers? (Answer: To reduce automated ssh brute-force scanning bot traffic).

9. **What is the `ping` command, and what protocol does it use?**
   - *Answer*: `ping` tests target reachability and round-trip times. It uses the ICMP (Internet Control Message Protocol) at Layer 3.
   - *Follow-up*: Why might a host be running fine but not respond to ping queries? (Answer: The host's firewall rules are blocking inbound ICMP traffic).

10. **What is a Gateway?**
    - *Answer*: A gateway is a router node that connects one network partition (like a private VPC subnet) to an external network (like the internet).
    - *Follow-up*: What happens if a VM has no default gateway configured? (Answer: It can only communicate with other machines in its own local subnet).

### Intermediate Questions (10)

11. **Explain the TCP 3-Way Handshake.**
    - *Answer*: The client sends a `SYN` packet. The server replies with a `SYN-ACK` packet. The client responds with an `ACK` packet, establishing a connection.
    - *Follow-up*: What is a SYN Flood attack? (Answer: A DoS attack where a client sends thousands of SYN packets but ignores the SYN-ACKs, filling the server's connection queues).

12. **Explain the TCP 4-Way Close Handshake.**
    - *Answer*: Either side sends a `FIN` packet. The recipient responds with an `ACK`. Then, the recipient sends its own `FIN` packet. The initiator responds with an `ACK`, transitioning to `TIME_WAIT` before closing.
    - *Follow-up*: Why is the `TIME_WAIT` state necessary? (Answer: To ensure the last ACK packet was received by the server, and to allow stray packets in transit to expire).

13. **What is CIDR notation? How does a /24 subnet differ from a /16 subnet?**
    - *Answer*: Classless Inter-Domain Routing defines network bits. A `/24` has 24 bits for the network ($256$ IPs). A `/16` has 16 bits for the network ($65,536$ IPs).
    - *Follow-up*: Which one is broader? (Answer: A `/16` subnet is much broader and is typically used for entire VPCs, while `/24` is used for individual subnets).

14. **What is the difference between a Route Table and a Router?**
    - *Answer*: A Router is a device (physical or virtual) that forwards packets between networks. A Route Table is the configuration database stored inside the router listing IP destinations and target gateways.
    - *Follow-up*: How does a route rule pointing to a local interface look? (Answer: Typically designated as `10.0.0.0/16 target local`).

15. **What is the difference between Security Groups and Network ACLs (NACLs)?**
    - *Answer*: 
      * Security Groups are **stateful** (return traffic is automatically allowed), operate at the **instance level**, and only support "allow" rules.
      * NACLs are **stateless** (return traffic must be explicitly allowed), operate at the **subnet level**, and support both "allow" and "deny" rules.
    - *Follow-up*: If an SG allows port 80 but the NACL blocks it, can a user connect? (Answer: No, because NACLs are evaluated first for inbound traffic, and block rules override SG allows).

16. **Explain DNS Record types: A, CNAME, MX, TXT, and ALIAS.**
    - *Answer*:
      * `A`: Maps domain names directly to IPv4 addresses.
      * `CNAME`: Canonical Name, maps a domain to another domain (alias).
      * `MX`: Mail Exchange, directs email routing to mail servers.
      * `TXT`: Arbitrary text, used for domain ownership validation (SPF/DKIM).
      * `ALIAS`: A virtual record that behaves like CNAME but resolves to IP addresses at the DNS server level (used for root domains).
    - *Follow-up*: Why can't you put a CNAME record on a root domain like `example.com`? (Answer: RFC standards restrict CNAMEs from co-existing with other records like MX or NS on the zone apex).

17. **What is NAT (Network Address Translation), and why is it used?**
    - *Answer*: NAT translates private IP addresses inside a local network into a single public IP to route packets on the internet. It enables private VMs to communicate outbound without exposing their private IPs directly.
    - *Follow-up*: What is the difference between NAT Gateway and NAT Instance? (Answer: NAT Gateway is a managed, highly available AWS service. NAT Instance is a single EC2 instance running NAT software configured manually).

18. **What is a Load Balancer? What is the difference between Layer 4 and Layer 7 load balancing?**
    - *Answer*: A load balancer distributes incoming network traffic across a backend group of servers.
      * Layer 4 (Network/Transport): Routes traffic based on IP protocol and ports (fast, no SSL/HTTP header inspection).
      * Layer 7 (Application): Routes traffic based on HTTP content, URLs, cookies, and headers (supports TLS termination, path routing).
    - *Follow-up*: Which AWS resource maps to Layer 7? (Answer: Application Load Balancer (ALB)).

19. **What is DHCP (Dynamic Host Configuration Protocol)?**
    - *Answer*: DHCP dynamically assigns IP addresses, subnet masks, default gateways, and DNS servers to client hosts on boot.
    - *Follow-up*: How does DHCP function without an IP address on boot? (Answer: It uses Layer 2 UDP broadcast queries sent to IP `255.255.255.255`).

20. **What is MTU (Maximum Transmission Unit)?**
    - *Answer*: The maximum size of a packet (in bytes) that can be sent over a physical network interface. The standard internet MTU is `1500` bytes.
    - *Follow-up*: What is Jumbo Frames? (Answer: A configuration enabling MTUs up to `9000` bytes, common in internal cloud VPCs to increase network throughput).

### Advanced Questions (21-30)

21. **What is TCP Port Exhaustion, and how do you prevent it in high-traffic servers?**
    - *Answer*: Port exhaustion occurs when a system opens too many outbound connections, consuming all available ephemeral ports. Since sockets stay in `TIME_WAIT` for 2 minutes after closing, new connections are blocked.
    - *Follow-up*: What sysctl tuning prevents this? (Answer: Setting `net.ipv4.tcp_tw_reuse = 1` and increasing the range via `net.ipv4.ip_local_port_range`).

22. **Explain TCP window size and window scaling.**
    - *Answer*: TCP window size is the maximum amount of byte data a sender can transmit without receiving an ACK confirmation. Window scaling allows this value to scale past the default 65KB limit in high-latency networks.
    - *Follow-up*: What is the "Long Fat Pipe" problem? (Answer: High-bandwidth, high-latency links where default TCP window sizes limit speed because the sender must wait for ACKs over long distances).

23. **What is DNS Propagation, and how does TTL (Time to Live) affect it?**
    - *Answer*: The time it takes for DNS updates to propagate globally to all caching resolvers. The TTL value (in seconds) tells DNS resolvers how long they should cache the record before querying the authoritative nameserver again.
    - *Follow-up*: How do you prepare DNS for a migration? (Answer: Lower the record's TTL to 60 seconds days before the migration, then restore it afterwards).

24. **Explain the difference between SNAT and DNAT.**
    - *Answer*:
      * SNAT (Source NAT): Alters the source IP in the packet header. Used when private hosts connect out to the internet (e.g., via NAT Gateway).
      * DNAT (Destination NAT): Alters the destination IP in the packet header. Used to redirect incoming traffic to internal servers (e.g., port forwarding).
    - *Follow-up*: At what stage of routing is DNAT evaluated? (Answer: During the `PREROUTING` chain in iptables).

25. **How do CNI plugins work in Kubernetes networking?**
    - *Answer*: Kubernetes CNI plugins set up network namespaces, create virtual interface pairs (veth), attach them to host bridges, and assign IPs to pods according to the cluster's network policy.
    - *Follow-up*: Name two common CNI plugins. (Answer: Calico (supports NetworkPolicies) and Flannel (simple overlay)).

26. **What is VPC Peering, and what are its routing limitations?**
    - *Answer*: A direct network connection between two VPCs allowing communication using private IPs. The limitation is that it **does not support transitive routing** (VPC A peering with B, and B with C, does not allow A to talk to C).
    - *Follow-up*: How do you resolve transitive routing limitations in large VPC networks? (Answer: Implement AWS Transit Gateway).

27. **Explain TCP Fast Open (TFO) and how it optimizes connections.**
    - *Answer*: TFO allows clients to include application data directly inside the initial `SYN` packet during subsequent connections, eliminating the handshake round-trip latency.
    - *Follow-up*: How does TFO verify connection legitimacy? (Answer: The server issues a secure TFO cookie to the client during the first handshake).

28. **What is Anycast routing, and how is it used in CDNs?**
    - *Answer*: A routing methodology where multiple servers located in different geographical areas share the exact same IP address. Routers send the packets to the geographically closest server.
    - *Follow-up*: Which DNS services use Anycast? (Answer: AWS Route 53 and Cloudflare resolvers (`1.1.1.1`)).

29. **Explain how HTTP Keep-Alive (persistent connections) impacts web server resources.**
    - *Answer*: It reduces CPU usage by avoiding TCP handshakes for subsequent page requests, but holds sockets open in memory, which can exhaust RAM on servers under high concurrent connection loads.
    - *Follow-up*: How does Nginx mitigate this resource hold? (Answer: By setting `keepalive_requests` limits to close connections after a fixed number of requests).

30. **What is the difference between BGP (Border Gateway Protocol) routing and static routing?**
    - *Answer*: Static routing uses manually declared route tables. BGP is a dynamic routing protocol that allows routers to exchange routing pathways dynamically across the internet based on network health and latency.
    - *Follow-up*: Where is BGP used in AWS? (Answer: Direct Connect links and AWS VPN tunnels using dynamic routing).

### Scenario-Based Questions (31-40)

31. **Your application container cannot resolve an external API domain. How do you troubleshoot?**
    - *Answer*: 
      1. Check DNS settings: `cat /etc/resolv.conf` to check nameservers.
      2. Verify local lookup capabilities: Run `nslookup api.external.com`.
      3. Verify external internet access: Run `curl -I https://api.external.com`.
    - *Fix*: If nameservers are missing, configure container networks or map standard DNS (`8.8.8.8`).

32. **An EC2 instance in a private subnet cannot connect to the internet to run `yum update`. Why?**
    - *Answer*: The private subnet lacks a route to a NAT Gateway, or the NAT Gateway itself is missing or not located in a public subnet with internet routing access.
    - *Fix*: Check the subnet's route table. Add a route: `0.0.0.0/0 -> nat-xxxxxxxxxx`. Ensure the NAT Gateway resides in a public subnet.

33. **Two subnets in different VPCs need to communicate, but IP address overlapping is discovered. How do you handle this?**
    - *Answer*: VPC Peering cannot be established if CIDR blocks overlap.
    - *Fix*: Re-architect one VPC's IP schema, or use PrivateLink (endpoint connections) to expose specific application interfaces without peering networks.

34. **The security scan reports that port 80 is open on your web server, but you only want HTTPS. How do you redirect and close port 80 securely?**
    - *Answer*: Run redirect logic inside the server configuration while locking firewall ingress.
    - *Fix*: In Nginx, redirect port 80:
      ```nginx
      server {
          listen 80;
          return 301 https://$host$request_uri;
      }
      ```

35. **A containerised app throws "Too many open files" or socket errors under load. How do you check if it is running out of ports?**
    - *Answer*: Monitor the counts of sockets currently in use.
    - *Fix*: Run `ss -s` to view summaries of socket states. Check system limits via `sysctl fs.file-max` and increase container ulimits.

36. **You deploy an Application Load Balancer, but target groups show "Unhealthy" with HTTP 502/503. How do you diagnose?**
    - *Answer*: The ALB cannot successfully connect to the backend instances on the designated health check endpoint.
    - *Fix*: Verify the instances' Security Groups permit HTTP ingress from the ALB's security group. Check instance logs to see if the web app daemon is running.

37. **A user reports that the website is loading very slowly. How do you identify if it is a DNS issue or a network latency issue?**
    - *Answer*: Analyze the connection breakdown.
    - *Fix*: Use `curl -w` to print phase durations:
      ```bash
      curl -o /dev/null -w "DNS: %{time_namelookup}s | Connect: %{time_connect}s | Total: %{time_total}s\n" https://example.com
      ```
      If `time_namelookup` is high, it's a DNS latency issue. If `time_connect` is high, it's a TCP routing issue.

38. **Your database server is receiving traffic from an unknown external IP address despite being in a private subnet. How could this happen and how do you block it?**
    - *Answer*: A misconfigured route table rule, a compromised bastion forwarding traffic, or an open NAT Gateway forwarding external traffic.
    - *Fix*: Lock down the database Security Group to block all ingress except the exact private security group of the App servers.

39. **You run `traceroute` to a server, and it shows stars (`* * *`) after a certain hop. What does this mean?**
    - *Answer*: The router at that specific hop is configured to drop ICMP TTL-expired packets or has firewalls blocking them for security reasons.
    - *Fix*: It does not necessarily indicate a network failure. Use TCP-based tracing if ICMP is blocked: `tcptraceroute <host> 80`.

40. **You configured a new Security Group rule to allow port 3000, but traffic is still blocked. What else could be blocking it?**
    - *Answer*: Other security layers in the pathway.
    - *Fix*: Check the subnet's Network ACL rules (NACLs), check local host firewalls (`ufw` or `iptables`), or verify if the app service is actually listening on port 3000 (`ss -tulpn`).

### Real Production Questions (41-50)

41. **How does a reverse proxy like Nginx pass client IP addresses to backend application servers?**
    - *Answer*: Nginx appends the client IP to the request header before proxying:
      ```nginx
      proxy_set_header X-Real-IP $remote_addr;
      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
      ```

42. **How does TLS termination work on an AWS Application Load Balancer?**
    - *Answer*: The ALB decrypts the TLS certificate from the client, reads the request parameters, and passes the unencrypted HTTP traffic to the backend instances over private subnets.

43. **What is the difference between path-based routing and host-based routing on an ALB?**
    - *Answer*: Path-based routing routes requests based on URL paths (e.g., `/api` goes to API servers, `/static` to storage). Host-based routing routes requests based on the HTTP Host header (e.g., `api.example.com` vs `web.example.com`).

44. **How does Docker bridge networking work internally?**
    - *Answer*: Docker creates a virtual bridge interface `docker0` on the host. Each container gets a virtual interface (`veth`) linked to the bridge, and Docker uses iptables NAT rules to translate packets sent out from the bridge.

45. **How does Kubernetes kube-proxy manage service IP routing?**
    - *Answer*: In `iptables` mode, `kube-proxy` configures host iptables rules to randomly intercept packets heading to service IPs and map them to backend Pod IPs. In `IPVS` mode, it uses hash tables for faster performance.

46. **What is the purpose of an Internet Gateway (IGW) in AWS?**
    - *Answer*: The IGW connects a VPC to the internet. It performs NAT translations for instances with public IPs, mapping their private VPC IPs to their public elastic IPs.

47. **How do you resolve a "split-horizon" DNS configuration?**
    - *Answer*: Set up separate DNS zones for internal and external requests, routing queries from inside the VPC to internal zones and public requests to public zones.

48. **What is the difference between symmetric and asymmetric routing?**
    - *Answer*: Symmetric routing means packet requests and responses travel over the exact same path. Asymmetric routing occurs when responses return over a different route path than requests, which can trigger stateful firewall blocks.

49. **What is a Virtual Private Gateway (VGW) and how does it differ from a Transit Gateway?**
    - *Answer*: A VGW connects a single VPC to a physical datacenter via VPN or Direct Connect. A Transit Gateway acts as a central hub connecting multiple VPCs and datacenters together in a star-network topology.

50. **How does the Linux kernel handle IP forwarding?**
    - *Answer*: When IP forwarding is enabled, if a packet arrives on one interface with a destination IP not belonging to the host, the kernel queries its route table and forwards the packet out of another interface toward its target.

---

## 10. Real-World Scenarios

### Playbook 1: DNS Resolution Failures (NXDOMAIN / SERVFAIL)
If an application returns DNS resolution failures:
1. **Determine the exact error code**:
   ```bash
   dig api.example.local
   # NXDOMAIN: Domain does not exist. Check spelling or registrars.
   # SERVFAIL: Resolver failure. Check nameserver reachability.
   ```
2. **Bypass the local resolver**:
   Query an external resolver directly to check if the error is local:
   ```bash
   dig @8.8.8.8 api.example.local
   ```
3. **Verify the resolv.conf config**:
   ```bash
   cat /etc/resolv.conf
   # Ensure nameserver lines point to active resolvers.
   ```

### Playbook 2: Connection Refused vs. Connection Timeout
Understanding where a request fails is key to resolving outages:
* **Connection Refused**: The packet reached the destination host, but nothing was listening on the port.
  * *Triage*: Check host service status (`sudo systemctl status app`) or socket listeners (`ss -tulpn`).
* **Connection Timeout**: The packet was dropped in transit. No handshake or response returned.
  * *Triage*: Check firewalls, route tables, and Security Group rules.

### Playbook 3: Subnet CIDR IP Exhaustion
When a Kubernetes or EC2 subnet runs out of IP addresses:
1. **Identify IP usage counts**:
   ```bash
   # Count IPs in a VPC or subnet via CLI or console
   aws ec2 describe-subnets --subnet-ids subnet-xxxxxxxx --query "Subnets[*].AvailableIpAddressCount"
   ```
2. **Resolution Strategy**:
   * You cannot resize a subnet once created.
   * *Mitigation*: Create a new subnet with a broader CIDR block inside the VPC, assign it to your auto-scaling groups, and migrate workloads.
   * *Kubernetes fix*: Switch to overlay CNIs (like Cilium) that reuse host IPs or allocate broader pod CIDR subnets separate from physical VPC IPs.

---

## 11. Mini Projects

### Project: Terraform Multi-Tier VPC Network Infrastructure
Create a repeatable, production-grade cloud network infrastructure with segmented public and private tiers.

Save the following configuration as `main.tf` to build the topology:

```hcl
# AWS Multi-Tier Network Module

provider "aws" {
  region = "us-east-1"
}

# 1. Define VPC
resource "aws_vpc" "devops_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  
  tags = {
    Name = "DevopsMaster-VPC"
  }
}

# 2. Public Subnet for ALB and NAT
resource "aws_subnet" "public_subnet" {
  vpc_id                  = aws_vpc.devops_vpc.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = "us-east-1a"
  map_public_ip_on_launch = true

  tags = {
    Name = "Public-Subnet-A"
  }
}

# 3. Private Subnet for App Services
resource "aws_subnet" "private_subnet" {
  vpc_id            = aws_vpc.devops_vpc.id
  cidr_block        = "10.0.10.0/24"
  availability_zone = "us-east-1a"

  tags = {
    Name = "Private-Subnet-A"
  }
}

# 4. Internet Gateway for Public Routing
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.devops_vpc.id
  tags = {
    Name = "VPC-InternetGateway"
  }
}

# 5. Elastic IP for NAT
resource "aws_eip" "nat_eip" {
  domain = "vpc"
}

# 6. NAT Gateway for Private Subnet Outbound Access
resource "aws_nat_gateway" "nat_gw" {
  allocation_id = aws_eip.nat_eip.id
  subnet_id     = aws_subnet.public_subnet.id

  tags = {
    Name = "VPC-NATGateway"
  }
}

# 7. Route Tables
resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.devops_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = { Name = "Public-RouteTable" }
}

resource "aws_route_table" "private_rt" {
  vpc_id = aws_vpc.devops_vpc.id

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.nat_gw.id
  }

  tags = { Name = "Private-RouteTable" }
}

# 8. Route Associations
resource "aws_route_table_association" "public_assoc" {
  subnet_id      = aws_subnet.public_subnet.id
  route_table_id = aws_route_table.public_rt.id
}

resource "aws_route_table_association" "private_assoc" {
  subnet_id      = aws_subnet.private_subnet.id
  route_table_id = aws_route_table.private_rt.id
}
```

---

## 12. Notes & Cheat Sheets

### Network Subnet Reference Cheat Sheet
* `/32`: 1 IP Address (Specific host route).
* `/30`: 4 IP Addresses (Point-to-point links, 2 usable).
* `/28`: 16 IP Addresses (11 usable in AWS).
* `/24`: 256 IP Addresses (251 usable in AWS).
* `/16`: 65,536 IP Addresses (65,531 usable in AWS).

### Triage Flags Matrix
| Command | Flags | Description |
| :--- | :--- | :--- |
| `ss` | `-tulpn` | TCP/UDP sockets with process names |
| `tcpdump` | `-i any -nn port 80` | Sniff port 80 traffic with numerical IPs |
| `mtr` | `-r -c 5` | Report network hop latency and package drops |
| `curl` | `-Iv` | View header details and TLS certificates |

---

## 13. Documentation & Resources

* [AWS VPC Networking Documentation](https://docs.aws.amazon.com/vpc/)
* Recommended Book: *TCP/IP Illustrated Volume 1* by W. Richard Stevens.
* Youtube: *Computer Networks* by Practical Networking.

---

## 14. Interviewer Mindset

* **Why they ask**: Interviewers want to ensure you can trace connections between containers and databases without relying on default networks, and that you understand latency and isolation boundaries.
* **Red Flags**: Suggesting `0.0.0.0/0` security group rules to solve connection issues, not knowing the difference between TCP and UDP, or not understanding the difference between Security Groups (stateful) and NACLs (stateless).

---

## 15. Resume Perspective

* **ATS Keywords**: VPC, CIDR Subnetting, Security Groups, NACLs, NAT Gateways, DNS Records, Load Balancing (ALB/NLB), Route Tables, Ephemeral Ports, TCP/IP Handshake.
* **Resume Bullet Points**:
  - *"Designed and deployed a highly secure multi-tier AWS VPC architecture with segmented public and private subnets, reducing data-layer exposure to the public internet by 100%."*
  - *"Configured Nginx connection keepalives and optimized sysctl tcp_tw_reuse parameters, mitigating TIME_WAIT socket exhaustion bottlenecks on high-concurrency gateway servers."*

---

## 16. Company-Level Expectations

* **DevOps Intern**: Know basic ports, difference between TCP/UDP, and how to verify host connections using `ping` and `curl`.
* **Junior DevOps (1 Year)**: Ability to design secure subnet topologies, troubleshoot DNS query paths, read `tcpdump` logs, and construct AWS Security Group and Route Table linkages using Terraform.

---

## 17. Final Assessment

### 5 Sample MCQs
1. **Which AWS resource is stateful?**
   - A) Network ACL (NACL)
   - B) Security Group
   - C) Route Table
   - D) Internet Gateway
   - *Answer*: B (Security Group)

2. **What is the number of usable IP addresses in a standard /24 subnet created inside an AWS VPC?**
   - A) 256
   - B) 254
   - C) 251
   - D) 250
   - *Answer*: C (251)

3. **What is the default TCP state of a socket that is waiting to catch stray packets after the connection is closed?**
   - A) CLOSE_WAIT
   - B) FIN_WAIT_2
   - C) LAST_ACK
   - D) TIME_WAIT
   - *Answer*: D (TIME_WAIT)

4. **Which DNS record maps a domain directly to an IP address?**
   - A) CNAME
   - B) A
   - C) MX
   - D) TXT
   - *Answer*: B (A)

5. **Which protocol does traceroute use by default on Linux environments?**
   - A) TCP
   - B) UDP
   - C) ICMP
   - D) BGP
   - *Answer*: B (UDP - Note: Linux traceroute uses UDP by default on high ports, whereas Windows tracert uses ICMP)

### 1 Practical Assignment
* **Task**: Using the command line or a script, verify if standard HTTP port `80` and HTTPS port `443` are open on target site `github.com`. Print a clear summary message for each check indicating whether it succeeded or failed, and measure DNS lookup latency using `curl`.
