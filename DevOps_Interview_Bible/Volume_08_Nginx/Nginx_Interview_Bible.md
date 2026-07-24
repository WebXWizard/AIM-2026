# 📘 DevOps Interview Bible - Volume 8: Nginx (60 Questions)

> **Domain:** Nginx Architecture, Reverse Proxy, Load Balancing, Performance Tuning & Troubleshooting  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** 60 Questions, Configuration Snippets, Architecture Diagrams & Scenarios

---

## 📑 Table of Contents
- [Section 1: Nginx Architecture & Process Model (Q1 - Q10)](#section-1-nginx-architecture--process-model-q1---q10)
- [Section 2: Core Configuration Syntax & Directives (Q11 - Q25)](#section-2-core-configuration-syntax--directives-q11---q25)
- [Section 3: Reverse Proxy & Load Balancing (Q26 - Q38)](#section-3-reverse-proxy--load-balancing-q26---q38)
- [Section 4: SSL/TLS, Security & Header Hardening (Q39 - Q48)](#section-4-ssltls-security--header-hardening-q39---q48)
- [Section 5: Performance Tuning & Troubleshooting Scenarios (Q49 - Q60)](#section-5-performance-tuning--troubleshooting-scenarios-q49---q60)

---

## Section 1: Nginx Architecture & Process Model (Q1 - Q10)

### Q1: What is Nginx and why is it preferred over Apache HTTP Server?
**Answer:**
Nginx is a high-performance HTTP web server, reverse proxy, load balancer, and HTTP cache.

* **Nginx Architecture (Event-Driven):** Uses an asynchronous, non-blocking, event-driven master-worker architecture. Handles **10,000+ concurrent connections (C10K problem)** with minimal memory footprint (~2.5MB per 10k connections).
* **Apache Architecture (Process/Thread per Connection):** Spawns dedicated process/thread per request, resulting in high RAM consumption and context-switching overhead under heavy traffic.

---

### Q2: Explain the Nginx Master and Worker Process Model.
**Answer:**

```text
[ Master Process (root) ] ---> Reads Config, Binds Ports, Manages Workers
        |
        +---> [ Worker Process 1 (www-data) ] ---> Handles Connections (epoll)
        +---> [ Worker Process 2 (www-data) ] ---> Handles Connections (epoll)
        +---> [ Worker Process 3 (www-data) ] ---> Handles Connections (epoll)
```

* **Master Process:** Runs as `root`. Reads `/etc/nginx/nginx.conf`, validates syntax, binds network ports, and spawns/manages worker processes.
* **Worker Process:** Runs as unprivileged user (`www-data` or `nginx`). Processes incoming client connections using non-blocking I/O multiplexing (`epoll` on Linux).

---

### Q3: How do you set the optimal number of Worker Processes in `nginx.conf`?
**Answer:**
Set `worker_processes auto;`.
This automatically spawns 1 worker process per physical CPU core available on the server.

---

### Q4: What is `worker_connections` and how do you calculate max concurrent client connections?
**Answer:**
`worker_connections` defines the maximum number of simultaneous connections a single worker process can handle.

$$\text{Max Clients} = \text{worker\_processes} \times \text{worker\_connections}$$

*Example:* `worker_processes 4;` and `worker_connections 1024;` $\rightarrow 4 \times 1024 = 4,096$ concurrent connections.

---

### Q5: What is `epoll` in Nginx on Linux?
**Answer:**
`epoll` is the high-performance Linux kernel I/O event notification facility. It allows Nginx to monitor thousands of network sockets efficiently without polling every socket continuously.

---

### Q6: How does Nginx reload configuration without dropping active connections (`nginx -s reload`)?
**Answer:**
1. Master process validates syntax of new configuration.
2. Master process starts **new worker processes** with new configuration.
3. Master process signals **old worker processes** to stop accepting *new* connections and gracefully shut down after finishing active inflight requests.
4. Result: Zero downtime reload!

---

### Q7: Where are default Nginx configuration files located on Linux?
**Answer:**
* `/etc/nginx/nginx.conf`: Master configuration file.
* `/etc/nginx/conf.d/*.conf` or `/etc/nginx/sites-available/`: Virtual host server blocks.
* `/var/log/nginx/access.log`: HTTP access log.
* `/var/log/nginx/error.log`: Error log.

---

### Q8: What is Nginx Plus vs Open-Source Nginx?
**Answer:**
* **Open-Source Nginx:** Free version containing core web server, load balancer, and reverse proxy.
* **Nginx Plus:** Paid enterprise version adding active health checks, dynamic reconfiguration API, session persistence, and real-time monitoring dashboard.

---

### Q9: What is OpenResty?
**Answer:**
A full-fledged web platform that integrates Nginx core with **LuaJIT** (Lua programming language), allowing developers to write ultra-fast custom script logic directly inside Nginx.

---

### Q10: How do you test Nginx configuration file syntax for errors?
**Answer:**
```bash
sudo nginx -t
```

---

## Section 2: Core Configuration Syntax & Directives (Q11 - Q25)

### Q11: Explain the structure of `nginx.conf` (Context blocks).
**Answer:**

```nginx
# Main Context (Global settings)
user www-data;
worker_processes auto;

events {
    # Events Context (Connection settings)
    worker_connections 1024;
}

http {
    # HTTP Context (Web server settings)
    include /etc/nginx/mime.types;

    server {
        # Server Context (Virtual Host)
        listen 80;
        server_name example.com;

        location / {
            # Location Context (URI matching)
            root /var/www/html;
            index index.html;
        }
    }
}
```

---

### Q12: How does Location Matching Priority work in Nginx?
**Answer:**
Nginx matches location blocks in strict priority order (highest to lowest):

| Modifier | Syntax | Matching Type | Priority |
| :---: | :--- | :--- | :---: |
| **`=`** | `location = /exact` | **Exact String Match** | **1 (Highest)** |
| **`^~`** | `location ^~ /images/` | Preferential Prefix Match (No Regex) | 2 |
| **`~`** | `location ~ \.php$` | Case-Sensitive Regular Expression | 3 |
| **`~*`**| `location ~* \.(jpg\|png)$` | Case-Insensitive Regular Expression | 3 |
| None | `location /docs/` | Standard Prefix Match | 4 (Lowest) |

---

### Q13: What is the difference between `root` and `alias` directives in location blocks?
**Answer:**
* **`root`:** Appends the full request URI to the root path.
  ```nginx
  location /static/ {
      root /var/www/app;
  }
  # Request to '/static/logo.png' looks for file at: /var/www/app/static/logo.png
  ```
* **`alias`:** Replaces the location matching path with the alias path.
  ```nginx
  location /static/ {
      alias /var/www/app/media/;
  }
  # Request to '/static/logo.png' looks for file at: /var/www/app/media/logo.png
  ```

---

### Q14: What is `try_files` directive and why is it essential for Single Page Apps (React/Vue)?
**Answer:**
`try_files` checks for the existence of files in order. If none exist, it falls back to a default URI or script.

```nginx
location / {
    root /var/www/react-app;
    index index.html;
    try_files $uri $uri/ /index.html;
}
```
*Why:* For Client-Side Routers (React/Vue/Angular), requesting `/dashboard` has no physical file on disk. `try_files` routes the request back to `/index.html` so React Router can render the view.

---

### Q15: How do you configure a 301 Permanent Redirect from HTTP to HTTPS?
**Answer:**
```nginx
server {
    listen 80;
    server_name example.com www.example.com;
    return 301 https://$host$request_uri;
}
```

---

### Q16: How do you configure a redirect from `www.example.com` to non-www `example.com`?
**Answer:**
```nginx
server {
    listen 443 ssl;
    server_name www.example.com;
    # SSL cert settings...
    return 301 https://example.com$request_uri;
}
```

---

### Q17: What is `index` directive?
**Answer:**
Specifies the default index file(s) to serve when a client requests a directory URI (e.g. `index index.html index.htm;`).

---

### Q18: What is `autoindex on;`?
**Answer:**
Enables directory listing browsing for users (similar to directory tree view). Should be turned OFF (`autoindex off;`) in production for security!

---

### Q19: What is `internal` directive in location block?
**Answer:**
Restricts a location block so it can ONLY be accessed internally by Nginx redirects (like `error_page` or `X-Accel-Redirect`), blocking direct external client HTTP requests.

---

### Q20: How do you create custom error pages in Nginx?
**Answer:**
```nginx
error_page 404 /custom_404.html;
location = /custom_404.html {
    root /usr/share/nginx/html;
    internal;
}
```

---

### Q21: What is `$request_uri` vs `$uri` in Nginx variables?
**Answer:**
* `$request_uri`: The original full un-modified request URI sent by browser, including query parameters (e.g. `/search?q=nginx`).
* `$uri`: The normalized URI path without query parameters (e.g. `/search`).

---

### Q22: How do you set custom response headers in Nginx?
**Answer:**
```nginx
add_header X-Frame-Options "SAMEORIGIN";
add_header X-Content-Type-Options "nosniff";
```

---

### Q23: What is `client_max_body_size` and what default error happens if it is too small?
**Answer:**
Defines maximum allowed size of client request body (file uploads).
* Default is **1M**.
* If a user uploads a 5MB file, Nginx returns **`413 Request Entity Too Large`**.
```nginx
client_max_body_size 50M;
```

---

### Q24: What is `include` directive?
**Answer:**
Imports external configuration snippet files into the current block (e.g. `include /etc/nginx/conf.d/*.conf;`).

---

### Q25: How do you deny access to hidden files (e.g., `.git`, `.env`)?
**Answer:**
```nginx
location ~ /\. {
    deny all;
    access_log off;
    log_not_found off;
}
```

---

## Section 3: Reverse Proxy & Load Balancing (Q26 - Q38)

### Q26: What is a Reverse Proxy in Nginx and what directive is used?
**Answer:**
A reverse proxy receives client HTTP requests and forwards them to one or more backend application servers (Node.js, Python, Java, Go).
* Directive used: **`proxy_pass`**.

```nginx
location /api/ {
    proxy_pass http://127.0.0.1:5000/;
}
```

---

### Q27: Why MUST you pass `Host` and `X-Forwarded-For` headers in `proxy_pass`?
**Answer:**
By default, Nginx overrides headers when proxying. You must pass original client headers so backend apps know the real client IP and domain.

```nginx
location / {
    proxy_pass http://backend_app;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

---

### Q28: How do you configure Load Balancing using `upstream` block?
**Answer:**

```nginx
upstream backend_servers {
    server 10.0.1.10:8080 weight=3;
    server 10.0.1.11:8080 weight=1;
    server 10.0.1.12:8080 backup;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend_servers;
    }
}
```

---

### Q29: Explain Nginx Load Balancing Algorithms.
**Answer:**
1. **Round Robin (Default):** Requests distributed sequentially across servers.
2. **Weighted Round Robin:** Server with `weight=3` gets 3x more traffic than `weight=1`.
3. **Least Connections (`least_conn;`):** Routes to server with fewest active connections.
4. **IP Hash (`ip_hash;`):** Hashes client IP to ensure sticky user session to same backend server.
5. **Generic Hash (`hash $request_uri consistent;`):** Hashes arbitrary variable (e.g. URI or Cookie).

---

### Q30: How do you mark a server as `down` or `backup` in an upstream block?
**Answer:**
* `down`: Marks server permanently offline.
* `backup`: Server receives traffic ONLY when all primary servers fail.

---

### Q31: What is Passive Health Checks (`max_fails` and `fail_timeout`) in Nginx Open-Source?
**Answer:**
```nginx
upstream api_cluster {
    server 10.0.1.10:5000 max_fails=3 fail_timeout=30s;
    server 10.0.1.11:5000 max_fails=3 fail_timeout=30s;
}
```
*Meaning:* If a server fails 3 connection attempts within 30 seconds, Nginx marks it dead and stops routing traffic to it for the next 30 seconds.

---

### Q32: What is `proxy_next_upstream` directive?
**Answer:**
Specifies under what conditions (e.g. `error`, `timeout`, `http_502`) Nginx should instantly retry forwarding a failed request to the next upstream server.

---

### Q33: How do you enable WebSocket Proxying in Nginx?
**Answer:**
WebSockets require explicit HTTP Connection Upgrade headers:

```nginx
location /ws/ {
    proxy_pass http://websocket_backend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "Upgrade";
    proxy_read_timeout 86400; # Prevent idle timeout
}
```

---

### Q34: What is Nginx FastCGI Proxying (`fastcgi_pass`)?
**Answer:**
Used to communicate with dynamic application runtimes executing FastCGI protocol (e.g. PHP-FPM for WordPress).

---

### Q35: How do you configure Micro-Caching / HTTP Caching in Nginx?
**Answer:**
```nginx
# In http context:
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=my_cache:10m max_size=1g inactive=60m;

# In location context:
location / {
    proxy_cache my_cache;
    proxy_cache_valid 200 302 10m;
    proxy_cache_valid 404 1m;
    add_header X-Cache-Status $upstream_cache_status;
    proxy_pass http://backend_app;
}
```

---

### Q36: What does `X-Cache-Status` header output values mean?
**Answer:**
* `HIT`: Response served directly from Nginx RAM/Disk cache (Ultra-fast).
* `MISS`: Not in cache; fetched from backend and saved to cache.
* `BYPASS`: Cache explicitly bypassed by client headers.
* `EXPIRED`: Cached item expired; re-fetched from backend.

---

### Q37: What is `proxy_buffering` on vs off?
**Answer:**
* `proxy_buffering on;` (Default): Nginx reads entire response from backend into buffers before streaming to client. Frees up backend app workers fast.
* `proxy_buffering off;`: Streams response synchronously to client. Required for Server-Sent Events (SSE) or video streaming.

---

### Q38: What is `proxy_read_timeout`?
**Answer:**
Defines maximum timeout (default 60s) for reading a response from the proxied backend server. If backend takes longer than 60s, Nginx returns **`504 Gateway Timeout`**.

---

## Section 4: SSL/TLS, Security & Header Hardening (Q39 - Q48)

### Q39: Write a complete production SSL/TLS Server Block configuration in Nginx.
**Answer:**

```nginx
server {
    listen 443 ssl http2;
    server_name example.com;

    ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;

    # Modern SSL Protocols & Ciphers
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;

    # SSL Session Optimization
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;
    ssl_session_tickets off;

    # HSTS Security Header (1 year)
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    location / {
        root /var/www/html;
        index index.html;
    }
}
```

---

### Q40: How do you enable HTTP/2 and HTTP/3 (QUIC) in Nginx?
**Answer:**
* HTTP/2: Add `http2` parameter to `listen 443 ssl http2;`.
* HTTP/3: Add `listen 443 quic reuseport;` (Requires Nginx 1.25+ compiled with `--with-http_v3_module`).

---

### Q41: What is OCSP Stapling (`ssl_stapling on;`) and why enable it?
**Answer:**
Nginx periodically fetches signed OCSP revocation status from the Certificate Authority and "staples" it to the initial TLS handshake.
* **Benefit:** Speeds up SSL connection time by eliminating browser query latency to CA servers.

---

### Q42: How do you configure Rate Limiting in Nginx to prevent DDoS / Brute Force?
**Answer:**
Uses Leaky Bucket algorithm:

```nginx
# In http context (10 requests per second limit per IP):
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

server {
    location /api/login {
        # Allow small burst of 5 requests
        limit_req zone=api_limit burst=5 nodelay;
        proxy_pass http://backend;
    }
}
```

---

### Q43: How do you limit active connection counts per IP address?
**Answer:**
```nginx
# In http context:
limit_conn_zone $binary_remote_addr zone=conn_limit:10m;

server {
    location /download/ {
        limit_conn conn_limit 5; # Max 5 concurrent TCP connections per IP
    }
}
```

---

### Q44: How do you configure CORS (Cross-Origin Resource Sharing) in Nginx?
**Answer:**
```nginx
location /api/ {
    if ($request_method = 'OPTIONS') {
        add_header 'Access-Control-Allow-Origin' 'https://myfrontend.com';
        add_header 'Access-Control-Allow-Methods' 'GET, POST, OPTIONS';
        add_header 'Access-Control-Allow-Headers' 'Authorization, Content-Type';
        add_header 'Content-Length' 0;
        return 204;
    }
    add_header 'Access-Control-Allow-Origin' 'https://myfrontend.com' always;
    proxy_pass http://backend;
}
```

---

### Q45: How do you hide Nginx Version number from HTTP headers for security hardening?
**Answer:**
Set `server_tokens off;` inside `http` context. Removes version number from `Server: nginx/1.24.0` headers and default error pages.

---

### Q46: How do you restrict access to an administrative path by IP address?
**Answer:**
```nginx
location /admin/ {
    allow 203.0.113.50; # Allowed office IP
    allow 10.0.0.0/16;   # Allowed internal VPC subnet
    deny all;            # Deny everyone else!
    proxy_pass http://backend;
}
```

---

### Q47: How do you set up HTTP Basic Authentication (`htpasswd`)?
**Answer:**
```bash
sudo htpasswd -c /etc/nginx/.htpasswd adminuser
```
In Nginx location block:
```nginx
location /metrics {
    auth_basic "Restricted Metrics Area";
    auth_basic_user_file /etc/nginx/.htpasswd;
    proxy_pass http://backend;
}
```

---

### Q48: What is `ssl_dhparam`?
**Answer:**
Specifies Diffie-Hellman parameters file (`dhparam.pem`) used for Ephemeral Diffie-Hellman (DHE) key exchange to enforce Perfect Forward Secrecy (PFS).

---

## Section 5: Performance Tuning & Troubleshooting Scenarios (Q49 - Q60)

### Q49: Top 6 Performance Tuning Directives for High-Traffic Nginx.
**Answer:**
1. `worker_processes auto;`: Scale workers to CPU cores.
2. `worker_rlimit_nofile 65535;`: Increase max open file descriptors for worker processes.
3. `sendfile on;`: Enables zero-copy kernel data transfer directly from disk to socket.
4. `tcp_nopush on;`: Optimizes sending full packet headers with `sendfile`.
5. `tcp_nodelay on;`: Disables Nagle's algorithm for instant small packet delivery.
6. `keepalive_timeout 65;`: Keeps client connections open for reuse.

---

### Q50: How do you configure Gzip Compression to save bandwidth?
**Answer:**
```nginx
http {
    gzip on;
    gzip_comp_level 5;
    gzip_min_length 256;
    gzip_proxied any;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
}
```

---

### Q51: Production Outage 1: Nginx returns "502 Bad Gateway". Diagnostic Steps.
**Answer:**
* **Meaning:** Nginx received an invalid response or connection refused from upstream backend server.
1. Inspect Nginx Error Log: `tail -f /var/log/nginx/error.log`.
2. Common Log Error: `connect() failed (111: Connection refused) while connecting to upstream`.
3. Check if backend app service (Node.js/Python/PHP-FPM) is running (`systemctl status myapp`).
4. Check if backend port is listening (`sudo ss -tulpn | grep 5000`).

---

### Q52: Production Outage 2: Nginx returns "504 Gateway Timeout". Diagnostic Steps.
**Answer:**
* **Meaning:** Nginx successfully connected to backend, but backend took longer than `proxy_read_timeout` (default 60s) to return response.
1. Check if backend database queries are locked or slow.
2. Increase timeout if executing long batch jobs: `proxy_read_timeout 300s;`.

---

### Q53: Production Outage 3: Nginx returns "413 Request Entity Too Large".
**Answer:**
* **Cause:** Uploaded file size exceeds `client_max_body_size`.
* **Fix:** Increase limit: `client_max_body_size 100M;`.

---

### Q54: Production Outage 4: Nginx returns "403 Forbidden".
**Answer:**
1. Check OS file permissions on web directory (`chmod 755 /var/www/html`).
2. Check `index` directive matching file name.
3. Check SELinux / AppArmor security blocking Nginx access (`setenforce 0` test).

---

### Q55: Production Outage 5: Nginx error log shows "worker_connections are not enough".
**Answer:**
* **Cause:** Total concurrent connection demand exceeded `worker_processes * worker_connections`.
* **Fix:** Increase `worker_connections 10240;` and OS limit `worker_rlimit_nofile 65535;`.

---

### Q56: How do you format Nginx Access Logs as JSON for Prometheus / ELK stack?
**Answer:**
```nginx
log_format json_analytics escape=json
  '{"time_local":"$time_local",'
  '"remote_addr":"$remote_addr",'
  '"request":"$request",'
  '"status": "$status",'
  '"body_bytes_sent":"$body_bytes_sent",'
  '"request_time":"$request_time",'
  '"http_referrer":"$http_referer",'
  '"http_user_agent":"$http_user_agent"}';

access_log /var/log/nginx/access_json.log json_analytics;
```

---

### Q57: What is `stub_status` module and how to scrape Nginx metrics?
**Answer:**
Provides basic status metrics (active connections, accepts, handled requests).

```nginx
location /nginx_status {
    stub_status on;
    allow 127.0.0.1;
    deny all;
}
```

---

### Q58: How do you zero-downtime rotate log files in Nginx?
**Answer:**
Send `USR1` signal to Master Process PID:

```bash
mv /var/log/nginx/access.log /var/log/nginx/access.log.old
kill -USR1 `cat /var/run/nginx.pid`
```

---

### Q59: What is `open_file_cache` directive?
**Answer:**
Caches open file descriptors, file sizes, and modification times in RAM to speed up serving static files.

---

### Q60: Top 10 Master Commands Cheatsheet for Nginx.
**Answer:**

```bash
# 1. Test Configuration Syntax
sudo nginx -t

# 2. Graceful Reload without Downtime
sudo nginx -s reload

# 3. Stop Nginx Service
sudo systemctl stop nginx

# 4. Check Nginx Service Status
sudo systemctl status nginx

# 5. Tail Live Access Logs
sudo tail -f /var/log/nginx/access.log

# 6. Tail Live Error Logs
sudo tail -f /var/log/nginx/error.log

# 7. Check Listening Ports
sudo ss -tulpn | grep nginx

# 8. Check Compiled Modules
nginx -V

# 9. Verify Loaded Master/Worker PIDs
ps aux | grep nginx

# 10. Check Nginx Version
nginx -v
```
