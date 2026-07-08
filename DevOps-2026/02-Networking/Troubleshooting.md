# 🐞 Networking Troubleshooting Runbook

This document describes common networking errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Connection Timeout (Host Unreachable)

### Why the error occurs
The client sends request packets, but gets no response within the time limit. This is typically caused by a firewall (Security Group or NACL) silently dropping incoming packets.

### How to identify it
Running connection commands hangs and times out:
```bash
curl --connect-timeout 10 http://192.168.1.50
# curl: (28) Connection timed out after 10001 milliseconds
```
Verify port visibility using netcat from the client:
```bash
nc -zv 192.168.1.50 80
```

### How to resolve it
1. Check the target server's local firewall settings:
   ```bash
   sudo ufw status
   ```
2. Verify cloud portal security configurations. Ensure an inbound rule allows TCP port 80 traffic from the client source IP range.
3. Check the subnet route table to confirm there is a route to the internet gateway.

---

## 2. DNS Resolution Failure ("Could not resolve host")

### Why the error occurs
The system cannot translate a domain name (like `api.internal.com`) to an IP address because nameservers are unreachable or the host entry is missing.

### How to identify it
Commands output resolving failures:
```bash
curl: (6) Could not resolve host: api.internal.com
```
Query DNS resolver directly using `dig`:
```bash
dig api.internal.com
# Query returns status: NXDOMAIN (Non-Existent Domain)
```

### How to resolve it
1. Check if the DNS nameserver is declared correctly in `/etc/resolv.conf`:
   ```bash
   cat /etc/resolv.conf
   # Verify nameserver entry exists (e.g. nameserver 8.8.8.8)
   ```
2. If using internal domain aliases, check if the record exists in the local hosts file:
   ```bash
   cat /etc/hosts
   ```
   Add mapping if missing: `127.0.0.1 api.internal.com`.

---

## 3. "502 Bad Gateway" Response

### Why the error occurs
A reverse proxy (like Nginx) successfully receives a client request but cannot connect to the backend application server (like Node.js or Gunicorn), or the backend closed the socket connection immediately.

### How to identify it
Accessing the URL displays an Nginx "502 Bad Gateway" page. Read Nginx error logs on the proxy server:
```bash
sudo tail -n 50 /var/log/nginx/error.log
# connect() to 127.0.0.1:8080 failed (111: Connection refused)
```

### How to resolve it
1. Verify the backend application service is running:
   ```bash
   sudo systemctl status node-app
   ```
2. Check if the backend application is listening on the correct port:
   ```bash
   sudo ss -tulpn | grep :8080
   ```
3. Restart the backend service if crashed.
