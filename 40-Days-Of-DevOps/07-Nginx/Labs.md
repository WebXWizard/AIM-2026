# 🧪 Phase 7 Labs: Reverse Proxy & Load Balancing

Hands-on exercises to configure Nginx as a reverse proxy, set up custom load balancing rules, and configure SSL/TLS encryption.

---

## 🛠️ Lab 1: Configuring a Multi-App Reverse Proxy & Load Balancer

### Goal
Configure Nginx to:
1. Load-balance traffic between two Node.js application servers on ports `8081` and `8082`.
2. Host static web files directly from Nginx.
3. Route API endpoints (`/api`) to the load-balanced upstream servers.

### Step-by-Step Instructions

1. **Simulate Upstream App Services**:
   Open two terminals and spin up two dummy listeners (simulating Node.js servers):
   ```bash
   # Terminal 1
   python3 -m http.server 8081
   
   # Terminal 2
   python3 -m http.server 8082
   ```

2. **Configure Nginx Upstreams & Servers**:
   Open a new Nginx configuration file:
   ```bash
   sudo vi /etc/nginx/sites-available/app_balancer.conf
   ```
   Add the configuration:
   ```nginx
   upstream node_app_servers {
       # Distribute traffic using Least Connections algorithm
       least_conn;
       server 127.0.0.1:8081 max_fails=3 fail_timeout=10s;
       server 127.0.0.1:8082 max_fails=3 fail_timeout=10s;
   }

   server {
       listen 80;
       server_name app.local;

       # Serve static site files directly
       location / {
           root /var/www/html/static;
           index index.html;
           try_files $uri $uri/ =404;
       }

       # Route API requests to backend node servers
       location /api/ {
           proxy_pass http://node_app_servers/;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
   }
   ```

3. **Enable configuration & Test Syntax**:
   ```bash
   # Enable by symlinking to sites-enabled
   sudo ln -s /etc/nginx/sites-available/app_balancer.conf /etc/nginx/sites-enabled/
   
   # Test configurations
   sudo nginx -t
   ```

4. **Reload Nginx Daemon**:
   ```bash
   sudo systemctl reload nginx
   ```

---

## 🛠️ Lab 2: Setting up SSL/TLS Termination with Self-Signed Certificates

### Goal
Configure HTTPS access for Nginx on port `443` and force-redirect non-encrypted traffic.

### Step-by-Step Instructions

1. **Generate Cryptographic Keys & Certificates**:
   ```bash
   sudo mkdir -p /etc/ssl/nginx
   sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
     -keyout /etc/ssl/nginx/selfsigned.key \
     -out /etc/ssl/nginx/selfsigned.crt \
     -subj "/CN=app.local/O=Company/C=US"
   ```

2. **Add SSL Configuration to Server block**:
   Edit `/etc/nginx/sites-available/app_balancer.conf` to add the HTTPS block and HTTP redirection:
   ```nginx
   # Redirect HTTP to HTTPS
   server {
       listen 80;
       server_name app.local;
       return 301 https://$host$request_uri;
   }

   # Secure Server Configurations
   server {
       listen 443 ssl http2;
       server_name app.local;

       ssl_certificate     /etc/ssl/nginx/selfsigned.crt;
       ssl_certificate_key /etc/ssl/nginx/selfsigned.key;

       ssl_protocols TLSv1.2 TLSv1.3;
       ssl_ciphers HIGH:!aNULL:!MD5;

       location / {
           root /var/www/html/static;
           index index.html;
       }
   }
   ```

3. **Verify and Reload Nginx**:
   ```bash
   sudo nginx -t
   sudo systemctl reload nginx
   ```

---

## 📝 Assignments

### Assignment 1: Nginx Header Security
- Edit your Nginx server configuration block to inject custom security headers to all outbound responses. Headers must include:
  - `X-Frame-Options "DENY"`
  - `X-Content-Type-Options "nosniff"`
  - `Content-Security-Policy "default-src 'self'"`
- Validate using `curl -I`.

### Assignment 2: Static Asset Caching
- Configure Nginx to cache static assets (images, CSS, Javascript files) for 7 days, setting cache control headers, and logging requests to a separate log file `/var/log/nginx/static_assets.log`.
