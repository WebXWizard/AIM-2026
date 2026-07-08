# ❓ Phase 2 Interview Questions: Computer Networking (50+ Questions)

This compilation contains 50+ networking interview questions and answers, covering core protocols, diagnostic tools, and infrastructure routing.

---

## 🌐 Section 1: Protocols, Layers & Models (1–25)

#### 1. What is the OSI Model and how many layers does it have?
The Open Systems Interconnection (OSI) model is a conceptual model that standardizes the network communication functions of telecommunication systems. It has 7 layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application.

#### 2. Explain the difference between Layer 4 and Layer 7 Load Balancing.
* **Layer 4 Load Balancing**: Operates at the Transport layer (TCP/UDP). It routes traffic based on network details like IP addresses and ports, without inspecting the packet content. It is extremely fast.
* **Layer 7 Load Balancing**: Operates at the Application layer. It routes traffic based on request details (e.g., HTTP headers, URI paths, cookies). This allows for smart, content-based routing (e.g., routing `/api` requests to a different backend pool than `/static`).

#### 3. What is the difference between TCP and UDP?
* **TCP (Transmission Control Protocol)**: A connection-oriented protocol. It guarantees the delivery, ordering, and integrity of data packets using a 3-way handshake and acknowledgment packets. It is slower due to connection management overhead.
* **UDP (User Datagram Protocol)**: A connectionless protocol. It sends packets without verifying if the receiver is ready or if the packet was delivered. It has minimal overhead, making it fast and suitable for real-time video/audio streaming and DNS queries.

#### 4. How does the TCP 3-way handshake work?
1. **SYN**: The client sends a synchronization packet (`SYN`) to the server to initiate a connection.
2. **SYN-ACK**: The server responds with a synchronization-acknowledgment packet (`SYN-ACK`) to confirm receipt and consent to connect.
3. **ACK**: The client sends an acknowledgment packet (`ACK`) back to the server, establishing the connection.

#### 5. What is the TCP 4-way handshake for connection termination?
1. The client sends a `FIN` packet to the server to close the connection.
2. The server responds with an `ACK` to confirm the request.
3. The server, once it finishes processing any pending data, sends its own `FIN` packet to the client.
4. The client responds with an `ACK` to confirm, and the connection is closed.

#### 6. What is DNS and which port does it use?
The Domain Name System (DNS) maps human-readable domain names (like `google.com`) to IP addresses. It primarily uses port **53** over **UDP** for queries, and **TCP** for large queries or zone transfers.

#### 7. Explain the difference between a DNS A Record and a CNAME Record.
* **A Record (Address Record)**: Maps a hostname directly to an IPv4 address (e.g., `app.example.com -> 192.0.2.1`).
* **CNAME Record (Canonical Name Record)**: Maps a hostname to another hostname (an alias) rather than an IP address (e.g., `www.example.com -> example.com`).

#### 8. What is a DNS TXT Record and what are common use cases in DevOps?
A TXT record allows domain administrators to store arbitrary text in DNS. Common use cases include domain ownership verification (e.g., by Google or GitHub) and email security configurations like SPF (Sender Policy Framework), DKIM, and DMARC.

#### 9. What is a Reverse Proxy and how does Nginx act as one?
A reverse proxy sits in front of backend web servers, receiving client requests and routing them to the appropriate backend. Nginx acts as a reverse proxy by receiving public HTTP requests and forwarding them to internal application servers (e.g., Node.js, Python), shielding them from direct internet exposure.

#### 10. Explain the difference between HTTP and HTTPS.
* **HTTP (Hypertext Transfer Protocol)**: Unencrypted, plain-text communication. Data sent over the network is vulnerable to interception. It uses port 80.
* **HTTPS**: Encrypted HTTP communication. It uses SSL/TLS certificates to encrypt data between the client and server. It uses port 443.

#### 11. What is an SSL/TLS Handshake?
A series of steps where a client and server establish a secure, encrypted connection. They:
1. Agree on the TLS version and cipher suites to use.
2. Verify the server's identity using its SSL certificate.
3. Generate symmetric session keys for encrypting data.

#### 12. What is SSH and what port does it default to?
Secure Shell (SSH) is a cryptographic network protocol used for secure remote command execution and system administration over unsecured networks. It defaults to port **22**.

#### 13. What is CIDR notation?
Classless Inter-Domain Routing (CIDR) is a method for allocating IP addresses and routing IP packets. It appends a slash followed by the prefix length (e.g., `/24`) to an IP address to specify the network mask size.

#### 14. How many IP addresses are available in a `/24` subnet?
A `/24` subnet has 256 total IP addresses (`2^(32-24) = 2^8 = 256`).

#### 15. In a standard cloud network subnet, why are some IP addresses reserved?
Cloud providers (like AWS) reserve the first 4 IP addresses and the last IP address of any subnet for routing, DNS, DHCP, and broadcast purposes. For example, in a `/24` subnet, only 251 IPs are assignable to resources.

#### 16. What is a NAT Gateway and why is it used?
A Network Address Translation (NAT) Gateway allows instances in a private subnet (with no public IP) to connect to the internet (e.g., for system updates), while preventing the public internet from initiating direct connections to those private instances.

#### 17. Explain the difference between a Stateful and a Stateless Firewall.
* **Stateful Firewall**: Keeps track of active connections. If an outbound connection is initiated, the firewall automatically permits the corresponding inbound response traffic.
* **Stateless Firewall**: Evaluates each packet individually based on rule sets. It has no memory of connection context. If you allow outbound traffic, you must explicitly write a rule to allow the inbound return traffic.

#### 18. What is ARP (Address Resolution Protocol)?
ARP maps an Internet Protocol (IP) address to a physical machine hardware address (MAC address) on a local area network.

#### 19. What is DHCP (Dynamic Host Configuration Protocol)?
DHCP is a network protocol that automatically assigns IP addresses, subnet masks, default gateways, and DNS settings to devices on a network.

#### 20. What is MTU (Maximum Transmission Unit)?
MTU is the largest packet or frame size (in bytes) that can be sent over a network interface. The standard Ethernet MTU is **1500 bytes**.

#### 21. What is a Loopback Address?
A special IP address used by a host to send network traffic to itself (typically `127.0.0.1` for IPv4, and `::1` for IPv6).

#### 22. What are the private IP ranges defined by RFC 1918?
- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`

#### 23. What is the difference between a public IP and a private IP?
* **Public IP**: Globally unique and routable on the public internet.
* **Private IP**: Non-routable on the internet, reserved for internal networks (RFC 1918).

#### 24. What is a default gateway?
The node/router on a network that serves as an access point to another network or the internet when no other route matches a packet's destination IP address.

#### 25. Explain the difference between Latency and Bandwidth.
* **Latency**: The time it takes for a data packet to travel from source to destination (measured in milliseconds).
* **Bandwidth**: The maximum rate of data transfer across a network path (measured in bits per second, e.g., Mbps).

---

## 🛠️ Section 2: Diagnostics & Troubleshooting (26–50+)

#### 26. How do you find which process is listening on port 80?
Run `sudo ss -tulpn | grep :80` or `sudo netstat -tulpn | grep :80`.

#### 27. What is `tcpdump` and how would you capture packets on port 443 of interface eth0?
`tcpdump` is a command-line packet analyzer.
```bash
sudo tcpdump -i eth0 port 443
```

#### 28. How does `ping` work, and what protocol does it use?
`ping` sends ICMP Echo Request packets to a target host and listens for Echo Response packets. It uses the Internet Control Message Protocol (ICMP).

#### 29. What does the command `traceroute` do?
It tracks the path packets take to reach a host by sending packets with increasing Time-To-Live (TTL) values. Each hop router decreases the TTL, and when it reaches 0, the router returns an ICMP Time Exceeded message, revealing its IP.

#### 30. What does the HTTP status code `502 Bad Gateway` mean?
It indicates that a proxy server (like Nginx) received an invalid response or was unable to connect to the upstream application server (like Node.js or Gunicorn).

#### 31. Explain the difference between `502 Bad Gateway` and `504 Gateway Timeout`.
* **502 Bad Gateway**: Nginx reached the backend, but the backend returned an error or immediately closed the connection.
* **504 Gateway Timeout**: Nginx did not receive a response from the backend server within the configured timeout window.

#### 32. What is a CNAME flattening or DNS ALIAS record?
A feature supported by DNS providers that resolves a CNAME record at the root level of a domain (e.g., pointing `example.com` to a load balancer hostname), which is normally forbidden by standard DNS specifications.

#### 33. How does SSL termination work at the Load Balancer level?
The Load Balancer decrypts the incoming HTTPS traffic from the client, handles the SSL handshake, and then passes the decrypted HTTP traffic back to the backend servers over the internal secure network. This offloads the CPU overhead of decryption from the backend servers.

#### 34. What is Keep-Alive in HTTP?
A configuration that allows the same TCP connection to be reused for multiple HTTP requests/responses, rather than opening a new TCP connection for every resource, reducing latency.

#### 35. Explain the difference between symmetric and asymmetric encryption.
* **Symmetric Encryption**: Uses the same key for both encrypting and decrypting data. It is fast and used for bulk data transfer.
* **Asymmetric Encryption**: Uses a public key to encrypt and a private key to decrypt. It is slower and used for key exchanges and authentication.

#### 36. What is DNS caching and where does it happen?
The temporary storage of DNS query results to speed up future lookups. It occurs at multiple levels: browser cache, operating system cache, local network router, and ISP recursive resolvers.

#### 37. What is TTL in the context of DNS?
Time To Live (TTL) is a setting in DNS records that determines how many seconds a resolver should cache the record before querying the authoritative nameserver again for updates.

#### 38. How do you test if DNS resolution is working from a terminal?
Run `dig google.com` or `nslookup google.com`.

#### 39. What is a subnet mask?
A 32-bit number that masks an IP address, dividing the address into the network address and host address parts.

#### 40. Explain the role of the default route `0.0.0.0/0`.
It represents all IPv4 addresses. In routing tables, it matches any packet destinations that do not have a more specific route entry, directing them to the gateway router.

#### 41. What is port scanning?
The practice of sending requests to a range of server ports to discover which services are active and listening. `nmap` is a common tool for this.

#### 42. Explain what a SOCKS5 proxy is.
A proxy protocol that routes arbitrary TCP/UDP traffic through a proxy server, supporting authentication and resolving hostnames on the proxy side to preserve client anonymity.

#### 43. What is SSH Local Port Forwarding (`-L`)?
A mechanism that routes traffic from a port on your local machine, through a secure SSH tunnel, to a specific port on a remote server.

#### 44. What is SSH Remote Port Forwarding (`-R`)?
A mechanism that routes traffic from a port on a remote server, through a secure SSH tunnel, to a port on your local machine. It is useful for exposing a local service to the internet.

#### 45. What is the difference between `curl -I` and `curl -i`?
* `curl -I` issues a HEAD request, fetching only the response headers.
* `curl -i` issues a GET request, displaying both the response headers and the body content.

#### 46. What does the file `/etc/resolv.conf` do?
It configures the DNS IP addresses (nameservers) that the operating system queries to resolve domain names.

#### 47. What does the file `/etc/nsswitch.conf` do?
It configures the order of lookup services the system queries to resolve hosts, users, and groups (e.g., checking `/etc/hosts` before querying DNS nameservers).

#### 48. What is routing loop?
A network anomaly where packets are routed in a circular path between routers indefinitely, eventually dropping when the packet's TTL hits 0.

#### 50. How do you check the active routing table in Linux?
Run `ip route` or `route -n`.
