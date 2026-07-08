# 📋 Nginx Cheat Sheet (One-Page Reference)

A quick-reference guide for Nginx commands, file locations, server blocks, and proxy headers.

---

## 🛠️ Management Commands
* **`nginx -t`** - Tests Nginx configuration syntax for errors.
* **`nginx -T`** - Tests syntax and dumps the entire active configuration to stdout.
* **`nginx -s reload`** - Reloads the Nginx configuration gracefully without dropping active client connections.
* **`systemctl start nginx`** - Starts Nginx web server.
* **`systemctl restart nginx`** - Restarts Nginx web server (drops active connections).
* **`systemctl status nginx`** - Checks service health.

---

## 📂 File Locations (Debian/Ubuntu)
* **`/etc/nginx/nginx.conf`** - Main configuration file.
* **`/etc/nginx/sites-available/`** - Directory containing server blocks configs.
* **`/etc/nginx/sites-enabled/`** - Directory containing symlinks to active sites configs.
* **`/var/log/nginx/access.log`** - Log containing all HTTP requests received.
* **`/var/log/nginx/error.log`** - Log containing server-side configuration, proxy, and app errors.
* **`/usr/share/nginx/html/`** - Default document root directory for serving HTML.

---

## 🔀 Reverse Proxy Headers
Add these inside a `location` block to preserve client details:
```nginx
proxy_set_header Host $host;                               # Preserve target host headers
proxy_set_header X-Real-IP $remote_addr;                   # Send client IP
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; # Forward proxy list chain
proxy_set_header X-Forwarded-Proto $scheme;                 # Forward scheme (http or https)
```

---

## 🔀 Simple Server Blocks

### HTTP Redirection:
```nginx
server {
    listen 80;
    server_name example.com;
    return 301 https://$host$request_uri;
}
```

### Static File Hosting:
```nginx
server {
    listen 80;
    server_name example.com;
    root /var/www/html;
    index index.html;

    location /images/ {
        autoindex on; # Enable directory listing index
    }
}
```
