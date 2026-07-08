# 🌐 Phase 2: Computer Networking (Days 6–8)

This phase covers essential computer networking concepts necessary to configure, secure, and debug distributed web environments.

---

## 🏗️ Networking Models & Layers

Networking is categorized into levels of abstraction using the **OSI Model** (conceptual) and the **TCP/IP Model** (practical protocol suite).

### OSI vs. TCP/IP Mapping
```mermaid
graph LR
    subgraph OSI ["OSI Model (7 Layers)"]
        Application_7["7. Application"]
        Presentation_6["6. Presentation"]
        Session_5["5. Session"]
        Transport_4["4. Transport"]
        Network_3["3. Network"]
        DataLink_2["2. Data Link"]
        Physical_1["1. Physical"]
    end

    subgraph TCPIP ["TCP/IP Model (4 Layers)"]
        Application_T["Application Layer"]
        Transport_T["Transport Layer"]
        Internet_T["Internet Layer"]
        NetworkAccess_T["Network Access Layer"]
    end

    Application_7 --> Application_T
    Presentation_6 --> Application_T
    Session_5 --> Application_T
    Transport_4 --> Transport_T
    Network_3 --> Internet_T
    DataLink_2 --> NetworkAccess_T
    Physical_1 --> NetworkAccess_T
```

* **Application Layer**: User interaction protocols (`HTTP`, `DNS`, `SSH`, `FTP`).
* **Transport Layer**: Host-to-host data transit and flow control (`TCP`, `UDP`).
* **Internet Layer**: IP routing and addressing across boundaries (`IP`, `ICMP`).
* **Network Access Layer**: Physical medium and hardware addressing (`Ethernet`, `ARP`, `MAC`).

---

## 🔍 Domain Name System (DNS)

DNS translates human-readable hostnames (e.g., `google.com`) into computer-readable IP addresses.

### DNS Resolution Flow
```mermaid
sequenceDiagram
    autonumber
    Client->>Recursive Resolver: Resolve api.example.com
    Note over Recursive Resolver: Checks local cache first
    Recursive Resolver->>Root Nameserver: Query api.example.com
    Root Nameserver-->>Recursive Resolver: Refer to .com TLD Nameserver
    Recursive Resolver->>TLD Nameserver (.com): Query api.example.com
    TLD Nameserver (.com)-->>Recursive Resolver: Refer to authoritative DNS (Route 53)
    Recursive Resolver->>Authoritative DNS: Query api.example.com
    Authoritative DNS-->>Recursive Resolver: Return IP 192.0.2.40 (A record)
    Recursive Resolver-->>Client: Return IP 192.0.2.40
```

### DNS Records Table
| Record Type | Purpose | Example |
| :--- | :--- | :--- |
| **A** | Maps a domain name to an IPv4 address | `example.com -> 93.184.216.34` |
| **AAAA** | Maps a domain name to an IPv6 address | `example.com -> 2606:2800:220:1:248:1893:25c8:1946` |
| **CNAME** | Creates an alias pointing to another domain name | `www.example.com -> example.com` |
| **MX** | Specifies mail servers responsible for email delivery | `mail.example.com (Priority: 10)` |
| **TXT** | Arbitrary text (used for SPF/DKIM verification) | `"v=spf1 include:_spf.google.com ~all"` |

---

## 🔀 Load Balancers vs. Reverse Proxies

| Feature | Reverse Proxy (e.g., Nginx, HAProxy) | Load Balancer (e.g., AWS ALB) |
| :--- | :--- | :--- |
| **Primary Goal** | Protect/shield backend servers, handle SSL termination, cache responses, rewrite URLs. | Distribute network traffic evenly across a pool of target backend servers. |
| **Routing Layer** | Layer 7 (Application parameters like URI path, headers, cookies). | Layer 4 (TCP/UDP ports) or Layer 7 (HTTP parameters). |
| **Caching** | Excellent built-in support. | Minimal or delegated to CDN layers. |

---

## 🔢 Subnetting & CIDR (Classless Inter-Domain Routing)

CIDR notation defines an IP address range. It consists of a base IP and a subnet mask length (e.g. `/24`).

* `/32`: 1 single IP address (`2^(32-32) = 1`).
* `/24`: 256 IP addresses (`2^(32-24) = 256`).
* `/16`: 65,536 IP addresses (`2^(32-16) = 65,536`).
* `/8`: 16,777,216 IP addresses (`2^(32-8)`).

### Private IP Address Ranges (RFC 1918)
These ranges are reserved for internal networks and are not routable on the public internet:
* `10.0.0.0/8` (10.0.0.0 – 10.255.255.255)
* `172.16.0.0/12` (172.16.0.0 – 172.31.255.255)
* `192.168.0.0/16` (192.168.0.0 – 192.168.255.255)

---

## 🛡️ Firewalls & Security Rules

* **Stateless Firewall**: Filters packets based on source/destination IP, port, and protocol without tracking connection state (e.g., Subnet Network Access Control Lists - NACLs in AWS).
* **Stateful Firewall**: Monitors active connection states. If an outbound connection is initiated, the return inbound traffic is automatically allowed through the firewall (e.g., Security Groups in AWS).

---

## 🐞 Networking Troubleshooting Checklist

### 1. Identify Connection Latency or Loss
**Symptom**: Requests are slow or failing.
```bash
# 1. Ping remote host to check packet loss & latency
ping -c 10 8.8.8.8

# 2. Check the path and locate routing bottleneck points
traceroute google.com
```

### 2. Verify Port Listening & Connections
**Symptom**: Service is running but clients cannot connect.
```bash
# 1. Check if server process is listening locally
sudo ss -tulpn | grep :80

# 2. Test port connectivity from client side
nc -zv <server-ip> 80
```

### 3. Check MTU (Maximum Transmission Unit) issues
**Symptom**: Small packets transit fine (like SSH session setup), but large transfers hang or freeze.
```bash
# Test with a large packet size (1500 bytes) with Don't Fragment flag (DF)
ping -M do -s 1472 8.8.8.8
```
