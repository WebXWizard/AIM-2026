# 🐳 Module 03: Docker & Containerization

---

## 1. What is it?
Docker is an open-source platform that automates the deployment of applications inside lightweight, portable, self-sufficient containers. A **container** wraps application code, dependencies, runtimes, and system configurations into a single image that runs consistently across any hardware hosting the Docker engine.

---

## 2. Why is it used?
* **Consistency:** Eliminates environment drift. If it runs in Docker locally, it will run exactly the same way in AWS production.
* **Kernel Sharing:** Unlike Virtual Machines (VMs) which require an entire guest operating system, containers share the host operating system kernel via Linux Namespaces and Cgroups, resulting in instant boots and tiny memory footprints.
* **Process Isolation:** Protects application runtimes from conflicting with other workloads sharing the same server.
* **Scalability:** Very easy to spin up, destroy, scale up, or scale down containers in seconds.

---

## 3. Real-world Examples
* **Database Isolation:** Spin up a PostgreSQL or Redis instance instantly for local testing without installing system-level databases.
* **Microservices Architecture:** Running 50 distinct microservices written in different languages (Python, Go, Node.js) on a single physical host without dependency conflicts.

---

## 4. Important Commands
| Command | Class | Description | Example |
| :--- | :--- | :--- | :--- |
| `docker build` | Images | Compile an image from a Dockerfile | `docker build -t app:v1.0 .` |
| `docker run` | Containers | Create and start a container from an image | `docker run -d -p 80:8080 app:v1.0` |
| `docker ps` | Monitoring | List all active running containers | `docker ps -a` |
| `docker logs` | Monitoring | Output console output logs of a container | `docker logs -f <container-id>` |
| `docker exec` | Control | Open interactive shell inside a running container | `docker exec -it web-container sh` |
| `docker stop` | Control | Gracefully stop running container | `docker stop web-container` |
| `docker rm` | Cleanup | Delete a stopped container | `docker rm web-container` |
| `docker rmi` | Cleanup | Delete a local image | `docker rmi app:v1.0` |
| `docker volume` | Storage | Manage persistent storage volumes | `docker volume create db_data` |
| `docker-compose up`| Compose | Deploy a multi-container stack from YAML | `docker-compose up -d` |

---

## 5. Interview Questions
### Q1: What is the difference between a Virtual Machine and a Container?
* **Virtual Machine (VM)**: Runs on a Hypervisor (like VMware, VirtualBox). Each VM contains a full copy of a Guest OS, virtual device drivers, and applications, consuming gigabytes of RAM and taking minutes to boot.
* **Container**: Runs on the host OS kernel via the Docker Engine. It shares the host kernel, isolates processes using Namespaces (for network, mount, user segregation) and Cgroups (for resource limits), boots in seconds, and occupies megabytes of memory.

### Q2: What is the difference between `CMD` and `ENTRYPOINT`?
* **`ENTRYPOINT`** sets the default command that runs when a container starts. It is not easily overridden.
* **`CMD`** sets default parameters or commands. If you run the container with extra arguments (e.g. `docker run my-image bash`), those arguments will overwrite `CMD`, but they will be appended as arguments to `ENTRYPOINT`.

### Q3: What is a multi-stage Docker build, and why is it used?
* It is a Dockerfile configuration that uses multiple `FROM` statements. It allows compiling or building the application in an initial stage (which includes compilers, SDKs, and build dependencies), and then copying *only* the compiled binaries or output build files into a second, minimal production-ready stage (like Alpine). This keeps the final production image extremely small and secure.

---

## 6. Hands-on Lab: Writing an Optimized Dockerfile
Let's build an optimized Dockerfile for a Node.js API:
1. Create a `Dockerfile`:
   ```dockerfile
   # Stage 1: Build & compilation
   FROM node:18-alpine AS builder
   WORKDIR /app
   COPY package*.json ./
   RUN npm install
   COPY . .
   # Run compilation/build steps if any

   # Stage 2: Production release
   FROM node:18-alpine
   WORKDIR /app
   COPY package*.json ./
   # Install only production dependencies
   RUN npm install --only=production
   # Copy built files from builder stage
   COPY --from=builder /app ./
   
   USER node
   EXPOSE 3000
   CMD ["node", "app.js"]
   ```

---

## 7. Common Mistakes
* **Hardcoding Secrets:** Storing database passwords or API keys in the Dockerfile `ENV` directives. These secrets are saved inside the image layers and can be retrieved by anyone with image access. Pass variables at runtime using `-e` or container orchestration secret mounts.
* **Failing to use `.dockerignore`:** Copying massive `node_modules` or local log files directly into the build context, bloating the image size.

---

## 8. Troubleshooting: Port Mapping Failure
If you run a container but cannot access the web app on `http://localhost:8080`:
1. Verify the container is actually running: `docker ps`.
2. Inspect the port mappings: check if the host port matches the container port in your run command (`-p <host_port>:<container_port>`).
3. Verify that the application inside the container is binding to `0.0.0.0` (all interfaces) rather than `127.0.0.1` (localhost internal to the container).
4. Run `docker logs <container-id>` to check for app startup crashes.

---

## 9. Mini Project: Node.js + Redis Cache Compose
Create a two-tier Docker Compose environment:
`docker-compose.yml`
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8080:3000"
    environment:
      - REDIS_URL=redis://cache:6379
    depends_on:
      - cache

  cache:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

---

## 10. Resume Points
* "Containerized legacy monolothic applications using multi-stage Docker builds, reducing final production image footprint by 65%."
* "Orchestrated multi-container applications (Node.js/Redis/PostgreSQL) using Docker Compose, designing custom isolated networks."
