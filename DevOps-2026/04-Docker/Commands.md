# 💻 Docker Commands & Configuration Files Deep Dive

This document covers essential Docker CLI commands (with syntax, options, and production examples) and explains Dockerfile and Docker Compose configurations line-by-line.

---

## 1. Docker Configuration Files Explained

### A. The Production Dockerfile (`Dockerfile`)

This file contains declarations to compile and package a Node.js application into a secure, minimal container image.

```dockerfile
# Stage 1: Build & Compile
FROM node:18-alpine AS builder
# Line Explanation: Sets the base image to alpine-packaged Node.js v18, providing a lightweight (~170MB) starting layer.

WORKDIR /usr/src/app
# Line Explanation: Sets the default working directory path inside the image. Subsequent commands run here.

COPY package*.json ./
# Line Explanation: Copies package definition files first to leverage Docker build cache for npm dependencies.

RUN npm ci
# Line Explanation: Executes npm clean install, installing dependencies exactly as specified in package-lock.json.

COPY . .
# Line Explanation: Copies the remaining application source files into the working directory.

# Stage 2: Final Minimal Runtime
FROM node:18-alpine
# Line Explanation: Starts a fresh stage using a clean base, dropping build-essential tools.

WORKDIR /usr/src/app

COPY package*.json ./
RUN npm ci --only=production
# Line Explanation: Installs only production dependencies, excluding development packages like test libraries.

COPY --from=builder /usr/src/app/dist ./dist
# Line Explanation: Copies only the compiled build files from the builder stage, reducing the final image size.

USER node
# Line Explanation: Drops root privileges. The container process runs as the unprivileged user "node" for security.

EXPOSE 3000
# Line Explanation: Declares that the container process listens on port 3000 at runtime.

ENV NODE_ENV=production
# Line Explanation: Sets environment variables inside the container environment.

CMD ["node", "dist/app.js"]
# Line Explanation: Defines the default command that runs when the container is booted.
```

### B. Docker Compose Stack Configuration (`docker-compose.yml`)

This file configures a multi-container environment (Node.js App and MongoDB database).

```yaml
version: '3.8'
# Line Explanation: Specifies the version of the Docker Compose schema format to parse.

services:
  database:
    image: mongo:6.0
    # Line Explanation: Specifies the Docker Hub image to download and run for the database.

    container_name: production_db
    # Line Explanation: Assigns a fixed, human-readable container name instead of a random hash.

    restart: unless-stopped
    # Line Explanation: Directs Docker daemon to restart the container automatically if it crashes or if the host reboots.

    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: secretpassword
    # Line Explanation: Sets environment variables used by the database image to configure root credentials.

    volumes:
      - mongo_data:/data/db
    # Line Explanation: Mounts a named storage volume to persist database files across container lifecycles.

    networks:
      - internal_net
    # Line Explanation: Places this container on a private virtual network.

  api:
    build:
      context: .
      dockerfile: Dockerfile
    # Line Explanation: Instructs compose to compile the image locally using the Dockerfile in the current directory.

    container_name: production_api
    depends_on:
      - database
    # Line Explanation: Configures boot order. Compose starts the database service before starting the api.

    ports:
      - "80:3000"
    # Line Explanation: Maps port 80 on the host to port 3000 inside the API container.

    networks:
      - internal_net

volumes:
  mongo_data:
    driver: local
# Line Explanation: Provisions a persistent local volume managed by Docker.

networks:
  internal_net:
    driver: bridge
# Line Explanation: Creates an isolated bridge network, enabling container communication via container names.
```

---

## 2. Command Reference Guide

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Lifecycle & Management

#### 1. `docker run` (Create & Start a Container)
* **Syntax**: `docker run [options] <image> [command]`
* **Common Options**:
  * `-d`: Run in detached mode (background daemon).
  * `-p <host_port>:<container_port>`: Map host port to container port.
  * `-v <volume_name>:<container_path>`: Mount a volume to persist data.
  * `--name <name>`: Assign a custom container name.
* **Command Example**:
  ```bash
  docker run -d -p 80:3000 --name web_app node-app:v1.0
  ```
* **Production Use Case**: Deploying backend application runtimes in containerized background processes.

#### 2. `docker exec` (Run Commands in a Running Container)
* **Syntax**: `docker exec [options] <container_name> <command>`
* **Common Options**:
  * `-it`: Open an interactive terminal session (`-i` interactive, `-t` tty).
* **Command Example**:
  ```bash
  docker exec -it production_db mongosh -u admin -p secretpassword
  ```
* **Production Use Case**: Accessing database container consoles to perform quick administrative tasks.

---

### B. Diagnostics & Cleanup

#### 3. `docker logs` (View Container Output Logs)
* **Syntax**: `docker logs [options] <container>`
* **Common Options**:
  * `-f`: Stream/follow output logs in real-time.
  * `--tail <n>`: Show only the last `n` log lines.
* **Command Example**:
  ```bash
  docker logs -f --tail 100 production_api
  ```
* **Production Use Case**: Auditing application stdout/stderr logs to troubleshoot runtime bugs or trace stack exceptions.

#### 4. `docker system prune` (Reclaim Disk Space)
* **Syntax**: `docker system prune [options]`
* **Common Options**:
  * `-a`: Delete all unused images (not just dangling ones), stopped containers, and cache.
  * `--volumes`: Include unused volumes in cleanup.
* **Command Example**:
  ```bash
  docker system prune -a --volumes -f
  ```
* **Production Use Case**: Running weekly automation cleanup cron jobs on host servers to prune unused images and free up disk space.
