# 🐳 Module 04: Docker & Containerization (1-Year Mastery)

---

## 1. Concept Explanation
Docker is an open-source platform that containerizes applications. A **container** packages code, runtimes, dependencies, libraries, and configurations into a portable image that runs on any host machine running the Docker engine. Containers isolate processes in user-space, sharing the underlying host OS kernel.

---

## 2. Architecture
Docker utilizes a client-server architecture. The Client communicates with the Docker Daemon, which builds, runs, and distributes containers:

```
+------------------+      REST API      +-----------------------+
|  Docker Client   | =================> |     Docker Daemon     |
| (build, run, ps) |                    | (Images, Containers)  |
+------------------+                    +-----------+-----------+
                                                    |
                                                    v Pulls/Pushes
                                        +-----------+-----------+
                                        |    Docker Registry    |
                                        | (Docker Hub, ECR)     |
                                        +-----------------------+
```

---

## 3. Hands-on Practical
### Key Commands
```bash
docker build -t app:v1.0 .   # Compile image from Dockerfile
docker run -d -p 80:80 app   # Run container in detached mode
docker ps -a                 # List active and stopped containers
docker logs -f <container>   # Stream container console logs
docker exec -it <name> sh    # Open interactive shell in container
docker inspect <container>   # Query low-level JSON configuration
```

---

## 4. Production Scenario
### Incident: "Docker container exited immediately after launch."
* **Investigation:**
  1. Check the container status and exit code: `docker ps -a`.
  2. Read stderr output logs: `docker logs <container-id>`.
  3. Verify the Dockerfile execution command. Docker containers need a foreground process running (like `nginx -g 'daemon off;'` or `python app.py`) to remain active. If the startup script exits or runs in the background, the container exits immediately.
  4. Run the container interactively to investigate: `docker run -it --entrypoint sh <image_name>`.

---

## 5. Interview Preparation
### Q1: Difference between COPY and ADD in a Dockerfile?
* `COPY` is used to copy local files/directories from the host machine into the container image.
* `ADD` does the same, but also allows copying files from remote URL paths and automatically extracts zipped tar files into the target container directory. `COPY` is preferred for general file transfers.

### Q2: What are the Docker Networking Types?
* **bridge (Default):** Creates an isolated virtual network on the host. Containers on the same bridge can communicate with each other.
* **host:** Removes network isolation between the container and the host. The container uses the host system's IP and ports directly.
* **none:** Disables all networking for the container.
* **overlay:** Enables communication between containers running on different hosts (used in Swarm and Kubernetes).

---

## 6. Resume Preparation
* **Resume Point:** "Containerized legacy applications using multi-stage Docker builds, reducing image sizes by 60% and securing container runtimes."
* **Project Idea:** Docker Compose template running a secure, network-isolated backend API and database cluster.

---

## 7. Common Mistakes
* **Running as Root:** Running the application container as root by default. If the container is compromised, the attacker could exploit host vulnerabilities. Always create and use a non-root user.
* **Hardcoding configurations:** Saving passwords or API keys inside the image layers. Pass configurations at runtime using environment variables.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Monitor container resource utilization (CPU, RAM, network, disk) using cAdvisor and Prometheus.
* **Security:** Use minimal base images (like Alpine). Scan images for vulnerabilities using Trivy or Docker Scout.
* **Scalability & HA:** Keep containers stateless to allow scaling up instances across multiple nodes using orchestration engines.

---

## 9. Mini Project: Multi-Stage App
Create a multi-stage Dockerfile for a Node application:
`Dockerfile`
```dockerfile
# Stage 1: Build
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .

# Stage 2: Runtime
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY --from=builder /app/node_modules ./node_modules
COPY . .
USER node
EXPOSE 3000
CMD ["node", "app.js"]
```

---

## 10. Cheat Sheet
* `docker system prune -af`: Wipe unused volumes, networks, and images.
* `docker network ls`: List virtual network interfaces.
* `docker volume prune`: Clean unused persistent directories.
