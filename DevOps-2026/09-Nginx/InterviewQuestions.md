# ❓ Chapter 9 Interview Questions: Nginx Web Server

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the difference between a Reverse Proxy and a Forward Proxy?
**Answer**:
* **Forward Proxy**: Acts on behalf of the **Client**. It routes client requests out to the internet, hiding client identities (IPs) from destination web servers. Used for caching, routing checks, or firewall filters inside local corporate networks.
* **Reverse Proxy**: Acts on behalf of the **Server**. It receives client requests from the public internet and routes them to private backend servers, hiding server identities. Used for load balancing, security firewalls, and SSL decryption.

#### Q2. Explain the purpose of `nginx -t` and why it is critical.
**Answer**: `nginx -t` tests the syntax and integrity of all linked configuration files without modifying the active web server process. If a configuration has typos or invalid options, Nginx prints the exact line number of the error. Running this check is critical because reloading a broken configuration can prevent Nginx from starting or route traffic incorrectly, causing downtime.

---

### B. Intermediate Level

#### Q3. Explain the difference between `proxy_pass` targeting a port versus a Unix socket.
**Answer**:
* **Targeting a TCP Port** (e.g. `proxy_pass http://127.0.0.1:8080`): Routes traffic over the network stack loopback interface. It is easy to configure and supports routing across different physical hosts, but introduces TCP socket overhead.
* **Targeting a Unix Domain Socket** (e.g. `proxy_pass http://unix:/tmp/app.sock`): Bypasses the network stack entirely, communicating via kernel IPC memory. It is faster and consumes fewer resources, but is restricted to backend services running on the same host.

#### Q4. Explain the difference between `Location` match modifiers in Nginx configurations.
**Answer**: Location blocks match incoming URI paths using modifiers:
* `/` (Default): Prefix match. Matches any path starting with `/` (e.g. `/api` matches `/api/v1`).
* `=` (Exact Match): Matches the path exactly (e.g. `= /login`). Speeds up routing matching.
* `~` (Regex Match): Case-sensitive regular expression match.
* `~*` (Regex Match): Case-insensitive regular expression match.
* `^~` (Non-Regex Match): If matched, stops scanning for other regex locations, serving as a priority match.

---

### C. Advanced Level

#### Q5. How does Nginx achieve its high performance under the event-driven model?
**Answer**: Unlike thread-per-connection architectures, Nginx uses a single master process and lightweight worker processes. Workers use non-blocking, asynchronous system multiplexers (like `epoll` in Linux). Instead of waiting for a client request to finish reading or writing, the worker registers the socket event with the kernel and immediately returns to handle the next connection. When data is ready, the kernel notifies the worker, which processes it. This minimizes context switching and CPU overhead, allowing Nginx to handle 100,000+ concurrent connections on minimal hardware.

#### Q6. What is SSL/TLS session caching and how does Nginx utilize it to optimize connections?
**Answer**: The SSL/TLS handshake requires heavy mathematical processing (cryptographic key exchange). Nginx uses **SSL Session Caching** (`ssl_session_cache` and `ssl_session_timeout`) to store decrypted session parameters in shared memory. When a client reconnects, they present the session ID, allowing Nginx to skip the full handshake process and resume the session, lowering CPU utilization and connection latency.

---

### D. HR & Scenario Level

#### Q7. Clients accessing your web application receive intermittent '504 Gateway Timeout' errors. How do you troubleshoot?
**Answer**: I follow a structured debugging path:
1. **Analyze Nginx Logs**: Check `/var/log/nginx/error.log` to identify which backend service is timing out.
2. **Review Timeout Configurations**: Verify if the backend requires longer processing times. If so, increase Nginx proxy timeout limits:
   ```nginx
   proxy_read_timeout 300s;
   proxy_connect_timeout 300s;
   ```
3. **Inspect Backend Resources**: Check CPU, RAM, and database connection pools on the backend application server to identify processing bottlenecks.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which Nginx block defines the load balancer backend host pool?
   * A) `server`
   * B) `location`
   * C) `upstream` (Correct)
   * D) `events`
2. What CLI flag tests Nginx configuration syntax?
   * A) `nginx -s`
   * B) `nginx -t` (Correct)
   * C) `nginx -r`
   * D) `nginx -v`
3. Which location modifier specifies an exact path match?
   * A) `~`
   * B) `^~`
   * C) `=` (Correct)
   * D) `~*`
4. What Nginx command reloads configurations with zero-downtime?
   * A) `nginx -s stop`
   * B) `nginx -s reload` (Correct)
   * C) `systemctl stop nginx`
   * D) `nginx -t`
5. Which directory contains active virtual host configuration links?
   * A) `/etc/nginx/sites-available`
   * B) `/etc/nginx/sites-enabled` (Correct)
   * C) `/etc/nginx/conf.d`
   * D) `/var/lib/nginx`
6. What HTTP status code corresponds to a "Bad Gateway" error?
   * A) 404
   * B) 500
   * C) 502 (Correct)
   * D) 504
7. Which module allows Nginx to handle gzip compression?
   * A) `http_ssl_module`
   * B) `http_gzip_filter_module` (Correct)
   * C) `http_upstream_module`
   * D) `http_core_module`
8. Under what user does Nginx run its worker processes on Debian/Ubuntu by default?
   * A) root
   * B) nginx
   * C) www-data (Correct)
   * D) apache
9. What SSL protocol version is considered insecure and should be disabled?
   * A) TLSv1.2
   * B) TLSv1.3
   * C) SSLv3 (Correct)
   * D) All of the above
10. Which proxy header forwards the client's original IP address?
    * A) `Host`
    * B) `X-Real-IP` (Correct)
    * C) `X-Forwarded-Proto`
    * D) `Connection`

### B. 10 Theory Questions
1. Describe the difference between Nginx master and worker processes.
2. Explain the purpose of the `sites-available` and `sites-enabled` directory structure.
3. How does Nginx handle gzip compression and what are the trade-offs?
4. Explain what SSL termination means and why it is beneficial.
5. Describe the Round Robin and Least Connections load balancing algorithms.
6. What is the role of the `mime.types` file in Nginx configurations?
7. Explain what a Unix Domain Socket is and how it differs from a TCP socket.
8. How does Nginx serve static content differently from dynamic content?
9. Explain what the `try_files` directive does.
10. Describe how rate limiting prevents brute-force login attacks.

### C. 10 Practical Terminal Tasks
1. Install Nginx on an Ubuntu host.
2. Test Nginx configuration syntax.
3. Reload Nginx without dropping active connections.
4. Create a symbolic link to enable a virtual host configuration.
5. Verify Nginx version details and compiled modules.
6. Configure Nginx to redirect HTTP traffic on port 80 to HTTPS.
7. Print the last 20 lines of the Nginx access log.
8. Find the Nginx master process ID using command utilities.
9. Configure gzip compression globally.
10. Verify if Nginx is listening on port 443.

### D. 5 Scenario Questions
1. **Scenario**: A backend Node.js application is listening on port 3000, but requests hitting Nginx return `502 Bad Gateway`. What logs and settings do you check?
2. **Scenario**: You configure Nginx as a reverse proxy. The backend application logs only the proxy server's local IP address instead of the actual client's public IP. How do you fix this?
3. **Scenario**: An application's homepage takes 5 seconds to load because it loads heavy static CSS and image files on every request. How do you configure Nginx to cache these assets?
4. **Scenario**: A web crawler is overloading your application server with thousands of rapid requests. How do you configure rate-limiting in Nginx to block this?
5. **Scenario**: You want to test a new version of your application on a small percentage of users. How do you configure split-client routing (canary deployment) in Nginx?
