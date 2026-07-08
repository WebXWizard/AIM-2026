# 🧪 Chapter 9 Labs: Nginx Reverse Proxy & SSL Termination

Hands-on exercises to configure Nginx load balancing pools, implement SSL encryption, and verify reverse proxy routing.

---

## 🛠️ Lab 1: Configuring an Nginx Load Balancer

### Goal
Configure Nginx to route incoming port 80 traffic across two backend Node.js application instances using the Round Robin load balancing algorithm.

---

### Step-by-Step Instructions

#### Step 1: Install Nginx on your server
```bash
sudo apt-get update
sudo apt-get install -y nginx
```

#### Step 2: Start two mock backend servers
Use Python's built-in HTTP server to simulate backend nodes listening on ports 8081 and 8082:
1. Open **Terminal 1** and start Server 1:
   ```bash
   mkdir -p /tmp/server1 && echo "Response from Server 1" > /tmp/server1/index.html
   python3 -m http.server 8081 --directory /tmp/server1
   ```
2. Open **Terminal 2** and start Server 2:
   ```bash
   mkdir -p /tmp/server2 && echo "Response from Server 2" > /tmp/server2/index.html
   python3 -m http.server 8082 --directory /tmp/server2
   ```

#### Step 3: Configure the Load Balancer configuration file
1. Create a configuration file named `/etc/nginx/sites-available/load-balancer.conf`:
   ```nginx
   upstream app_servers {
       server 127.0.0.1:8081;
       server 127.0.0.1:8082;
   }

   server {
       listen 80;
       server_name localhost;

       location / {
           proxy_pass http://app_servers;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

#### Step 4: Enable the configuration and restart Nginx
1. Link the file to the sites-enabled directory:
   ```bash
   sudo ln -s /etc/nginx/sites-available/load-balancer.conf /etc/nginx/sites-enabled/
   ```
2. Remove the default configuration:
   ```bash
   sudo rm /etc/nginx/sites-enabled/default || true
   ```
3. Test syntax:
   ```bash
   sudo nginx -t
   ```
4. Reload Nginx:
   ```bash
   sudo nginx -s reload
   ```

#### Step 5: Test the Load Balancer
Send multiple curl requests to `localhost`:
```bash
curl http://localhost
# Output: Response from Server 1
curl http://localhost
# Output: Response from Server 2
```
*Verify that Nginx successfully alternates requests between the two backends (Round Robin).*

---

## 🛠️ Lab 2: Generating and Configuring SSL Certificates

### Goal
Configure Nginx to decrypt secure HTTPS traffic (port 443) using self-signed SSL certificates.

---

### Step-by-Step Instructions

#### Step 1: Generate a Self-Signed SSL Certificate
Generate a 2048-bit RSA key and certificate using `openssl`:
```bash
sudo mkdir -p /etc/nginx/ssl
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/nginx/ssl/nginx.key \
  -out /etc/nginx/ssl/nginx.crt \
  -subj "/CN=localhost"
```

#### Step 2: Configure the SSL Server Block
Edit `/etc/nginx/sites-available/load-balancer.conf`:
```nginx
upstream app_servers {
    server 127.0.0.1:8081;
    server 127.0.0.1:8082;
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name localhost;
    return 301 https://$host$request_uri;
}

# HTTPS Server Block
server {
    listen 443 ssl;
    server_name localhost;

    ssl_certificate /etc/nginx/ssl/nginx.crt;
    ssl_certificate_key /etc/nginx/ssl/nginx.key;
    ssl_protocols TLSv1.2 TLSv1.3;

    location / {
        proxy_pass http://app_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### Step 3: Test and Reload
```bash
sudo nginx -t
sudo nginx -s reload
```

#### Step 4: Verify SSL Redirection
1. Run a request on HTTP (port 80):
   ```bash
   curl -I http://localhost
   # Verify output returns: HTTP/1.1 301 Moved Permanently (pointing to HTTPS)
   ```
2. Test secure HTTPS access (using `-k` to ignore self-signed warning):
   ```bash
   curl -k https://localhost
   # Should resolve successfully
   ```
```
