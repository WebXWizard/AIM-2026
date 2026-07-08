# 📋 Networking Cheat Sheet (One-Page Reference)

A quick-reference guide for troubleshooting network issues, ports, routing, and checking DNS configurations.

---

## 🔍 Diagnosis Commands

* **`ping <host>`** - Tests IP-level connectivity (uses ICMP Echo requests).
* **`traceroute <host>`** - Traces paths, hops, and response delays of packets to a destination.
* **`nslookup <domain>`** - Basic hostname-to-IP lookup.
* **`dig <domain> <record-type>`** - Comprehensive DNS query tool (returns A, AAAA, MX, CNAME, etc.).
* **`ss -tulpn`** - Lists active network sockets (TCP, UDP, PIDs, listening ports).
* **`ip addr show`** - Displays interfaces, MAC addresses, and active IP addresses.
* **`ip route`** - Displays the network routing table.
* **`curl -v <url>`** - Displays verbose HTTP request/response headers and connection steps.
* **`nc -zv <ip> <port>`** - Tests port TCP connectivity (Netcat).

---

## 🛡️ Well-Known Ports

| Port | Service | Protocol | Description |
| :--- | :--- | :--- | :--- |
| **20/21** | FTP | TCP | File Transfer Protocol |
| **22** | SSH / SFTP | TCP | Secure Shell / Secure FTP |
| **25** | SMTP | TCP | Simple Mail Transfer Protocol |
| **53** | DNS | UDP / TCP | Domain Name System resolution |
| **80** | HTTP | TCP | Hypertext Transfer Protocol (unencrypted) |
| **110** | POP3 | TCP | Post Office Protocol v3 |
| **143** | IMAP | TCP | Internet Message Access Protocol |
| **443** | HTTPS | TCP | Hypertext Transfer Protocol Secure (SSL/TLS) |
| **3306** | MySQL | TCP | MySQL database port |
| **5432** | PostgreSQL| TCP | PostgreSQL database port |
| **8080** | HTTP-Alt | TCP | Common port for backend servers & proxy applications |

---

## 🔢 Private Address Blocks (RFC 1918)

* **Class A**: `10.0.0.0` to `10.255.255.255` (Subnet mask: `10.0.0.0/8`)
* **Class B**: `172.16.0.0` to `172.31.255.255` (Subnet mask: `172.16.0.0/12`)
* **Class C**: `192.168.0.0` to `192.168.255.255` (Subnet mask: `192.168.0.0/16`)
* **Loopback**: `127.0.0.1`

---

## 🌐 Common HTTP Status Codes

* **`1xx` (Informational)**: `101 Switching Protocols`.
* **`2xx` (Success)**: `200 OK`, `201 Created`, `204 No Content`.
* **`3xx` (Redirection)**: `301 Moved Permanently`, `302 Found`, `304 Not Modified`.
* **`4xx` (Client Errors)**: `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`.
* **`5xx` (Server Errors)**: `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable`, `504 Gateway Timeout`.
