# 📋 Networking Revision Notes & Cheat Sheet

A concise quick-reference resource containing standard port numbers, CIDR blocks, status codes, and routing basics.

---

## 1. Quick Revision Notes

* **OSI vs TCP/IP**: OSI is a 7-layer theoretical mapping model; TCP/IP is a 4-layer practical protocol suite.
* **Encapsulation Flow**: Data -> Segment (TCP) -> Packet (IP) -> Frame (MAC) -> Bits (Physical wire).
* **DNS Resolution**: DNS resolves hostnames to IPs recursively via: Root (`.`) -> TLD (`.com`) -> Authoritative Server (e.g. AWS Route 53).
* **Stateful vs Stateless**: Stateful firewalls automatically allow response traffic; stateless firewalls require manual rules for both directions.
* **NAT Gateway**: Lets private hosts access the internet while blocking incoming public requests.

---

## 2. Ports Quick Reference

| Port | Protocol | Service | Description |
| :--- | :--- | :--- | :--- |
| **22** | TCP | SSH | Secure remote command-line login |
| **53** | UDP/TCP | DNS | Domain Name System lookup |
| **80** | TCP | HTTP | Hypertext Transfer Protocol (Unencrypted) |
| **443** | TCP | HTTPS | Hypertext Transfer Protocol Secure (SSL/TLS) |
| **3306** | TCP | MySQL | Relational database port |
| **5432** | TCP | PostgreSQL| Relational database port |
| **8080** | TCP | HTTP-Alt | Alternate port for app developers |

---

## 3. Private IP Space (RFC 1918)

* **Class A**: `10.0.0.0` to `10.255.255.255` (`10.0.0.0/8`)
* **Class B**: `172.16.0.0` to `172.31.255.255` (`172.16.0.0/12`)
* **Class C**: `192.168.0.0` to `192.168.255.255` (`192.168.0.0/16`)

---

## 4. HTTP Status Codes

* **`2xx` (Success)**: `200 OK`, `201 Created`, `204 No Content`.
* **`3xx` (Redirection)**: `301 Moved Permanently`, `304 Not Modified`.
* **`4xx` (Client Error)**: `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`.
* **`5xx` (Server Error)**: `500 Internal Error`, `502 Bad Gateway`, `504 Gateway Timeout`.
