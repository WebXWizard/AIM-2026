# 🏭 Production Operations & Best Practices: Nginx

This document details how companies configure high-concurrency Nginx reverse proxies, implement SSL security hardening, optimize static resource caching, and avoid common production server mistakes.

---

## 1. Production Example: SSL/TLS Hardening & Security Headers

In production environments, we configure Nginx to use strong cipher suites and enforce security headers to protect against cross-site scripting (XSS), clickjacking, and man-in-the-middle attacks:

```nginx
server {
    listen 443 ssl http2; # Enable HTTP/2 for performance
    server_name myapp.com;

    ssl_certificate /etc/nginx/ssl/myapp.crt;
    ssl_certificate_key /etc/nginx/ssl/myapp.key;

    # 1. Strong Protocols & Ciphers
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers on;
    ssl_ciphers 'ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384';

    # 2. HSTS (HTTP Strict Transport Security)
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;

    # 3. Prevent Clickjacking
    add_header X-Frame-Options "DENY" always;

    # 4. Block MIME sniffing
    add_header X-Content-Type-Options "nosniff" always;
}
```

---

## 2. Real DevOps Scenario: Tuning Nginx for High-Traffic Flash Sales

### Problem
During a promotional event, an e-commerce site experienced slow loading times and database timeouts. Nginx error logs showed worker connection starvation:
```text
worker_connections are not enough while connecting to upstream
```

### Resolution
We optimized Nginx performance and resource limits by tuning system parameters:

1. **Increased Worker Connections**: Raised connection limits in `/etc/nginx/nginx.conf`:
   ```nginx
   events {
       worker_connections 4096; # Raised from 1024
       use epoll; # Force epoll event notifier
       multi_accept on; # Allow workers to accept multiple connections at once
   }
   ```
2. **Optimized Linux File Descriptors**: Configured limits in `/etc/security/limits.conf`:
   ```text
   * soft nofile 65535
   * hard nofile 65535
   ```
3. **Enabled Nginx Micro-Caching**: Configured brief, 1-second caching for dynamic catalog pages to prevent database overload:
   ```nginx
   proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=my_cache:10m max_size=1g inactive=60m;
   # Inside server location block
   proxy_cache my_cache;
   proxy_cache_valid 200 1s; # Cache successful responses for 1 second
   ```
4. **Result**: System load dropped by 80%, and page latency fell to milliseconds because repeat product searches resolved directly from Nginx cache memory.

---

## 3. Security Best Practices

1. **Hide Nginx Version Headers**: Prevent version details from displaying in response headers, hindering vulnerability targeting:
   ```nginx
   server_tokens off;
   ```
2. **Restrict Request Body Size**: Block buffer overflow exploits by limiting maximum upload payloads:
   ```nginx
   client_max_body_size 10M; # Restrict uploads to 10MB
   ```
3. **Disable Legacy TLS Protocols**: Ensure TLSv1.0 and TLSv1.1 are disabled in all virtual hosts.

---

## 4. Performance Optimization

1. **Enable Keep-Alive Connections**: Keep socket connections open for multiple requests from the same client:
   ```nginx
   keepalive_timeout 65;
   ```
2. **Enable HTTP/2**: Set `http2` in the listen directive (`listen 443 ssl http2`) to allow multiplexed request streams over a single connection.
3. **Enable Static File Compression**: Use gzip to compress text files before sending them to clients, reducing network transfer times.

---

## 5. Common Configuration Mistakes

* **Running Nginx Workers as Root**: Failing to configure unprivileged execution users (`user www-data`), allowing compromised workers root host access.
* **Not checking syntax before reloading**: Running `systemctl restart nginx` after editing configurations without executing `nginx -t` first, causing downtime if syntax errors exist.
* **Creating Symlink Loops**: Creating invalid symbolic links between sites-available and sites-enabled, blocking service reboots.
* **Not setting dynamic forwarding headers**: Forgetting to forward client headers (`X-Forwarded-For`), leading backend application logs to capture only the proxy's IP.
