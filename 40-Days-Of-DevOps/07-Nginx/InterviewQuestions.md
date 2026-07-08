# ❓ Phase 7 Interview Questions: Nginx Web Server (50+ Questions)

This compilation contains 50+ Nginx interview questions and answers, covering internal request loops, proxy configurations, load balancing, and security.

---

## 📂 Section 1: Nginx Architecture & Core Design (1–25)

#### 1. What is Nginx and how does it differ from Apache?
* **Nginx** uses an event-driven, asynchronous, non-blocking architecture. A single worker process handles thousands of concurrent connections using event loops. It is lightweight and highly performant under heavy concurrency.
* **Apache** is process-driven. It allocates a thread or process for every connection (by default), leading to high CPU/RAM overhead when concurrency spikes.

#### 2. Explain the Master-Worker process model in Nginx.
Nginx runs one **Master Process** and one or more **Worker Processes**.
- The Master process is privileged; it reads configuration files, opens sockets, and manages worker processes.
- Worker processes do the actual work of reading/writing to clients, proxying backend requests, and reading disk caches. They run as unprivileged users (e.g., `www-data`).

#### 3. How many Worker Processes should you run in Nginx?
The standard configuration is one worker process per CPU core (configured via `worker_processes auto;`). This maximizes CPU utilization and avoids process context switching.

#### 4. What is `worker_connections` and how does it limit Nginx?
It defines the maximum number of simultaneous connections that a single worker process can handle. The maximum concurrent connections of Nginx is calculated as: `worker_processes * worker_connections`.

#### 5. What is the Event Loop mechanism in Nginx?
Nginx workers use operating system multiplexing calls (like `epoll` in Linux, `kqueue` in FreeBSD) to monitor thousands of client sockets simultaneously in a single thread. When a socket has data ready to read or write, the OS alerts Nginx, which processes the event and moves to the next, never blocking.

#### 6. What does `nginx -t` do?
Tests the syntax of the Nginx configuration files on disk and verifies that any referenced directories, SSL certificates, or files are accessible.

#### 7. How do you apply configuration updates to Nginx without causing downtime?
Run `nginx -s reload` (or `systemctl reload nginx`). This spawns new worker processes with the updated config while directing the old worker processes to finish handling active client connections before shutting down.

#### 8. What is a Reverse Proxy?
An intermediary server that sits between client users and backend web applications (such as Node.js, Tomcat). It receives client requests, forwards them to the appropriate backend, and returns the backend's response back to the client.

#### 9. Explain the difference between `proxy_pass` and standard redirecting.
* `proxy_pass` acts as a reverse proxy. The client sends a request to Nginx, and Nginx fetches the content from the backend. The client is unaware of the backend's address.
* A redirect (like a HTTP 301) tells the client's browser to make a new request to a completely different URL, exposing the target address.

#### 10. How do you configure Nginx to load balance traffic between multiple upstream servers?
Define an `upstream` block listing the backend servers, and reference it inside a `proxy_pass` directive:
```nginx
upstream app_backend {
    server 10.0.0.10:8080;
    server 10.0.0.11:8080;
}
server {
    location / {
        proxy_pass http://app_backend;
    }
}
```

#### 11. Explain Round Robin, Least Connections, and IP Hash load balancing algorithms.
* **Round Robin**: Distributes requests sequentially down the list of upstream servers.
* **Least Connections**: Directs requests to the backend server with the lowest number of active client connections.
* **IP Hash**: Uses a hash of the client's IP address to map them to the same backend server, maintaining session state (stickiness).

#### 12. What does `proxy_set_header` do and why is it important?
It allows you to modify or add HTTP request headers sent from Nginx to the upstream backend server. It is critical for forwarding the client's original host name (`Host`) and IP details (`X-Forwarded-For`, `X-Real-IP`) so the backend can log them correctly.

#### 13. What is SSL/TLS Termination?
The practice of decrypting HTTPS traffic at Nginx (using its SSL certificate) and passing the decrypted HTTP traffic back to the backend servers over the internal secure network, saving backend CPU overhead.

#### 14. How do you configure Nginx to redirect all HTTP traffic to HTTPS?
Add a server block listening on port 80 that returns a redirect status code:
```nginx
server {
    listen 80;
    server_name example.com;
    return 301 https://$host$request_uri;
}
```

#### 15. What is the difference between `/etc/nginx/sites-available/` and `/etc/nginx/sites-enabled/`?
* `sites-available` holds all server block configuration files, whether they are active or not.
* `sites-enabled` holds symlinks to files in `sites-available`. Nginx only reads active configurations linked inside `sites-enabled`.

#### 16. What is the role of `try_files` in Nginx?
It searches for files in a specified order under the document root. If it doesn't find the file, it defaults to redirecting or returning a fallback code:
```nginx
try_files $uri $uri/ /index.html =404;
```
*(Commonly used in Single Page Applications like React).*

#### 17. Explain Nginx caching and why it is used.
Nginx can cache responses from upstream servers on the host disk. If subsequent requests match, Nginx serves the cached response directly, reducing backend load and response times.

#### 18. What is HTTP/2 and how do you enable it in Nginx?
A newer version of the HTTP protocol that supports multiplexing multiple requests over a single TCP connection, reducing page load latency. Enable it by adding `http2` to the listen directive: `listen 443 ssl http2;`.

#### 19. What does the directive `client_max_body_size` do?
Defines the maximum allowed size of the client request body (e.g. for file uploads). If a request exceeds this size, Nginx returns a `413 Request Entity Too Large` error.

#### 20. How does Nginx serve static content efficiently?
It uses the `sendfile` system call, which copies data directly from the disk file descriptor to the network socket descriptor within the kernel space, bypassing the user space memory copy step.

#### 21. What is Gzip compression in Nginx?
A module that compresses HTTP responses (HTML, CSS, JS) before sending them to the client, reducing bandwidth usage and page load times.

#### 22. What does the `location` block do?
Defines how Nginx routes requests based on the URI path in the request.

#### 23. What is the evaluation priority order for Nginx location blocks?
1. Exact matches (`=`).
2. Preferential prefix matches (`^~`).
3. Case-sensitive regex matches (`~`) and case-insensitive regex matches (`~*`).
4. General prefix matches (no modifier, e.g. `/`).

#### 24. What does the directive `root` do vs `alias`?
* `root` appends the location path to the root path to search for files (e.g., `/static/` with root `/var/www` searches `/var/www/static/`).
* `alias` replaces the location path with the alias path (e.g., `/static/` with alias `/var/www/` searches `/var/www/`).

#### 25. Explain the `upstream` block in Nginx.
A directive that defines a logical pool of backend servers that Nginx can distribute requests to.

---

## 🛠️ Section 2: Advanced Configurations & Diagnostics (26–50+)

#### 26. What does a "502 Bad Gateway" error indicate in Nginx error logs?
Nginx acted as a proxy but could not connect to the upstream server, or the upstream server crashed/returned an invalid response.

#### 27. What does a "504 Gateway Timeout" indicate?
Nginx successfully connected to the upstream backend, but the backend did not return a response within the configured proxy timeout window.

#### 28. How do you configure Nginx timeout settings?
Configure directives under the `http`, `server`, or `location` blocks:
```nginx
proxy_read_timeout 60s;
proxy_connect_timeout 60s;
```

#### 29. What is Rate Limiting in Nginx and how do you configure it?
A feature that limits the rate of incoming requests from a single client IP to protect against DDoS or brute-force attacks. Configured using `limit_req_zone` and `limit_req` directives.

#### 30. Explain what a buffer overflow attack is on Nginx and how to prevent it.
An attack where clients send huge headers or bodies to consume memory. Prevent it by limiting buffer sizes:
```nginx
client_body_buffer_size 10K;
client_header_buffer_size 1k;
```

#### 31. What is the `ngx_http_stub_status_module` used for?
Provides access to basic status metrics of Nginx, showing active connections, accepted/handled requests, and reading/writing states.

#### 32. How do you secure Nginx using SSL protocols?
Configure `ssl_protocols` to only allow TLS 1.2 and TLS 1.3, disabling old, insecure protocols like SSLv3, TLS 1.0, and TLS 1.1.

#### 33. What is SNI (Server Name Indication) in Nginx?
An extension to TLS that allows a client to specify the hostname it is trying to connect to at the start of the TLS handshake, letting Nginx serve the correct SSL certificate for multiple domains hosted on a single IP.

#### 34. What is a wildcard certificate?
An SSL certificate that protects a domain and multiple subdomains (e.g., `*.example.com`).

#### 35. Explain how Nginx handles Keep-Alive connections.
Allows the TCP connection to remain open for a set time (e.g., `keepalive_timeout 65;`), letting clients send subsequent requests over the same connection without repeating the TCP handshake.

#### 36. What is the difference between a forward proxy and a reverse proxy?
* A forward proxy helps clients access external resources (shielding the client).
* A reverse proxy helps backend servers receive external requests (shielding the server).

#### 37. What is Nginx FastCGI?
A module that allows Nginx to interface with dynamic application servers that use FastCGI protocol (like PHP-FPM).

#### 38. How do you configure custom logs in Nginx?
Define the log format using `log_format` and apply it to an access log:
```nginx
access_log /var/log/nginx/custom.log custom_format;
```

#### 39. What does the `rewrite` directive do in Nginx?
Modifies the client's request URI path using regular expressions and can trigger redirects or internal evaluations.

#### 40. What is the difference between `last` and `break` flags in rewrite rules?
* `last` terminates the current rewrite rules and starts a new search for a matching location block.
* `break` terminates the current rewrite rules but stays in the current location block.

#### 41. How do you implement basic authentication in Nginx?
Use `auth_basic` and point to an encrypted password file created with `htpasswd`:
```nginx
auth_basic "Restricted Area";
auth_basic_user_file /etc/nginx/.htpasswd;
```

#### 42. Explain CORS and how to enable it in Nginx.
Cross-Origin Resource Sharing. Enable it by adding headers to the response block:
```nginx
add_header 'Access-Control-Allow-Origin' '*';
```

#### 43. What is the `autoindex` directive?
When enabled (`autoindex on;`), Nginx lists the files in a directory if no index file (like `index.html`) is found in the path.

#### 44. What is connection queuing in Nginx?
Configuring `backlog` in the listen directive to determine how many pending connections the OS kernel can queue up when Nginx is busy.

#### 45. What is the `deny` directive used for?
Blocks access to specific IP ranges or all IP addresses: `deny 192.168.1.1;`.

#### 46. What does `proxy_next_upstream` do?
Defines in what cases Nginx should pass a request to the next server in the upstream pool (e.g., if the first server timed out or returned a 502).

#### 47. Explain what a configuration block inheritance is.
Nginx configurations inherit rules hierarchically: `http` rules apply to all servers, `server` rules apply to all locations inside that server, unless explicitly overridden.

#### 48. What is the default port Nginx binds to?
Port 80 for HTTP and port 443 for HTTPS.

#### 50. How do you stop Nginx immediately?
Run `nginx -s stop` or `systemctl stop nginx`.
