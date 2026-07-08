# ⚙️ Phase 7: Nginx Web Server & Proxy (Day 28)

This phase covers Nginx architecture, master/worker process designs, reverse proxying, SSL/TLS configuration, load balancing algorithms, and static asset caching.

---

## 🏗️ Nginx Process Architecture

Nginx uses a **predictable, event-driven, non-blocking** architecture rather than allocating a thread or process for every concurrent connection.

```mermaid
graph TD
    Client1["Client Connection 1"] --> OS["OS Event Loop (epoll / kqueue)"]
    Client2["Client Connection 2"] --> OS
    Client3["Client Connection 3"] --> OS
    
    OS --> Worker1["Worker Process 1 (Single-threaded)"]
    OS --> Worker2["Worker Process 2 (Single-threaded)"]
    
    Master["Master Process (Reads Config, Spawns Workers)"] -.->|Controls| Worker1
    Master -.->|Controls| Worker2
    
    style Master fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style Worker1 fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Worker2 fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
```

* **Master Process**: Reads and validates configurations, manages sockets, and coordinates worker process lifecycles.
* **Worker Processes**: Handle actual connection processing. Each worker runs a single-threaded event loop, multiplexing thousands of concurrent connections using OS event mechanisms (`epoll` on Linux).

---

## 🔀 Reverse Proxying & Load Balancing

Nginx acts as a reverse proxy, receiving public HTTP requests and routing them to upstream servers.

```mermaid
graph LR
    Client["Client Request (Port 80/443)"] --> Nginx["Nginx Reverse Proxy"]
    Nginx -->|Load Balances| Upstream1["API Server 1 (Port 8080)"]
    Nginx -->|Load Balances| Upstream2["API Server 2 (Port 8081)"]
    
    style Nginx fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

### Load Balancing Algorithms
1. **Round Robin (Default)**: Requests are distributed sequentially down the list of upstream servers.
2. **Least Connections (`least_conn`)**: Directs the request to the upstream server with the fewest active connections.
3. **IP Hash (`ip_hash`)**: Computes a hash key from the client's IP address to map it to a specific upstream server. Useful for maintaining session persistence (sticky sessions).

---

## 🔒 SSL/TLS Termination

SSL termination offloads the CPU-intensive encryption/decryption handshake from backend applications.

### Configuration Template

```nginx
server {
    listen 443 ssl http2;
    server_name api.example.com;

    ssl_certificate     /etc/ssl/certs/api_example.crt;
    ssl_certificate_key /etc/ssl/certs/api_example.key;

    # Secure SSL Protocols and Ciphers (Mozilla Intermediate compatibility)
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers   ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256;

    location / {
        proxy_pass http://my_backend_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 🐞 Troubleshooting Guide

### 1. "502 Bad Gateway" Response
**Symptom**: Nginx returns a 502 page to client requests.
```bash
# 1. Read Nginx error logs to identify the root cause
sudo tail -n 50 /var/log/nginx/error.log

# Common log entry: "connect() to 127.0.0.1:8080 failed (111: Connection refused)"
# Reason: The backend service (e.g. Node.js on port 8080) is stopped or crashed.
# Fix: Restart the backend service.
```

### 2. "413 Request Entity Too Large"
**Symptom**: File uploads return a 413 error.
```nginx
# Fix: By default, Nginx limits request body size to 1MB.
# Increase limit in the server or location block of nginx.conf:
client_max_body_size 50M;
```

### 3. Syntax Configuration Failures
**Symptom**: Nginx fails to reload or restart.
```bash
# Always test the configuration syntax before restarting the daemon:
sudo nginx -t
```
