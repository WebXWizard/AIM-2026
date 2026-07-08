# 💻 Nginx Commands & Configuration Files

This document details Nginx CLI management commands, directory folder structures, and explains virtual host reverse proxy configurations line-by-line.

---

## 1. Directory Structure: `/etc/nginx/`

Nginx stores all system configurations and virtual host profiles under `/etc/nginx/`:

```text
/etc/nginx/ (Nginx Configuration Home)
├── nginx.conf            -> Main global configuration file (worker limits, events, logs)
├── mime.types            -> Maps file extensions (e.g. .css, .html) to MIME headers
├── sites-available/      -> Storage folder for all virtual host profiles
├── sites-enabled/        -> Folder containing symbolic links pointing to active sites-available profiles
├── conf.d/               -> Directory for general configurations included in the main profile
└── ssl/                  -> Folder housing SSL/TLS certificates (.crt) and private keys (.key)
```

---

## 2. Configuration Files Explained Line-by-Line

### A. The Global Server Configuration (`/etc/nginx/nginx.conf`)

This configuration dictates master parameters, worker limits, logging paths, and connection settings.

```nginx
user www-data;
# Line Explanation: Instructs the worker processes to run as the unprivileged user and group "www-data" for security.

worker_processes auto;
# Line Explanation: Spawns worker processes dynamically. "auto" configures Nginx to spawn 1 worker per CPU core to prevent thrashing.

pid /run/nginx.pid;
# Line Explanation: Defines the file path where the master process stores its process ID (PID) to support service management.

events {
    worker_connections 1024;
    # Line Explanation: Defines the maximum count of concurrent socket connections each worker process can handle simultaneously.
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    # Line Explanation: Includes file extension helper mappings and sets default response formats.

    access_log /var/log/nginx/access.log;
    error_log /var/log/nginx/error.log;
    # Line Explanation: Configures log paths for traffic requests and system errors.

    gzip on;
    gzip_types text/plain text/css application/json;
    # Line Explanation: Enables gzip compression and specifies file types to compress before sending to clients, saving bandwidth.

    include /etc/nginx/conf.d/*.conf;
    include /etc/nginx/sites-enabled/*;
    # Line Explanation: Dynamically imports configuration blocks from files in these subdirectories.
}
```

### B. Virtual Host Reverse Proxy with SSL (`/etc/nginx/sites-available/app.conf`)

This file configures a reverse proxy virtual host to handle traffic on domain `api.example.com` securely.

```nginx
upstream backend_app {
    server 127.0.0.1:8080;
    server 127.0.0.1:8081;
}
# Line Explanation: Configures a load balancer pool named "backend_app" containing two backend application servers listening on local ports.

server {
    listen 80;
    server_name api.example.com;
    return 301 https://$host$request_uri;
}
# Line Explanation: Listens on port 80 (HTTP) for domain api.example.com and redirects all traffic to HTTPS (port 443) with status code 301.

server {
    listen 443 ssl;
    server_name api.example.com;
    # Line Explanation: Listens on port 443 (HTTPS) and binds the SSL processor to this virtual host.

    ssl_certificate /etc/nginx/ssl/api.example.com.crt;
    ssl_certificate_key /etc/nginx/ssl/api.example.com.key;
    # Line Explanation: Binds the public SSL certificate file and private key to secure connection handshakes.

    ssl_protocols TLSv1.2 TLSv1.3;
    # Line Explanation: Restricts connections to secure, modern cryptographic protocols, disabling legacy TLSv1.0/1.1.

    location / {
        proxy_pass http://backend_app;
        # Line Explanation: Proxies all requests to the upstream server pool "backend_app".

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        # Line Explanation: Forwards original client headers (host IP and protocol) to the backend app instead of proxy parameters.
    }
}
```

---

## 3. Command Reference Guide: Nginx CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Administration & Checks

#### 1. `nginx -t` (Test Configuration Syntax)
* **Syntax**: `nginx -t`
* **Command Example**:
  ```bash
  sudo nginx -t
  ```
* **Output**:
  ```text
  nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
  nginx: configuration file /etc/nginx/nginx.conf test is successful
  ```
* **Production Use Case**: Always run this test before reloading Nginx to verify that no configuration typos exist.

#### 2. `nginx -s reload` (Gracefully Reload Configurations)
* **Syntax**: `nginx -s reload`
* **Command Example**:
  ```bash
  sudo nginx -s reload
  ```
* **Production Use Case**: Reloads configuration files without terminating worker processes or dropping active client connections, ensuring zero-downtime updates.

#### 3. `nginx -s stop` (Shutdown immediately)
* **Syntax**: `nginx -s stop`
* **Production Use Case**: Shuts down Nginx immediately (sends SIGTERM). Use `quit` instead to allow workers to conclude active requests gracefully before shutting down.
