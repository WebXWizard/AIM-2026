# 💻 Chapter 4 Projects: Container Packaging & Persistent Volumes

This document details a mini project (Packaging a Static Web App) and an assignment (Persistent Volumes Management).

---

## 🚀 Mini Project: Packaging a Static Website in Nginx

### Objective
Create a custom Dockerfile to package a static HTML/CSS web portfolio application inside a lightweight Nginx container, configured to run as a non-root user.

### Project Files

#### 1. Create directory layout
```bash
mkdir -p /tmp/static-project/html
cd /tmp/static-project
```

#### 2. Create the web app files
Create `/tmp/static-project/html/index.html`:
```html
<!DOCTYPE html>
<html>
<head>
    <title>DevOps Portfolio</title>
    <style>
        body { font-family: sans-serif; background: #222; color: #fff; text-align: center; margin-top: 100px; }
        h1 { color: #00ffff; }
    </style>
</head>
<body>
    <h1>Welcome to My DevOps Portfolio</h1>
    <p>Containerized successfully using Nginx and Docker.</p>
</body>
</html>
```

#### 3. Create the Dockerfile
Create `/tmp/static-project/Dockerfile`:
```dockerfile
FROM nginx:alpine

# Copy static html files to Nginx document root
COPY html/ /usr/share/nginx/html/

# Modify Nginx configuration to run as non-root user
RUN chmod -R g+w /var/cache/nginx /var/run /var/log/nginx

EXPOSE 8080

# Override default listening port to 8080 (non-root port)
RUN sed -i 's/listen\(.*\)80;/listen 8080;/' /etc/nginx/conf.d/default.conf

# Run as standard nginx user
USER nginx
```

### Build & Run Instructions
1. Build the image:
   ```bash
   docker build -t web-portfolio:v1.0 .
   ```
2. Run the container:
   ```bash
   docker run -d -p 8080:8080 --name portfolio web-portfolio:v1.0
   ```
3. Open browser or run curl to verify:
   ```bash
   curl http://localhost:8080
   ```

---

## 📝 Assignment: Database Persistence Validation

### Task Description
Create a multi-container Docker Compose file (`docker-compose.yml`) containing:
1.  A PostgreSQL database container.
2.  A volume named `postgres_backup` mounted to `/var/lib/postgresql/data`.
3.  Execute a query to insert sample database records.
4.  Run `docker compose down` to destroy the container stack.
5.  Re-run `docker compose up -d` and write a validation query showing that all records remain intact, verifying volume persistence.

### Submission Guidelines
Submit the `docker-compose.yml` file code and paste the terminal execution command logs confirming database record persistence.
