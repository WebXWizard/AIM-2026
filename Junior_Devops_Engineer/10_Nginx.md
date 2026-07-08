# DevOps Master Curriculum: Module 10 - Nginx

This module provides a production-grade, deep-dive guide to Nginx for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Nginx (pronounced "engine-x") is an open-source, high-performance HTTP web server, reverse proxy, load balancer, and mail proxy.

### Why is it used?
Backend application servers (written in Node.js, Python, or Java) are not optimized to handle direct public internet traffic. They lack robust SSL/TLS performance, connection caching, rate limiting, and routing flexibilities. Nginx sits in front of these servers, acting as a gatekeeper that handles encryption, balances requests, and serves static files at scale.

### What problem does it solve?
1. **Application Overload**: Offloads heavy tasks (SSL decryption, static file delivery) from application servers.
2. **Single Entry Point**: Unifies multiple backend services under a single domain.
3. **High Availability**: Routes traffic away from crashed backend servers automatically.

### Real-World Analogy
Think of Nginx as a professional receptionist at a busy medical clinic. Instead of patients walking directly into doctors' offices (monolith backend access), the receptionist greets patients at the door, checks their IDs (SSL validation), guides them to wait in specific areas (static page cache), and directs them to the correct specialist's room (reverse proxy routing). If one doctor is busy, the receptionist directs the patient to an available doctor (load balancing).

### Basic Architecture

```text
  [ Client Browser ] ──(HTTP/HTTPS)──► [ Nginx Master Process ]
                                                 │
                                                 ▼ (delegates connections)
                                     [ Nginx Worker Processes ]
                                    (handles non-blocking I/O)
                                                 │
                         ┌───────────────────────┼───────────────────────┐
                         ▼                       ▼                       ▼
                [ Static Files ]         [ App Server Pool ]     [ Microservices ]
                 (HTML, Images)            (Node, Python)            (APIs)
```

---

## 2. Internal Working

### Master-Worker Process Model
* **Master Process**: Reads and evaluates configuration files, binds socket ports, and spawns/manages worker processes. It does not handle client connections directly.
* **Worker Processes**: Handle client connections. Each worker process is single-threaded and runs an asynchronous, non-blocking event loop (using the `epoll` system call on Linux), allowing a single process to manage hundreds of thousands of concurrent connections.

### Reverse Proxy & Upstream Pools
A reverse proxy acts as an intermediary, taking requests from the public internet and forwarding them to backend servers:

```text
  Client ──► Nginx (Reverse Proxy) ──► Upstream Servers (Private Net)
```

Upstream pools group backend servers together, allowing Nginx to load balance traffic across them using algorithms like Round Robin, Least Connections, or IP Hash.

---

## 3. Production Usage

### Enterprise Configuration
In production, Nginx is deployed as a reverse proxy/load balancer at the edge of the private subnet:
* **SSL Termination**: Nginx decrypts incoming TLS traffic, passing plain HTTP to backends over the secure private network, saving backend CPU cycles.
* **Gzip Compression**: Compresses text assets (HTML, CSS, JS) on-the-fly to reduce bandwidth and speed up page load times.
* **Header Injection**: Appends client IP metadata (`X-Real-IP`, `X-Forwarded-For`) so backend databases record the correct user IPs rather than Nginx's private IP.

---

## 4. Hands-On Labs

### Beginner Lab: Static File Server
Set up Nginx to host a simple static website.

1. **Install Nginx**:
   ```bash
   sudo apt-get update && sudo apt-get install nginx -y
   ```
2. **Create static file** at `/var/www/html/index.html`:
   ```html
   <h1>DevOps Master: Nginx Static Site</h1>
   ```
3. **Configure Nginx virtual host** at `/etc/nginx/sites-available/default`:
   ```nginx
   server {
       listen 80;
       server_name localhost;

       root /var/www/html;
       index index.html;

       location / {
           try_files $uri $uri/ =404;
       }
   }
   ```
4. **Test and reload configuration**:
   ```bash
   sudo nginx -t
   sudo systemctl reload nginx
   ```

### Intermediate Lab: Reverse Proxy to Application Container
Map public requests to a backend app container.

Configure Nginx to route traffic to a Node container running on port 3000:
Create `/etc/nginx/conf.d/app.conf`:
```nginx
server {
    listen 80;
    server_name api.local;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
Reload: `sudo systemctl reload nginx`

### Advanced Lab: Custom Upstream Load Balancer with SSL
Define an upstream group and configure SSL termination.

Create `/etc/nginx/conf.d/prod.conf`:
```nginx
upstream backend_servers {
    least_conn; # Load balancing algorithm
    server 10.0.10.21:8080 max_fails=3 fail_timeout=10s;
    server 10.0.10.22:8080 max_fails=3 fail_timeout=10s;
}

server {
    listen 80;
    server_name myapp.com;
    return 301 https://$host$request_uri; # Redirect HTTP to HTTPS
}

server {
    listen 443 ssl http2;
    server_name myapp.com;

    ssl_certificate /etc/ssl/certs/myapp.crt;
    ssl_certificate_key /etc/ssl/private/myapp.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://backend_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # Configure connection caching
        proxy_http_version 1.1;
        proxy_set_header Connection "";
    }
}
```

---

## 5. DevOps Perspective

* **Ingress Controllers in Kubernetes**: In K8s, the standard Ingress Controller is simply a customized Nginx reverse proxy wrapper. It listens to the API server and updates its `nginx.conf` upstream rules dynamically on Pod launches and terminations.
* **Infrastructure Dockerfiles**: SREs build standardized Nginx Docker containers containing hardening rules to wrap static React/Vue SPA builds.

---

## 6. Troubleshooting

### Real-World Incident: HTTP 502 Bad Gateway
* **Symptom**: Users receive an HTTP 502 Bad Gateway error page.
* **Root Cause**: Nginx accepted the client connection but failed to establish a socket connection to the upstream backend server. The backend daemon is either crashed, not listening on the port, or a firewall is blocking internal traffic.
* **Recovery & Debugging Steps**:
  1. Inspect Nginx error logs:
     ```bash
     tail -f /var/log/nginx/error.log
     # Look for: "connect() failed (111: Connection refused) while connecting to upstream"
     ```
  2. Verify backend daemon status:
     ```bash
     sudo systemctl status backend-app
     ```
  3. Validate port socket listeners:
     ```bash
     ss -tulpn | grep :3000
     ```

### Triage Commands Cheat Sheet
* `nginx -t`: Check configuration files for syntax correctness.
* `nginx -s reload`: Reload configuration without dropping active client connections.
* `tail -f /var/log/nginx/access.log`: Monitor incoming request metadata in real-time.

---

## 7. Best Practices

* **Disable Server Tokens**: Hide the Nginx version signature from error pages to prevent attackers from targeting known vulnerabilities:
  ```nginx
  server_tokens off;
  ```
* **Configure Rate Limiting**: Limit the rate of incoming requests from individual IPs to block DDoS and brute-force attacks:
  ```nginx
  limit_req_zone $binary_remote_addr zone=mylimit:10m rate=10r/s;
  ```

---

## 8. Security

### SSL Hardening
Enforce HSTS (HTTP Strict Transport Security) to force browsers to interact with Nginx over secure HTTPS connections only:
```nginx
add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is a reverse proxy?**
   - *Answer*: An intermediary server that sits in front of backend servers, receiving requests from the public internet and forwarding them to the internal apps.

2. **What is the difference between a forward proxy and a reverse proxy?**
   - *Answer*: A forward proxy acts on behalf of clients (hiding the client's identity). A reverse proxy acts on behalf of servers (hiding the backend server's identity).

3. **How do you check Nginx configuration syntax?**
   - *Answer*: Run: `nginx -t`.

4. **What is the purpose of the `proxy_pass` directive?**
   - *Answer*: Instructs Nginx to forward requests matching a specific location block to a designated backend server (e.g. `http://localhost:3000`).

5. **Where are Nginx virtual host configurations stored by default on Debian/Ubuntu systems?**
   - *Answer*: Inside `/etc/nginx/sites-available/` and symlinked to `/etc/nginx/sites-enabled/`.

6. **What is SSL Termination?**
   - *Answer*: Decrypting SSL/TLS encrypted traffic at the reverse proxy (Nginx) level, passing unencrypted HTTP traffic to the backend servers over private subnets.

7. **Which port does Nginx listen on by default for HTTP and HTTPS?**
   - *Answer*: HTTP (80) and HTTPS (443).

8. **How do you reload Nginx without downtime?**
   - *Answer*: Run: `systemctl reload nginx` or `nginx -s reload`.

9. **What does the Nginx master process do?**
   - *Answer*: Reads configurations, binds ports, and manages the worker processes. It does not handle client requests.

10. **Which directive defines the root directory for serving static files?**
    - *Answer*: The `root` directive.

### Intermediate Questions (10)

11. **Explain the Nginx Master-Worker Process Model.**
    - *Answer*: The master process handles coordination and configuration reads. The worker processes handle client connection I/O. Workers run non-blocking loops, allowing them to manage thousands of concurrent sockets.

12. **How does Nginx location block matching priority work?**
    - *Answer*: Matches location blocks using rules:
      1. `=`: Exact match.
      2. `^~`: Non-regular expression prefix match (if matched, search stops).
      3. `~` / `~*`: Case-sensitive / case-insensitive regular expression match.
      4. `/`: Generic prefix match.

13. **What is the difference between `root` and `alias` directives?**
    - *Answer*:
      * `root`: Appends the location path to the root path (e.g. `location /static { root /var/www; }` searches `/var/www/static`).
      * `alias`: Replaces the location path with the alias path (searches `/var/www/`).

14. **How does Nginx handle load balancing? Name three algorithms.**
    - *Answer*: Nginx distributes requests across an upstream pool using algorithms: Round Robin (default), Least Connections, and IP Hash.

15. **Explain the meaning of HTTP 502 vs. HTTP 504 errors.**
    - *Answer*:
      * 502 Bad Gateway: Nginx received an immediate connection refusal from the upstream server.
      * 504 Gateway Timeout: Nginx established a connection but the upstream failed to return a response within timeout limits.

16. **Why do we pass `X-Forwarded-For` header in Nginx?**
   - *Answer*: To prevent the backend app from seeing Nginx's private IP as the request source. The header passes the client's real public IP address.

17. **What is Gzip compression in Nginx?**
    - *Answer*: A feature that compresses text-based HTTP responses (like HTML, CSS) before transmission, reducing bandwidth and speeding up client loads.

18. **How do you restrict access to a location block to specific IP addresses?**
    - *Answer*: Use `allow` and `deny` directives:
      `allow 192.168.1.50; deny all;`

19. **What does `try_files` accomplish?**
    - *Answer*: Checks for the existence of files on disk in order. If none are found, routes the request to a default file or proxy URI (crucial for Single Page Apps).

20. **Explain how connection caching works in Nginx reverse proxies.**
    - *Answer*: Reuses established TCP sockets to upstream backends instead of opening and closing connections on every HTTP request, reducing connection handshake latencies.

### Advanced Questions (21-30)

21. **How does Nginx's event loop model handle concurrent connections using epoll?**
    - *Answer*: Workers use `epoll` (Linux event notification facility). Instead of spawning a thread per request, the worker registers socket connections with the kernel and goes to sleep, waking up only when the kernel notifies it of an active I/O event.

22. **Explain the difference between `proxy_buffering` on and off.**
    - *Answer*:
      * `on` (default): Nginx reads the entire backend response into memory/disk buffers before sending it to the client, protecting slow clients from holding backend sockets open.
      * `off`: Nginx passes response bytes directly to the client as they arrive, useful for streaming APIs.

23. **How do you configure Nginx to mitigate Slowloris DDoS attacks?**
    - *Answer*: Configure strict connection timeout limits to close slow-writing client connections:
      `client_body_timeout 10s; client_header_timeout 10s; keepalive_timeout 15s;`

24. **Explain the purpose of `proxy_cache_key` directive.**
    - *Answer*: Defines the unique hash key used by Nginx to index cached response files on disk, commonly built from host, URI, and request arguments.

25. **How does Nginx handle dynamic TLS session ticket rotation?**
    - *Answer*: Stores TLS session keys in memory to resume connections quickly, which can be rotated using custom key configurations to guarantee forward secrecy.

26. **What is the difference between `rewrite` and `return` directives?**
    - *Answer*:
      * `return`: Immediately stops request evaluation and returns a status code or redirect.
      * `rewrite`: Modifies the request URI internally using regular expressions, continuing evaluation.

27. **How do you implement Nginx logging to forward log metrics in JSON format to ELK?**
    - *Answer*: Define a custom log format using `log_format`:
      `log_format json_log escape=json '{"time_local":"$time_local","status":"$status","request_uri":"$request_uri"}';`

28. **Explain how the `stub_status` module is used in SRE monitoring.**
    - *Answer*: Exposes a lightweight metrics endpoint returning active connections, handshakes, reads, and writes, which are scraped by Prometheus exporters.

29. **What is HTTP/2 server push, and does Nginx support it?**
    - *Answer*: A feature that allows Nginx to preemptively push static assets to client caches before the client parses the HTML and requests them. Fully supported via the `http2_push` directive.

30. **Explain the difference between worker_connections and worker_processes.**
    - *Answer*:
      * `worker_processes`: The count of worker daemons to spawn (best set to match CPU cores).
      * `worker_connections`: The maximum number of concurrent sockets a worker process can handle.

### Scenario-Based Questions (31-40)

31. **Nginx throws a `413 Request Entity Too Large` error during file uploads. How do you resolve this?**
    - *Answer*: The request body size exceeds Nginx limits.
    - *Fix*: Increase the body size limit: `client_max_body_size 50M;`.

32. **A user gets a `504 Gateway Timeout` when running a query. What is the cause?**
    - *Answer*: The database query took too long, and Nginx closed the upstream socket before the backend returned a response.
    - *Fix*: Increase proxy timeout parameters: `proxy_read_timeout 300s;`.

33. **You configure Nginx, but static changes on your React app are not showing up. Why?**
    - *Answer*: Browser or Nginx caching.
    - *Fix*: Disable caching for static HTML assets using cache control headers:
      `add_header Cache-Control "no-store, no-cache, must-revalidate";`

34. **How do you configure Nginx to route all traffic to a maintenance page if the backends are down?**
    - *Answer*: Define an error page fallback:
      `error_page 502 503 504 /maintenance.html;`

35. **Your backend app throws "Origin mismatch" errors when running behind Nginx. What is missing?**
    - *Answer*: Nginx is not forwarding the host headers.
    - *Fix*: Configure: `proxy_set_header Host $host;`.

36. **An Nginx reload fails with "address already in use". How do you debug?**
    - *Answer*: Another process (e.g. Apache or another instance) is already listening on the target port.
    - *Fix*: Check port listeners: `sudo ss -tulpn | grep :80`.

37. **How do you configure a location block to exclude assets from logging?**
    - *Answer*: Turn off access logging inside the location block:
      `location /images/ { access_log off; }`

38. **A client complains that their requests are getting blocked under load. How do you check if rate limiting is triggering?**
    - *Answer*: Scan error logs.
    - *Fix*: Check `/var/log/nginx/error.log` for logs containing: `"limiting requests, excess: ... zone: mylimit"`.

39. **How do you configure Nginx to serve cached files from disk directly without hitting the backend?**
    - *Answer*: Use `proxy_cache` directives.

40. **How do you redirect a sub-domain `api.domain.com` to `domain.com/api`?**
    - *Answer*: Use server rewrite blocks:
      `server { server_name api.domain.com; return 301 https://domain.com/api$request_uri; }`

### Real Production Questions (41-50)

41. **What is the command to verify Nginx config syntax before restarting?**
    - *Answer*: `sudo nginx -t`.

42. **What does the directive `proxy_next_upstream` do?**
    - *Answer*: Instructs Nginx to pass requests to the next upstream backend server if the active server fails or times out.

43. **How do you limit client connection concurrency?**
    - *Answer*: Use `limit_conn` directives:
      `limit_conn addr 10;`

44. **What is the purpose of the `events` block in `nginx.conf`?**
   - *Answer*: Configures connection parameters (like `worker_connections` limits) for the worker processes.

45. **How do you configure Nginx to compress SVG images using Gzip?**
    - *Answer*: Add `image/svg+xml` to the `gzip_types` configuration list.

46. **What does the directive `sendfile on` do?**
    - *Answer*: Enables direct file copy from the OS disk buffer cache to the network card buffer, bypassing user space context switches.

47. **How do you output Nginx logs to standard output streams inside Docker?**
    - *Answer*: Symlink `/var/log/nginx/access.log` to `/dev/stdout` and the error log to `/dev/stderr`.

48. **What is Certbot?**
    - *Answer*: An automated CLI utility tool that requests and installs Let's Encrypt SSL certificates inside Nginx configurations automatically.

49. **How do you configure Nginx to forward Websocket connections?**
    - *Answer*: Upgrade connections in the headers list:
      `proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade";`

50. **What is the purpose of the `default_type` directive?**
    - *Answer*: Sets the default MIME type (e.g. `application/octet-stream`) returned to the browser if Nginx cannot determine the file type.

---

## 10. Real-World Scenarios

### Playbook: Reconciling 502 Outages
1. Get error logs: `sudo tail -n 100 /var/log/nginx/error.log`.
2. Locate the failed port destination.
3. Check status: `sudo systemctl status backend-app`.

---

## 11. Mini Projects

### Project: High-Availability Reverse Proxy Upstream Setup
Define Nginx configurations to reverse proxy traffic across dual app targets.

*(Refer to the intermediate and advanced lab sections for configurations).*

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `nginx -s stop`: Immediately stop the process.

---

## 13. Documentation & Resources
* [Nginx Official Documentation](https://nginx.org/en/docs/)
* Recommended Book: *Nginx Cookbook* by Derek DeJonghe.

---

## 14. Interviewer Mindset
* **Red Flags**: Not testing configuration syntax before reload, running workers as root, or hardcoding backend IPs instead of defining upstreams.

---

## 15. Resume Perspective
* **ATS Keywords**: Nginx, Reverse Proxy, Load Balancer, SSL Termination, Upstream, Rate Limiting, gzip, location blocks, epoll.
* **Resume Bullet Points**:
  - *"Configured Nginx reverse proxies with SSL termination and gzip optimizations, reducing page load times and bandwidth consumption."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic static page serving and reverse proxy mapping.
* **Junior DevOps (1 Year)**: Configuring upstream load balancing, implementing rate limiting, terminates SSL, and triaging bad gateway errors.

---

## 17. Final Assessment

### 25 MCQs
1. **Which directive is used to forward requests to backend servers?**
   - A) root
   - B) try_files
   - C) proxy_pass
   - D) alias
   - *Answer*: C (proxy_pass)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Design an Nginx configuration file that listens on HTTPS port 443 with TLS 1.3 enforced, acts as a reverse proxy forwarding requests matching `/api` to an upstream app group named `app_backends` containing two hosts, serves static files from `/var/www/static` directly, and limits request rates to 10 requests per second.
