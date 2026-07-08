# 🌐 Chapter 2: Computer Networking & Cloud Architecture

Welcome to Chapter 2 of the **DevOps Master Handbook**. This chapter introduces computer networking, detailing the layers, protocols, and mechanisms that allow distributed systems, cloud services, and container clusters to communicate.

---

## 1. Introduction

**Computer Networking** is the engineering practice of connecting compute nodes (virtual servers, containers, routers, databases) to exchange data packets securely and efficiently. In DevOps, networking is virtualized; we define routing tables, access controls, and subnets completely as software.

---

## 2. Why do we need this?

A modern cloud-native system is composed of distributed, decoupled microservices. We need networking to:
1. **Connect Microservices**: Enable frontend containers to communicate with backend APIs and database clusters.
2. **Enforce Security Boundaries**: Isolate sensitive database systems inside private networks while allowing web traffic to pass through load balancers.
3. **Optimize Resource Routing**: Route user requests dynamically to the nearest geographic hosting servers, reducing latency.
4. **Achieve High Availability**: Automatically route traffic away from failing servers to healthy replicas.

---

## 3. Problem it solves

Before modern virtualized networking and cloud VPCs:
* **Physical Hardware Dependencies**: Deploying or segmenting networks required manual cabling, routing switches, and physical hardware firewall configurations in data centers.
* **High IP Address Cost**: Traditional IPv4 ranges were hard to allocate dynamically.
* **Lack of Isolation**: Servers shared the same flat network segments, meaning if one server was compromised, attackers could access all other servers easily.

Modern software-defined networking (SDN) solves this by letting engineers spin up secure, isolated, and scalable virtual networks programmatically (e.g. AWS VPCs) in seconds.

---

## 4. Real-World Analogy

Think of computer networking as the **Global Postal System**:
* **The IP Address** is the physical mailing address of a house (including street name and zip code).
* **The Packet** is the letter/parcel being sent, stamped with a sender and receiver address.
* **The Port** is a specific apartment number or mailbox slot at the destination house. (e.g. apartment 80 handles HTTP letters, apartment 443 handles secure HTTPS packages).
* **The Router (Layer 3)** is the postal sorting center that determines which truck or highway path the packet should travel on.
* **The Switch (Layer 2)** is the local mail carrier who delivers letters to specific mailboxes inside a single building based on the MAC address.
* **DNS** is the Yellow Pages directory that maps human names (e.g. "Google Store") to their physical postal addresses.

---

## 5. Networking Architecture Diagrams

### OSI vs. TCP/IP Protocol Suite Mapping
```text
  OSI Model (7 Layers)           TCP/IP Protocol Suite
+----------------------+       +-------------------------+
| 7. Application       |       |                         |
| 6. Presentation      | ----> |  Application Layer      | (HTTP, DNS, SSH, SSL/TLS)
| 5. Session           |       |                         |
+----------------------+       +-------------------------+
| 4. Transport         | ----> |  Transport Layer        | (TCP, UDP)
+----------------------+       +-------------------------+
| 3. Network           | ----> |  Internet Layer         | (IP, ICMP, Routing)
+----------------------+       +-------------------------+
| 2. Data Link         | ----> |  Network Access Layer   | (Ethernet, MAC, ARP)
| 1. Physical          |       |                         |
+----------------------+       +-------------------------+
```

### Flow Diagram: DNS Resolution Lifecycle
When a browser queries a domain name, the hierarchical DNS system resolves it recursively.

```mermaid
sequenceDiagram
    autonumber
    Client App->>Local Resolver (CoreDNS/ISP): Resolve www.example.com
    Local Resolver (CoreDNS/ISP)->>Root Nameserver (.): Query www.example.com
    Root Nameserver .-->>Local Resolver (CoreDNS/ISP): Refer to TLD Nameserver (.com)
    Local Resolver (CoreDNS/ISP)->>TLD Nameserver (.com): Query www.example.com
    TLD Nameserver (.com)-->>Local Resolver (CoreDNS/ISP): Refer to Authoritative DNS (AWS Route 53)
    Local Resolver (CoreDNS/ISP)->>Authoritative DNS: Query www.example.com
    Authoritative DNS-->>Local Resolver (CoreDNS/ISP): Return IP 93.184.216.34 (A Record)
    Local Resolver (CoreDNS/ISP)-->>Client App: Return IP 93.184.216.34
```

---

## 6. Internal Working

Network communication relies on **encapsulation** and **decapsulation**:
1. **Encapsulation (Sender)**: As data moves down the layers, each layer wraps the payload with its own protocol header:
   * **Application**: Prepares the HTTP request.
   * **Transport**: Wraps the request with a **TCP Header** containing source/destination ports (e.g. 443).
   * **Network**: Wraps it with an **IP Header** containing source/destination IP addresses (creates a Packet).
   * **Data Link**: Wraps it with an **Ethernet Header** containing host MAC addresses (creates a Frame).
2. **Decapsulation (Receiver)**: The target machine reads the frame, strips the headers layer-by-layer up the stack, and processes the raw HTTP request.

---

## 7. Core Components & Subsystems

1. **IP Addressing (v4/v6)**: Unique identifiers assigned to network nodes.
2. **Subnetting (CIDR)**: Segmenting IP networks into smaller, isolated networks to optimize routing and enforce security.
3. **Routing Tables**: System records determining the next hop (router IP) for outbound packets.
4. **Firewalls (NACLs/Security Groups)**: Access rules blocking or allowing packets based on ports, IPs, or connection states.

---

## 8. Installation & Setup: Diagnostic Tools Bootstrap

To audit networks, bootstrap the standard diagnostic tool utilities on your Linux server instances:

1. **Install Diagnostic utilities**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y net-tools iputils-ping traceroute dnsutils curl netcat-openbsd tcpdump
   ```
2. **Verify Interfaces**:
   ```bash
   ip addr show
   ```
3. **Verify active default routes**:
   ```bash
   ip route show
   ```
