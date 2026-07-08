# 🐞 Nginx Troubleshooting Runbook

This document describes common Nginx server errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. "502 Bad Gateway" Error

### Why the error occurs
Nginx successfully receives client requests but cannot establish a connection to the backend application server defined in `proxy_pass`, or the backend crashed.

### How to identify it
Accessing the URL returns a 502 page. Check Nginx error logs:
```bash
sudo tail -n 50 /var/log/nginx/error.log
# connect() to 127.0.0.1:3000 failed (111: Connection refused)
```

### How to resolve it
1. Verify the backend process is running:
   ```bash
   sudo systemctl status node-app
   ```
2. Verify the backend port matches the Nginx configuration:
   ```bash
   sudo ss -tulpn | grep :3000
   ```
3. If using Unix sockets, check socket file permissions. Nginx must have read/write access to the socket file.

---

## 2. "504 Gateway Timeout" Error

### Why the error occurs
Nginx connected to the backend application server, but the backend failed to return a response within the configured timeout window. This is usually caused by slow database queries or infinite loops.

### How to identify it
The page hangs and returns 504. Inspect error logs:
```text
upstream timed out (110: Connection timed out) while reading response header from upstream
```

### How to resolve it
1. Increase Nginx proxy timeout limits in the virtual host server block:
   ```nginx
   proxy_read_timeout 300s;
   proxy_connect_timeout 300s;
   proxy_send_timeout 300s;
   ```
2. Reload Nginx: `sudo nginx -s reload`.
3. Profile database queries and optimize slow processing paths on the backend application server.

---

## 3. Configuration Test Fails ("nginx: [emerg] bind() to ... failed")

### Why the error occurs
Nginx cannot start or reload because it cannot bind to the listening socket port (usually port 80 or 443). Another process (like Apache or another Nginx instance) is already using the port.

### How to identify it
Running `nginx -t` or starting the service returns:
```text
nginx: [emerg] bind() to 0.0.0.0:80 failed (98: Address already in use)
```

### How to resolve it
1. Locate the process using port 80:
   ```bash
   sudo ss -tulpn | grep :80
   ```
2. Stop the conflicting service:
   ```bash
   sudo systemctl stop apache2
   ```
3. Restart Nginx: `sudo systemctl start nginx`.
```
