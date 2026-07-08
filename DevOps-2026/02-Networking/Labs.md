# 🧪 Chapter 2 Labs: Network Diagnostics & Packet Sniffing

Hands-on exercises to verify DNS configurations, test remote port connectivity, and analyze network packets in real-time.

---

## 🛠️ Lab 1: Sniffing Packets with `tcpdump` (HTTP vs. HTTPS)

### Goal
Demonstrate why encryption (HTTPS) is critical by capturing network packets and showing that HTTP traffic is plain-text while HTTPS is encrypted.

---

### Step-by-Step Instructions

#### Step 1: Install prerequisites
```bash
sudo apt-get update
sudo apt-get install -y tcpdump curl
```

#### Step 2: Capture plain-text HTTP Traffic
1. Open two terminal windows on your server.
2. In **Terminal 1**, start the packet capture filtering for HTTP port 80:
   ```bash
   sudo tcpdump -i any port 80 -A -n
   ```
   *The `-A` flag prints the packets in ASCII text format, and `-n` disables name lookup resolution.*
3. In **Terminal 2**, send an HTTP request containing a simulated password:
   ```bash
   curl "http://neverssl.com/?user=admin&pass=secret123"
   ```
4. Look at **Terminal 1**. You will see the raw, unencrypted HTTP headers and query strings printed clearly in plain text:
   ```text
   GET /?user=admin&pass=secret123 HTTP/1.1
   User-Agent: curl/7.68.0
   Host: neverssl.com
   Accept: */*
   ```

#### Step 3: Capture encrypted HTTPS Traffic
1. In **Terminal 1**, stop the previous capture and start a new one filtering for port 443:
   ```bash
   sudo tcpdump -i any port 443 -A -n
   ```
2. In **Terminal 2**, send an HTTPS request to a secure website:
   ```bash
   curl "https://www.google.com/?user=admin&pass=secret123"
   ```
3. Look at **Terminal 1**. Observe that the output is garbled/encrypted binary data:
   ```text
   .....J..@.D.....
   ..$..1.a.b....R.
   .G.M...S.L...S..
   ```
   *This proves that SSL/TLS successfully encrypts sensitive data payloads across the wire.*

---

## 🛠️ Lab 2: Port Scanning and Firewall Rules Auditing

### Goal
Audit which ports are active on a host and configure firewalls to block unauthorized access.

---

### Step-by-Step Instructions

#### Step 1: Check Local Port Bindings
Identify what ports are currently listening for traffic:
```bash
sudo ss -tulpn
```

#### Step 2: Use Netcat to test ports
1. Run a listener on port 9090 on the server:
   ```bash
   nc -l 9090
   ```
2. From a client machine, test if port 9090 is accessible:
   ```bash
   nc -zv <server-ip> 9090
   ```

#### Step 3: Configure UFW to block the port
1. Reset the firewall rules:
   ```bash
   sudo ufw default deny incoming
   sudo ufw default allow outgoing
   ```
2. Allow SSH traffic on port 22:
   ```bash
   sudo ufw allow 22/tcp
   ```
3. Enable UFW:
   ```bash
   sudo ufw enable
   ```
4. Re-run the port test from the client:
   ```bash
   nc -zv <server-ip> 9090
   ```
   *Observe that the connection now times out because the firewall blocks port 9090.*
