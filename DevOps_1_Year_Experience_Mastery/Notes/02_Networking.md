# 🌐 Module 02: Networking (1-Year Mastery)

---

## 1. Concept Explanation
Networking coordinates communication between containers, databases, virtual private clouds (VPCs), and external client devices. It manages routing paths, DNS name resolution, security firewalls, and encryption protocols.

---

## 2. Architecture
The networking flow maps user connections through routers, DNS lookups, firewalls, and load balancers:

```
[User Browser]
      |
      v Resolves DNS
 [DNS Server] (Port 53)
      |
      v Connects over HTTPS (Port 443)
[Load Balancer] (Layer 7 routing rules)
      |
      +---------------------+---------------------+
      | Private Subnet      | Private Subnet      |
      v                     v                     v
[App Node 1]          [App Node 2]          [Database Node] (Port 5432 - Blocked)
```

### Layer 4 vs Layer 7 Load Balancing
* **Layer 4 Load Balancer (Transport Layer):** Routes traffic based on IP protocol and ports (TCP/UDP). It does not inspect package headers or payload data. Fast, but lacks intelligent routing.
* **Layer 7 Load Balancer (Application Layer):** Routes traffic based on application data (HTTP path, URL, cookies, headers). Can handle SSL termination, redirect rules, and host header routing.

---

## 3. Hands-on Practical
### Diagnostic Probing Commands
```bash
nslookup api.company.com     # Resolve domain IP address
dig MX google.com            # Retrieve mail exchange DNS records
nc -zv 10.0.1.50 5432        # Probe if Postgres port is reachable
curl -Iv https://github.com  # Verbose trace of TLS and HTTP headers
sudo ss -tulpn               # List active listening ports on host
```

---

## 4. Production Scenario
### Incident: "Website page loads slowly. Checking reveals TTFB (Time to First Byte) is very high."
* **Investigation:**
  1. Inspect network routing latency using `traceroute <server-ip>`.
  2. Verify database query performance. Slow database lookups can block application threads, delaying server responses.
  3. Verify proxy timeouts. Check `/var/log/nginx/access.log` to audit request durations (`$request_time` vs `$upstream_response_time`).

---

## 5. Interview Preparation
### Q1: Explain the steps in an SSL/TLS Handshake.
1. Client Hello (supported ciphers, TLS version).
2. Server Hello (selected cipher, server certificate).
3. Client verifies certificate with CA.
4. Client encrypts a random pre-master secret key using the server's public key and sends it.
5. Both generate symmetric session keys.
6. Handshake complete; data is encrypted using the session keys.

### Q2: What is CIDR?
* CIDR (Classless Inter-Domain Routing) defines IP address allocations and routing ranges using subnet mask notations (e.g. `10.0.0.0/16` provides 65,536 IPs; `/24` provides 256 IPs).

---

## 6. Resume Preparation
* **Resume Point:** "Designed secure VPC network topologies utilizing public and private subnets, NAT Gateways, and CIDR blocks to enforce resource isolation."
* **Project Idea:** Bash script tracing external IP addresses to geo-locations to detect anomalous access patterns.

---

## 7. Common Mistakes
* **Using ping for port checks:** Ping uses ICMP, which is often blocked by default in enterprise firewalls. Always test port connectivity using `nc` or `telnet`.
* **Binding app to localhost inside Docker:** Binding to `127.0.0.1` inside a container blocks external network access. Always bind to `0.0.0.0`.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Track network throughput, packet drops, and active connections.
* **Security:** Use HTTPS (port 443) exclusively. Disable legacy, insecure protocols (TLS 1.0, 1.1).
* **Scalability & HA:** Deploy load balancers across multiple Availability Zones to prevent single-point network failures.

---

## 9. Mini Project: Nginx Reverse Proxy with SSL Mock
Set up an Nginx configuration routing traffic to a backend app:
`/etc/nginx/sites-available/app`
```nginx
server {
    listen 80;
    server_name myapp.internal;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name myapp.internal;

    ssl_certificate /etc/ssl/certs/app.crt;
    ssl_certificate_key /etc/ssl/private/app.key;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

---

## 10. Cheat Sheet
* `22`: SSH, `80`: HTTP, `443`: HTTPS, `3306`: MySQL, `5432`: Postgres, `6379`: Redis, `8080`: Jenkins.
* `curl -Iv <URL>`: Check SSL certificate expiry dates and trace TLS versions.
* `nc -zv <host> <port>`: Check if target port is open.
