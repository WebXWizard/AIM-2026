# Module 2: Networking - 02: Nginx, SSL & VPC

This module covers Nginx reverse proxies, SSL/TLS cryptographic handshakes, AWS VPC isolation layers, and cross-VPC communication.

---

## STEP 1: THEORY

### 1. What are Nginx, SSL, and VPC?
- **Nginx**: A high-performance web server, load balancer, and reverse proxy designed to handle massive volumes of concurrent connections.
- **SSL/TLS**: Cryptographic protocols that secure communications over computer networks (converting HTTP to HTTPS).
- **VPC (Virtual Private Cloud)**: An isolated private network space in AWS where you launch your server instances.
- **VPC Peering**: A networking connection that allows you to route traffic between two VPCs privately using private IP addresses.

### 2. Why Were They Created?
- Before Nginx, web servers like Apache spawned a separate thread for every connection, crashing under heavy traffic. Nginx uses an event-driven architecture to handle thousands of connections with minimal memory.
- Before SSL/TLS, all web traffic was transmitted in plaintext. Attackers could sniff network traffic to steal passwords and financial transactions.

### 3. What Problem Do They Solve?
- Nginx acts as a reverse proxy, shielding backend application servers from direct internet exposure, offloading SSL decryption, and balancing traffic across multiple instances.
- AWS VPC separates your servers from the public internet, preventing unauthorized access by default.

### 4. Real-World Example
When you access online banking (e.g. Chase or PayPal), Nginx terminates the SSL connection at the edge, routes the request through a secure VPC subnet to the backend API, and saves database transactions securely.

### 5. Interview Explanation
> *"Nginx acts as a reverse proxy by receiving external requests and forwarding them to internal servers. It handles SSL termination at the perimeter. Within cloud environments, our applications are secured inside a Virtual Private Cloud (VPC) separated into public and private subnets, controlled by security groups and route tables."*

---

## STEP 2: ARCHITECTURE

Here is the flow of HTTPS request handling via Nginx reverse proxy inside an AWS VPC:

```text
 [ Public Client ]
        │
        │ (1. Request over HTTPS port 443)
        ▼
   +-------------------------------------------------------------+
   | AWS VPC (Public Subnet)                                     |
   |                                                             |
   |  +-------------------------------------------------------+  |
   |  |                     Nginx Server                      |  |
   |  |                                                       |  |
   |  |  * Decrypts SSL/TLS traffic                           |  |
   |  |  * Routes requests based on path                      |  |
   |  +---------------------------┬---------------------------+  |
   +------------------------------│------------------------------+
                                  │
                                  │ (2. Proxy pass over HTTP port 5000)
                                  ▼
   +-------------------------------------------------------------+
   | AWS VPC (Private Subnet)                                    |
   |                                                             |
   |  +------------------------+     +------------------------+  |
   |  |   Backend Container 1  |     |   Backend Container 2  |  |
   |  |      (Node API)        |     |      (Node API)        |  |
   |  +------------------------+     +------------------------+  |
   +-------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Configure Nginx Reverse Proxy with SSL

#### Install Nginx:
```bash
sudo apt update && sudo apt install nginx -y
```

#### Generate a Self-Signed SSL Certificate:
```bash
sudo mkdir -p /etc/nginx/ssl
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/nginx/ssl/nginx.key \
  -out /etc/nginx/ssl/nginx.crt \
  -subj "/CN=localhost"
```
* **openssl req**: OpenSSL key and certificate generation tool.
* **-x509**: Output a self-signed certificate structure.
* **-days 365**: Certificate validity period.
* **-keyout / -out**: Output paths for private key and public certificate.

#### Create Nginx Server Configuration:
Write configuration to `/etc/nginx/sites-available/myapp` (requires `sudo`):
```nginx
server {
    listen 80;
    server_name localhost;
    return 301 https://$host$request_uri; # Redirect HTTP to HTTPS
}

server {
    listen 443 ssl;
    server_name localhost;

    ssl_certificate /etc/nginx/ssl/nginx.crt;
    ssl_certificate_key /etc/nginx/ssl/nginx.key;

    location / {
        proxy_pass http://127.0.0.1:5000; # Forward traffic to backend API
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### Activate Configuration and restart:
```bash
sudo ln -sf /etc/nginx/sites-available/myapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```
* **nginx -t**: Validate configuration file syntax and paths for errors.
* **systemctl restart nginx**: Apply configuration changes by restarting the service.

---

## STEP 4: DEEP DIVE

### 1. SSL/TLS Handshake Mechanics
1. **Client Hello**: Browser sends supported cipher suites and SSL versions.
2. **Server Hello**: Server responds with the chosen cipher suite and sends its SSL Certificate.
3. **Authentication**: Browser validates the server's certificate against trusted root Authorities.
4. **Key Exchange**: Browser generates a session key, encrypts it with the server's public key, and sends it back.
5. **Session Key**: Both decrypt and establish symmetric encryption for all following communication.

### 2. VPC Security Layers: SG vs. NACL
- **Security Group (SG)**: Stateful firewall applied at the **Instance** level. You specify only allow rules. Returns are allowed automatically.
- **Network Access Control List (NACL)**: Stateless firewall applied at the **Subnet** level. You must specify explicit inbound and outbound allow/deny rules.

---

## STEP 5: TROUBLESHOOTING

### 1. Nginx 502 Bad Gateway
- **Error**: `502 Bad Gateway` printed in the browser.
- **Cause**: Nginx is running and listening, but it cannot communicate with the backend application server (e.g. Node API is stopped).
- **Fix**: Check backend service status using `systemctl status backend` or `docker ps`. Verify target port in `proxy_pass` configuration.

### 2. SSL Handshake Failure
- **Error**: `SSL routines:ssl3_read_bytes:sslv3 alert handshake failure`
- **Cause**: Client and Nginx have no common matching cryptographic cipher suites.
- **Fix**: Open `/etc/nginx/nginx.conf` and update `ssl_protocols` to include TLSv1.2 and TLSv1.3.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between a forward proxy and a reverse proxy?
  - **A**: A forward proxy sits in front of clients (e.g., VPN) to shield user identities. A reverse proxy sits in front of servers to distribute load and handle routing.
- **Q**: What HTTP status code represents a resource redirect?
  - **A**: `301` (Moved Permanently) or `302` (Found/Temporary).

### 2. Intermediate Questions
- **Q**: What does the `proxy_set_header Host $host` directive accomplish in Nginx?
  - **A**: It preserves the original HTTP header host request sent by the client and forwards it to the backend server, maintaining URL host matching.
- **Q**: What is the difference between a stateful and stateless firewall?
  - **A**: Stateful firewalls (Security Groups) track connection states and automatically allow response traffic back. Stateless firewalls (NACLs) treat requests and responses as separate events, requiring explicit inbound and outbound rules.

### 3. Advanced Questions
- **Q**: Explain the connection pooling mechanism in Nginx using upstream keepalive.
  - **A**: It keeps a cache of TCP connections open to upstream servers. Rather than closing and reopening sockets for every new request, Nginx reuses cached connections, reducing latency.
- **Q**: How would you resolve IP address range overlapping during a VPC Peering setup?
  - **A**: You cannot peer VPCs with overlapping CIDR blocks. You must recreate one of the VPCs with non-overlapping IP blocks, or use a transit gateway with private NAT setups.

### 4. Scenario-Based Questions
- **Q**: *"We have Nginx proxying to an API backend. Users are complaining about getting 504 Gateway Timeout during massive file uploads. How do you resolve this?"*
  - **A**: Increase timeout settings in Nginx configuration: `client_max_body_size 50M;` and `proxy_read_timeout 300s;`. Also, check backend upload timeout configurations.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Uber (Custom Routing and SSL Offloading)
Uber terminates SSL/TLS requests at Nginx edge load balancers, then routes the unencrypted HTTP traffic internally over private VPC fiber networks to maximize microservice response times.

---

## STEP 8: PROJECT

Let's write an automated Nginx configuration validator script:

```bash
#!/bin/bash
# check_nginx.sh - Validate Nginx configurations and reload

echo "=== VALIDATING CONFIGS ==="
if sudo nginx -t; then
    echo "Configuration valid! Reloading Nginx service..."
    sudo systemctl reload nginx
else
    echo "CRITICAL: Configuration error! Reload aborted."
    exit 1
fi
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Add a redirect block inside Nginx to route `/old-path` to `/new-path`.
2. Generate an Nginx configuration that balances traffic across two local ports (5001 and 5002).
3. Find the default path to Nginx logs in your operating system.
4. Add a Security Group rule allowing HTTP access on port 80 only.
5. Create a virtual host block config on port 8080.

### Debugging Tasks (5)
1. **Scenario**: Nginx status shows `Failed` with `Address already in use`. *Fix*: Identify the process holding port 80 using `sudo lsof -i :80` and stop it.
2. **Scenario**: You access your website via browser and get `403 Forbidden`. *Fix*: Verify the Nginx document root path permissions (`/var/www/html`) allow access for the `www-data` group.
3. **Scenario**: Changes to `/etc/nginx/nginx.conf` don't take effect. *Fix*: Run `sudo systemctl reload nginx` to reload configs.
4. **Scenario**: You get `Connection Refused` on port 443. *Fix*: Ensure the Nginx listen directive specifies `ssl` (e.g. `listen 443 ssl`).
5. **Scenario**: VPC Peering connection is active, but hosts cannot ping each other. *Fix*: Update the route tables of both VPCs to direct peering CIDR ranges to the peering connection target.

---

## STEP 10: REVISION NOTES

### Core Nginx Commands
- `nginx -t`: Test syntax.
- `sudo systemctl reload nginx`: Apply configuration changes with zero downtime.
- `sudo tail -f /var/log/nginx/error.log`: Check error logs.

### SSL Key Reference
- `.key`: Private key (never share).
- `.crt` / `.pem`: Public certificate (shared with clients).
