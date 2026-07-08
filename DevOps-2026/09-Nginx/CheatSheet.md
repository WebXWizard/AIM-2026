# 📋 Nginx Revision Notes & Cheat Sheet

A concise quick-reference resource containing configuration blocks, CLI parameters, and location matching priorities.

---

## 1. Quick Revision Notes

* **Asynchronous Loop**: Nginx uses worker threads executing non-blocking event loops (`epoll`) to achieve high concurrency.
* **Sites Configuration**: Keep virtual host templates in `sites-available/` and create symlinks under `sites-enabled/` to activate them.
* **TLS Termination**: Configure SSL key-certificate paths inside `server` blocks to decrypt HTTPS traffic at the proxy layer.
* **Unix Sockets**: Faster than TCP loopback connections, but limited to backend applications running on the same host.
* **Upstream Pool**: Declares target backend IP pools for load balancing (e.g. `upstream backend_pool { ... }`).

---

## 2. Location Modifier Priorities

Nginx evaluates location blocks in a specific order of priority:
1. `=` (Exact match): First priority. Stops scanning if matched.
2. `^~` (Preferential prefix match): Second priority. Stops scanning if matched.
3. `~` / `~*` (Regex match): Third priority. Evaluated in order of appearance.
4. `/` (Default prefix match): Lowest priority.

---

## 3. CLI Commands Reference

* **Test Syntax**:
  ```bash
  sudo nginx -t
  ```
* **Reload Config**:
  ```bash
  sudo nginx -s reload
  ```
* **Graceful Stop**:
  ```bash
  sudo nginx -s quit
  ```
* **Check Version & Modules**:
  ```bash
  nginx -V
  ```

---

## 4. Reverse Proxy Template Configuration

```nginx
server {
    listen 80;
    server_name myapp.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name myapp.com;

    ssl_certificate /etc/nginx/ssl/myapp.crt;
    ssl_certificate_key /etc/nginx/ssl/myapp.key;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```
```
