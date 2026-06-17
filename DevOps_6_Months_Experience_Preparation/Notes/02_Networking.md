# 🌐 Module 02: Networking Fundamentals

---

## 1. Concept
Networking is the underlying framework of rules and protocols enabling servers, virtual machines, APIs, databases, and client devices to securely communicate with each other over local (LAN/VPC) or public (WAN/Internet) links.

---

## 2. Why Companies Use It
* **Resource Connectivity:** Connects front-end apps to secure databases running in separate networks.
* **Security & Isolation:** Uses subnets, firewalls, and route tables to isolate sensitive resources (like backend APIs) from the internet.
* **High Availability:** Routes client traffic to multiple backing nodes via Load Balancers to prevent single-point failures.
* **Domain Name Services:** Makes web endpoints accessible to users via human-readable URLs instead of IP addresses.

---

## 3. Real-world Examples
* **VPC Subnet Isolation:** Keeping database servers in a **private subnet** with no public IP, allowing connection *only* from backend servers in a **public subnet**.
* **Nginx Reverse Proxy:** Listening on port 80/443, handling SSL certificates, and routing requests to internal app processes running on port 3000.

---

## 4. Port Reference & Diagnostics
### Critical Port Assignments
* **22:** SSH (Secure Shell)
* **80:** HTTP (Web Traffic)
* **443:** HTTPS (Secure Web Traffic)
* **3306:** MySQL Database
* **5432:** PostgreSQL Database
* **6379:** Redis Cache Server
* **8080:** Jenkins automation server

### Network Diagnostic Tools
* `nslookup`: Queries DNS name servers for domain name resolution records.
* `dig`: Detailed DNS querying tool showing query times and response records.
* `curl`: CLI web client to query APIs and trace server headers (`curl -Iv https://site`).
* `ping`: Tests basic host accessibility using the ICMP protocol.
* `nc` (netcat): Probes specific TCP/UDP ports on a target host to check connectivity (`nc -zv host port`).
* `ss -tulpn` / `netstat -tulpn`: Shows active listening ports and the processes associated with them.

---

## 5. Common Interview Questions
### Q1: How does DNS work?
1. **Local Check:** Your system checks browser, OS, and local hosts file cache for the domain name.
2. **Resolver Query:** If missing, it queries your ISP's Recursive Resolver.
3. **Root Server:** If resolver doesn't know, it queries Root Nameservers (`.`).
4. **TLD Server:** Root points the resolver to Top-Level Domain (TLD) servers (e.g. `.com`).
5. **Authoritative Server:** TLD points to the domain's Authoritative Nameserver (e.g., AWS Route 53).
6. **Caching:** Resolver stores the IP and returns it to your browser, which caches it for the TTL (Time to Live) duration.

### Q2: What is the difference between TCP and UDP?
* **TCP (Transmission Control Protocol):** Connection-oriented. It establishes connection using a 3-way handshake, guarantees packet delivery, orders packets, and performs error correction. (Used for: HTTP, SSH, Git).
* **UDP (User Datagram Protocol):** Connectionless. It sends packets immediately without handshakes, ordering, or delivery checks. (Used for: DNS, VoIP, Video streaming).

### Q3: What happens when you type `google.com` in a browser?
1. **DNS Lookup:** Resolves the hostname to an IP address.
2. **TCP Connection:** Performs a 3-way handshake (SYN, SYN-ACK, ACK) to connect on port 443.
3. **SSL/TLS Handshake:** Secure key exchange is negotiated to encrypt traffic.
4. **HTTP Request:** Browser sends `GET / HTTP/1.1`.
5. **Processing:** Web server processes request and returns an HTTP response (status 200, HTML/JS/CSS).
6. **Rendering:** Browser parses HTML and displays the webpage.

### Q4: Explain the SSL/TLS Handshake.
1. **Client Hello:** Browser sends supported TLS versions, cipher suites, and a random string.
2. **Server Hello:** Server replies with selected TLS version, cipher suite, random string, and its SSL Certificate.
3. **Authentication:** Browser verifies the certificate with Trusted Certificate Authorities (CAs).
4. **Pre-Master Secret:** Browser generates a random pre-master secret key, encrypts it with the server's public key (from the certificate), and sends it to the server.
5. **Session Keys:** Both generate the same symmetric session key.
6. **Finished:** Both send encrypted signals verifying secure communication is active.

---

## 6. Scenario-based Questions
### Scenario 1: DNS resolution is not working. What will you check?
1. **Verify local connection:** Run `ping 8.8.8.8` to check if your internet connection is active.
2. **Inspect DNS configurations:** Check the contents of `/etc/resolv.conf`. Ensure the nameservers are valid DNS servers (like `8.8.8.8` or internal DNS).
3. **Test lookup tools:** Run `nslookup target.com` or `dig target.com`.
4. **Check DNS port connectivity:** Probe DNS server port 53 using `nc -zv 8.8.8.8 53`.
5. **Restart local resolution daemons:** On Ubuntu, run `systemctl restart systemd-resolved`.

### Scenario 2: Website opens slowly. How do you troubleshoot?
1. **Browser Performance:** Open browser DevTools, check the Network tab. Identify if the latency is server-side (TTFB - Time to First Byte) or client-side (large bundle size, block rendering).
2. **Server Resources:** SSH into host, check CPU/RAM usage (`top`/`free`).
3. **Network Latency:** Run `traceroute target.com` to see if hops show latency bottlenecks.
4. **Nginx Reverse Proxy logs:** Check proxy time logs: `/var/log/nginx/access.log`.

---

## 7. Troubleshooting Steps
1. **Verify Layer 3 IP connectivity:** Ping the destination IP.
2. **Verify Layer 4 Port connectivity:** Run `nc -zv <IP> <Port>`.
3. **Verify Layer 7 Application response:** Run `curl -Iv http://<IP>:<Port>`.
4. **Verify firewalls:** Check Security Groups or `iptables` / `ufw`.

---

## 8. Hands-on Project: Nginx Reverse Proxy Setup
Set up Nginx to route traffic to an internal app:
1. Install Nginx:
   ```bash
   sudo apt update && sudo apt install -y nginx
   ```
2. Create config `app.conf` in `/etc/nginx/sites-available/app`:
   ```nginx
   server {
       listen 80;
       server_name localhost;

       location / {
           proxy_pass http://127.0.0.1:3000;
           proxy_http_version 1.1;
           proxy_set_header Host $host;
       }
   }
   ```
3. Enable configuration:
   ```bash
   sudo ln -s /etc/nginx/sites-available/app /etc/nginx/sites-enabled/
   sudo nginx -t && sudo systemctl restart nginx
   ```

---

## 9. Resume Points
* "Configured Nginx reverse proxy routing rules and SSL/TLS certifications, securing external application endpoints."
* "Debugged VPC and container connectivity issues using system network diagnostics (netcat, ss, curl, nslookup)."

---

## 10. Common Mistakes
* **Using Ping to test Port connectivity:** Firewalls often block ICMP (ping) traffic but allow HTTP/SSH traffic. Always use `nc` or `telnet` to check port status.
* **Hardcoding IP addresses:** Hardcoding IPs inside configs instead of DNS names or docker service hostnames. This causes service failures if an IP changes.
