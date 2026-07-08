# 💻 Chapter 9 Projects: Routing Separation & static caching

This document details a mini project (Static & Dynamic Routing Separation) and an assignment (Static Files Caching configuration).

---

## 🚀 Mini Project: Separating Static and Dynamic Routing (Reverse Proxy)

### Objective
Configure Nginx to serve static files (HTML, CSS, images) directly from disk, while proxying all dynamic API calls matching the `/api` path to a backend Node.js process running on port 3000.

### Directory Layout
```text
/var/www/my-app/ (Application document root)
├── index.html
└── static/
    ├── style.css
    └── logo.png
```

### Server Block Configuration (`/etc/nginx/sites-available/routing-app.conf`)
Save this file as `routing-app.conf`:

```nginx
server {
    listen 80;
    server_name my-app.local;
    root /var/www/my-app;
    index index.html;

    # 1. Route Static Site Entry
    location / {
        try_files $uri $uri/ =404;
    }
    # Line Explanation: Attempts to serve the request as a physical file on disk first, returning 404 if not found.

    # 2. Route Static Assets Folder
    location /static/ {
        alias /var/www/my-app/static/;
        # Line Explanation: Maps requests starting with /static/ directly to the physical storage folder on disk.
    }

    # 3. Route Dynamic API calls to Backend Process
    location /api/ {
        proxy_pass http://127.0.0.1:3000;
        # Line Explanation: Intercepts requests starting with /api/ and proxies them to the backend server.

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Installation Steps
1. Create the directories and dummy files:
   ```bash
   sudo mkdir -p /var/www/my-app/static
   echo "<h1>Static Homepage</h1>" | sudo tee /var/www/my-app/index.html
   echo "body { background: #000; }" | sudo tee /var/www/my-app/static/style.css
   ```
2. Link the configuration file:
   ```bash
   sudo ln -s /etc/nginx/sites-available/routing-app.conf /etc/nginx/sites-enabled/
   sudo nginx -t && sudo nginx -s reload
   ```
3. Run a query:
   * `curl http://my-app.local/static/style.css` resolves local files.
   * `curl http://my-app.local/api/users` redirects to port 3000.

---

## 📝 Assignment: Configuring Cache-Control Headers for Static Assets

### Task Description
Update the previous virtual host configuration file to configure browser caching for static assets:
1.  Target location paths matching images, CSS, and JS extensions using regex: `~* \.(jpg|jpeg|png|gif|css|js)$`.
2.  Set Cache-Control header duration to **7 days** (`expires 7d`).
3.  Add an Nginx log override to prevent caching request matches from logging to the access log (`access_log off`).
4.  Test the configuration using curl and verify the `Cache-Control` and `Expires` headers are present in the response headers.

### Submission Guidelines
Submit your Nginx regex location block code, and paste the `curl -I` stdout response headers confirming caching activation.
```
