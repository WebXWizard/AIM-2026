# 🌐 Module 06: Networking & Troubleshooting

---

## 1. What is it?
Computer networking is the framework of rules, protocols, and interfaces that enable physical servers, virtual machines, database engines, and microservice containers to securely communicate and exchange data.

---

## 2. Why is it used?
* **Microservices Coordination:** Directs how frontend interfaces speak to backend APIs and cache stores.
* **Domain Name Resolution:** Maps cryptic IP address endpoints to clean, human-readable names.
* **Security Isolation:** Ensures database ports and admin portals are only accessible from secure internal subnets.
* **High Availability:** Directs external web traffic through load balancers to distribute workloads evenly.

---

## 3. Real-world Examples
* **Database Routing:** A Node.js backend container attempting to query a PostgreSQL database running on port 5432 within an isolated Docker virtual bridge network.
* **DNS Resolution:** Translating `api.production.company.com` to an AWS Application Load Balancer's public IP address.
* **Port Mapping:** Exposing a container internal port 80 to the physical host interface port 8080.

---

## 4. Important Networking Commands
| Command | Class | Description | Example |
| :--- | :--- | :--- | :--- |
| `nslookup` | Domain Name | Retrieve DNS IP records associated with a host name | `nslookup google.com` |
| `dig` | Domain Name | Deep query info from DNS servers | `dig MX github.com` |
| `curl` | Connectivity | Make HTTP requests and trace response flags | `curl -Iv https://example.com` |
| `ping` | Basic Check | Check if a target host is reachable via ICMP | `ping 8.8.8.8` |
| `nc` (netcat) | Port Check | Probe target host port socket directly (TCP or UDP) | `nc -zv 192.168.1.1 22` |
| `ss -tulpn` | Socket Check | List all listening sockets, ports, and associated PIDs | `sudo ss -tulpn` |
| `ip a` | Interface | Display active network interface cards and IPs | `ip a` |

---

## 5. Interview Questions
### Q1: What happens when you type `google.com` in a browser?
1. **DNS Lookup:** The browser checks local cache, then queries DNS servers to translate `google.com` to its IP address.
2. **TCP Handshake:** Browser establishes a TCP connection with Google's web server via a 3-way handshake (SYN, SYN-ACK, ACK).
3. **SSL/TLS Handshake:** Secure keys are exchanged to establish an encrypted HTTPS session.
4. **HTTP Request:** Browser sends an `GET /` HTTP request.
5. **Server Processing:** Server processes request and returns an HTTP response (HTML/JS files).
6. **Rendering:** The browser renders the webpage.

### Q2: What is the difference between TCP and UDP?
* **TCP (Transmission Control Protocol)**: Connection-oriented. Establishes a session using a 3-way handshake, ensures packet ordering, error-checking, and automatically retries dropped packets. Reliable but slower. (Used for: HTTP, SSH, DBs, Git).
* **UDP (User Datagram Protocol)**: Connectionless. Sends packets immediately without handshakes or delivery confirmation. Unreliable but extremely fast. (Used for: video streaming, DNS queries, VOIP, gaming).

### Q3: What is the difference between a Public IP and Private IP address?
* **Public IP**: Globally unique IP address reachable across the open internet, assigned by registries.
* **Private IP**: Non-routable IP address reserved for internal networks (defined by RFC 1918, e.g. `10.0.0.0/8`, `192.168.0.0/16`). Multiple internal devices can share a single public IP via Network Address Translation (NAT).

---

## 6. Hands-on Lab: Port Connectivity Testing
1. Launch an Nginx container mapping internal port 80 to host port 9000:
   ```bash
   docker run -d -p 9000:80 --name local-web nginx:alpine
   ```
2. Verify which process is listening on port 9000:
   ```bash
   sudo ss -tulpn | grep 9000
   ```
3. Test connectivity using `netcat`:
   ```bash
   nc -zv localhost 9000
   # Output should confirm connection success
   ```
4. Perform a verbose HTTP tracer query using `curl`:
   ```bash
   curl -Iv http://localhost:9000
   ```

---

## 7. Common Mistakes
* **Using Ping to test Port availability:** Ping runs on the ICMP protocol, not TCP. A server's firewall might block ICMP (making it look dead to `ping`), while port 80/443 is wide open. Always test ports with `nc` or `telnet`.
* **Binding app to `127.0.0.1` inside a container:** This binds the app to the container's local loopback interface, meaning it will not accept traffic coming from outside the container. Always bind to `0.0.0.0`.

---

## 8. Troubleshooting: "Connection Refused" vs "Connection Timeout"
* **Connection Refused:**
  * *Meaning:* The target host was reached, but it rejected the request.
  * *Reason:* The destination machine is running, but no application is listening on that specific port, or a firewall explicitly blocked it.
  * *Check:* Verify process status on target server: `systemctl status <service>` and port bind: `ss -tulpn`.
* **Connection Timeout:**
  * *Meaning:* The request was dropped along the way; no response was ever returned.
  * *Reason:* Network routing problem, or a firewall dropped the packets quietly.
  * *Check:* Verify security groups, routing tables, and internet gateway attachments.

---

## 9. Mini Project: Network Diagnostics Tool
Create a bash script `diagnose.sh` to troubleshoot target domains:

```bash
#!/bin/bash
TARGET=$1
if [ -z "$TARGET" ]; then
  echo "Usage: ./diagnose.sh <domain_name>"
  exit 1
fi

echo "--- Resolving DNS for $TARGET ---"
nslookup "$TARGET" || echo "DNS resolution failed."

echo "--- Probing HTTP Port 80 Connection ---"
nc -zv -w 3 "$TARGET" 80

echo "--- Probing HTTPS Port 443 Connection ---"
nc -zv -w 3 "$TARGET" 443

echo "--- Fetching HTTP Headers ---"
curl -Is -m 5 "http://$TARGET" | head -n 5
```
*Run: `chmod +x diagnose.sh && ./diagnose.sh github.com`*

---

## 10. Resume Points
* "Diagnosed network routing, firewalls, and DNS resolution issues across development and production environments, improving server uptimes."
* "Utilized command-line packet analyzers and socket inspect utilities (netcat, ss, curl, nslookup) to troubleshoot service-to-service calls."
