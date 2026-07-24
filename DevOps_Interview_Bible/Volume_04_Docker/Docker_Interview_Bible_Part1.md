# 📘 DevOps Interview Bible - Volume 4: Docker (Part 1: Q1 to Q50)

> **Domain:** Docker Engine Architecture, Containers vs VMs, Dockerfile Best Practices, Image Layers & Lifecycle  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** Questions 1 - 50

---

## 📑 Table of Contents (Part 1)
- [Section 1: Containers vs Virtual Machines & Docker Fundamentals (Q1 - Q12)](#section-1-containers-vs-virtual-machines--docker-fundamentals-q1---q12)
- [Section 2: Docker Engine Architecture & Components (Q13 - Q22)](#section-2-docker-engine-architecture--components-q13---q22)
- [Section 3: Dockerfiles, Multi-Stage Builds & Optimization (Q23 - Q38)](#section-3-dockerfiles-multi-stage-builds--optimization-q23---q38)
- [Section 4: Container Lifecycle & CLI Commands (Q39 - Q50)](#section-4-container-lifecycle--cli-commands-q39---q50)

---

## Section 1: Containers vs Virtual Machines & Docker Fundamentals (Q1 - Q12)

### Q1: What is Docker and why is it revolutionary for DevOps?
**Answer:**
Docker is an open-source containerization platform that allows developers to package an application along with all its dependencies, libraries, and configuration files into a standardized, portable **Container**.
It eliminates the classic *"It works on my machine"* problem by ensuring the exact same container image runs identically across Developer laptops, Staging environments, and AWS Cloud Production servers.

---

### Q2: Compare Containers vs Virtual Machines (VMs) in detail.
**Answer:**

```text
VIRTUAL MACHINES (Hypervisor-Based)            CONTAINERS (OS Kernel Sharing)

+-------------------------------------+        +-------------------------------------+
|  App A   |  App B   |  App C        |        |  App A   |  App B   |  App C        |
| Libs/Bin | Libs/Bin | Libs/Bin      |        | Libs/Bin | Libs/Bin | Libs/Bin      |
| Guest OS | Guest OS | Guest OS      |        +-------------------------------------+
+-------------------------------------+        |          Docker Engine              |
|        Hypervisor (Type 1/2)        |        +-------------------------------------+
+-------------------------------------+        |       Host OS (Shared Kernel)       |
|          Host Hardware              |        |          Host Hardware              |
+-------------------------------------+        +-------------------------------------+
```

| Feature | Virtual Machines (VMs) | Docker Containers |
| :--- | :--- | :--- |
| **Architecture** | Virtualizes hardware via Hypervisor | Shares host OS Kernel using Namespaces & Cgroups |
| **Guest OS** | Requires complete Guest OS per VM (GBs) | **No Guest OS** (MBs in size) |
| **Startup Time** | Minutes (Boots OS) | Milliseconds to seconds |
| **Resource Overhead**| High RAM and CPU reservation | Extremely lightweight, minimal overhead |
| **Isolation** | Hardware-level hypervisor isolation (Safer)| Process-level namespace isolation |

---

### Q3: What Linux Kernel features make Docker containers possible?
**Answer:**
Docker containers are built on 2 core Linux kernel primitives:

1. **Namespaces (Isolation):** Provides process isolation so a container sees only its own resources.
   * `PID`: Process isolation.
   * `NET`: Network interfaces and routing isolation.
   * `MNT`: Mount point file system isolation.
   * `IPC`: Inter-process communication isolation.
   * `UTS`: Hostname isolation.
   * `USER`: User and Group ID mapping.
2. **Cgroups (Control Groups - Resource Limits):** Limits, measures, and throttles resource usage (CPU cores, RAM, Disk I/O) per container.

---

### Q4: What is container copy-on-write (CoW) union file system?
**Answer:**
Docker uses Union File Systems (like **Overlay2**). An image consists of multiple **read-only layers**.
When a container is started, Docker adds a single thin **read-write Container Layer** on top.
If a container modifies a file present in a lower read-only layer, the file is copied up to the top read-write layer before modification (**Copy-on-Write**).

---

### Q5: What is the difference between Docker Image and Docker Container?
**Answer:**
* **Docker Image:** An immutable, read-only template containing application code, runtime libraries, and environment settings (The blueprint).
* **Docker Container:** A running, runnable instance of a Docker image with an active top read-write layer.

---

### Q6: What is Open Container Initiative (OCI)?
**Answer:**
OCI is an open governance structure that defines industry standards for container formats and runtimes:
* **Image-spec:** Standard format for container images.
* **Runtime-spec:** Standard specification for running containers (`runc`).

---

### Q7: What is `runc` and `containerd`?
**Answer:**
* **`containerd`:** A high-level container daemon managing container lifecycle (pulling images, pushing images, network management).
* **`runc`:** A low-level OCI-compliant lightweight CLI tool that directly interacts with Linux kernel namespaces and cgroups to spawn the actual container process.

---

### Q8: What happens when you run `docker run -p 80:80 nginx` under the hood?
**Answer:**
1. Docker CLI sends API request to `dockerd` (Docker Daemon).
2. `dockerd` passes request to `containerd`.
3. `containerd` checks local storage for `nginx` image; if missing, pulls it from Docker Hub.
4. `containerd` unpacks read-only image layers into Overlay2 filesystem.
5. `containerd` invokes `runc` to create Linux namespaces, cgroups, and network interfaces.
6. `dockerd` inserts `iptables` rules for Port 80 forwarding.
7. Container PID 1 starts executing Nginx binary.

---

### Q9: What is Docker Desktop vs Docker Engine?
**Answer:**
* **Docker Engine:** The native Linux background daemon (`dockerd`), CLI, and API.
* **Docker Desktop:** GUI application for Windows/Mac that runs a lightweight Linux VM under the hood (via WSL2 or Hyper-V) to execute Docker Engine seamlessly.

---

### Q10: What is Docker Hub and Private Container Registries?
**Answer:**
A Container Registry stores and distributes Docker images.
* **Public:** Docker Hub, GitHub Container Registry (`ghcr.io`).
* **Private Cloud Registries:** AWS ECR (Elastic Container Registry), Azure ACR, Google GAR.

---

### Q11: What is Rootless Docker and why is it important for security?
**Answer:**
By default, `dockerd` daemon runs as `root`, meaning container breakouts could potentially gain host root access. **Rootless Docker** runs `dockerd` and containers inside an unprivileged user namespace, mitigating host compromise risks.

---

### Q12: Why should you never run a Database directly in a container without volumes?
**Answer:**
Container read-write layers are ephemeral. When a container crashes or is deleted, all data written inside the container layer is **permanently destroyed**. Persistent data must be written to **Docker Named Volumes**.

---

## Section 2: Docker Engine Architecture & Components (Q13 - Q22)

### Q13: Explain the Docker Client-Server Architecture.
**Answer:**

```text
[ Docker CLI (client) ] ---(REST API / Unix Socket /var/run/docker.sock)---> [ Docker Daemon (dockerd) ]
                                                                                   |
                                                                       +-----------+-----------+
                                                                       |                       |
                                                                       v                       v
                                                               [ Local Image Cache ]   [ containerd / runc ]
```

---

### Q14: What is `/var/run/docker.sock` and what is the security vulnerability of mounting it inside a container?
**Answer:**
`/var/run/docker.sock` is the Unix domain socket used by the Docker CLI to communicate with the Docker Daemon (`dockerd`).

**Security Risk:** If you mount `/var/run/docker.sock` inside a container (e.g., `docker run -v /var/run/docker.sock:/var/run/docker.sock`), that container effectively has **complete root control over the host OS**, allowing it to spawn privileged containers or wipe host disks!

---

### Q15: Where does Docker store images and container data on Linux?
**Answer:**
Default directory: `/var/lib/docker/`

* `/var/lib/docker/overlay2/`: Image and container storage layers.
* `/var/lib/docker/volumes/`: Docker named volumes.
* `/var/lib/docker/containers/`: Container JSON logs and configuration.

---

### Q16: How do you change the default Docker storage location to a different disk partition?
**Answer:**
Edit `/etc/docker/daemon.json`:

```json
{
  "data-root": "/mnt/fast-nvme/docker"
}
```
Then restart daemon: `sudo systemctl restart docker`.

---

### Q17: What is Overlay2 Storage Driver?
**Answer:**
Overlay2 is the default Linux storage driver for Docker. It merges a lower read-only directory (`lowerdir`), a upper read-write directory (`upperdir`), and presents a unified merged view (`merged`) to the container.

---

### Q18: What is Docker BuildKit and why should you enable it?
**Answer:**
BuildKit is the modern parallel build engine for Docker.
* **Benefits:** Parallel layer building, build cache mounting (`RUN --mount=type=cache`), secret mounting (`RUN --mount=type=secret`), and significantly smaller build logs.

```bash
export DOCKER_BUILDKIT=1
docker build .
```

---

### Q19: What is `dangling` images and how do you clean them?
**Answer:**
Dangling images are untagged `<none>:<none>` image layers left behind when building new versions of an image.

```bash
# Delete all dangling images
docker image prune

# Delete all unused images, stopped containers, and networks
docker system prune -af --volumes
```

---

### Q20: What is Docker Context?
**Answer:**
`docker context` allows managing multiple remote Docker Engines (e.g. staging server over SSH) directly from your local terminal.

```bash
docker context create staging --docker "host=ssh://deployer@staging.aws.com"
docker context use staging
```

---

### Q21: How do you inspect low-level container JSON details?
**Answer:**
```bash
# Get Container IP address
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' my-container
```

---

### Q22: What is `docker init`?
**Answer:**
A built-in command (`docker init`) that automatically generates a recommended `Dockerfile`, `docker-compose.yml`, and `.dockerignore` for your project stack.

---

## Section 3: Dockerfiles, Multi-Stage Builds & Optimization (Q23 - Q38)

### Q23: What is the difference between `CMD` and `ENTRYPOINT` in a Dockerfile?
**Answer:**

* **`ENTRYPOINT`:** Sets the immutable main command that ALWAYS runs when the container starts.
* **`CMD`:** Sets default arguments passed to `ENTRYPOINT`. Can be overridden easily from CLI.

```dockerfile
# Best Practice Combination:
ENTRYPOINT ["python3", "app.py"]
CMD ["--port", "8080"]
```
*If user runs `docker run myimage --port 9090`, `CMD` is replaced, executing `python3 app.py --port 9090`.*

---

### Q24: What is the difference between Exec form and Shell form in Dockerfile?
**Answer:**
* **Exec Form (RECOMMENDED):** `CMD ["node", "server.js"]`
  * Executes binary directly. Runs as **PID 1**, enabling proper reception of `SIGTERM` signals.
* **Shell Form (AVOID):** `CMD node server.js`
  * Wraps command inside `/bin/sh -c node server.js`. Node runs as child of shell, ignoring `SIGTERM` signals.

---

### Q25: What is a Multi-Stage Docker Build and why is it vital for Production?
**Answer:**
Multi-stage builds allow using multiple `FROM` instructions in a single Dockerfile. You compile code in a heavy **Builder Stage** (with compilers/SDKs), and copy ONLY final compiled binaries into a tiny **Production Runtime Stage**.

```dockerfile
# Stage 1: Build Stage
FROM golang:1.20-alpine AS builder
WORKDIR /app
COPY . .
RUN go build -o server main.go

# Stage 2: Production Stage (Tiny Image)
FROM alpine:3.18
WORKDIR /app
COPY --from=builder /app/server .
EXPOSE 8080
CMD ["./server"]
```
*Result: Image size shrinks from 800MB to **15MB**!*

---

### Q26: What is the difference between `COPY` and `ADD` instructions?
**Answer:**
* **`COPY` (RECOMMENDED):** Simple local file copying from host to container. Transparent and safe.
* **`ADD`:** Copies local files, BUT ALSO auto-extracts compressed `.tar.gz` archives and supports pulling files directly from remote URLs.

---

### Q27: How does Docker Layer Caching work and how do you optimize it?
**Answer:**
Docker caches each layer in a Dockerfile. If a layer's code/file changes, that layer and **ALL subsequent layers** are invalidated and rebuilt.

**Optimization Golden Rule:** Put infrequently changing commands (like installing OS dependencies and npm packages) BEFORE frequently changing source code (`COPY . .`).

```dockerfile
# GOOD OPTIMIZED ORDER:
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./   # 1. Copy dependencies first
RUN npm install          # 2. Cached unless package.json changes!
COPY . .                 # 3. Copy app source code last
CMD ["node", "server.js"]
```

---

### Q28: What is `.dockerignore` and why is it important?
**Answer:**
`.dockerignore` excludes unnecessary local files (like `.git`, `node_modules`, `.env`, build logs) from being sent in the build context to Docker daemon, making builds faster and smaller.

---

### Q29: Why should you NEVER run containerized applications as `root` user?
**Answer:**
By default, Docker containers run as `root` user. If a security vulnerability occurs in your application, an attacker gaining remote code execution inside the container possesses `root` privileges.

**Remediation in Dockerfile:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY . .
# Switch to non-root user
USER node
CMD ["node", "server.js"]
```

---

### Q30: Explain `WORKDIR`, `EXPOSE`, and `ENV` in a Dockerfile.
**Answer:**
* `WORKDIR /app`: Sets active working directory for subsequent `RUN`, `CMD`, `COPY` instructions. Creates directory if missing.
* `EXPOSE 8080`: Documentation metadata instruction indicating port app listens on (does NOT actually publish port).
* `ENV NODE_ENV=production`: Sets persistent environment variables inside container runtime.

---

### Q31: What is `ARG` vs `ENV` in Dockerfile?
**Answer:**
* `ARG`: Build-time variable (Available ONLY during `docker build`, e.g. `docker build --build-arg VERSION=1.0`). Not available in running container.
* `ENV`: Environment variable available both during build AND inside running container runtime.

---

### Q32: How do you run multiple commands in a single `RUN` layer to minimize image size?
**Answer:**
Chain shell commands with `&&` and clear package manager caches in the exact same layer:

```dockerfile
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*
```

---

### Q33: What is Distroless Docker Image?
**Answer:**
Distroless images (by Google) contain ONLY your application and its runtime dependencies (like Node or Python). They contain **NO package manager, NO shell (`/bin/sh`), and NO standard Linux CLI tools**, eliminating 99% of CVE vulnerabilities!

---

### Q34: What is `HEALTHCHECK` instruction in Dockerfile?
**Answer:**
Tells Docker how to test if the container application is truly healthy and responsive:

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD curl -f http://localhost:8080/health || exit 1
```

---

### Q35: What is Alpine Linux and what is `musl libc` vs `glibc` gotcha?
**Answer:**
Alpine Linux is a popular 5MB base image using `musl libc` instead of `glibc`.
* *Gotcha:* C-extensions or Python/Go binaries compiled against standard `glibc` may fail or run slower on Alpine unless recompiled.

---

### Q36: How do you inspect individual Docker image layer sizes?
**Answer:**
```bash
# View layer breakdown of an image
docker history my-app:latest

# Use dive tool for deep layer inspection
dive my-app:latest
```

---

### Q37: What is `ONBUILD` instruction in Dockerfile?
**Answer:**
`ONBUILD` registers a trigger instruction that executes automatically whenever another Dockerfile uses this image as its `FROM` base.

---

### Q38: What is `STOPSIGNAL` instruction?
**Answer:**
Defines custom system call signal sent to container when `docker stop` is called (e.g. `STOPSIGNAL SIGQUIT` for Nginx).

---

## Section 4: Container Lifecycle & CLI Commands (Q39 - Q50)

### Q39: Explain Container Lifecycle States.
**Answer:**

```text
[ Created ] ---> (docker start) ---> [ Running ] ---> (docker stop) ---> [ Stopped ]
                                         |                                  |
                                 (OOM / Crash)                       (docker rm)
                                         |                                  v
                                         +---------------------------> [ Destroyed ]
```

---

### Q40: What is the difference between `docker stop` and `docker kill`?
**Answer:**
* `docker stop`: Sends `SIGTERM (15)` signal, waiting up to **10 seconds** grace period for app to flush data/close connections before sending `SIGKILL`.
* `docker kill`: Sends `SIGKILL (9)` signal **immediately**, instantly terminating container process.

---

### Q41: How do you view live logs of a container?
**Answer:**
```bash
# Tail live container logs with timestamps
docker logs -f --tail 100 --timestamps my-container
```

---

### Q42: How do you execute an interactive shell inside a running container?
**Answer:**
```bash
docker exec -it my-container /bin/sh
```

---

### Q43: How do you copy files between host and running container?
**Answer:**
```bash
# Copy host file into container
docker cp ./config.json my-container:/app/config.json

# Copy container file out to host
docker cp my-container:/app/logs.txt ./logs.txt
```

---

### Q44: What is `docker run -d --restart=always` policy options?
**Answer:**
Restart policies:
* `no`: Do not restart automatically (Default).
* `on-failure`: Restart only if container exits with non-zero error status code.
* `always`: Always restart container if stopped or host reboots.
* `unless-stopped`: Always restart unless explicitly stopped by user.

---

### Q45: How do you set CPU and Memory limits on a container?
**Answer:**
```bash
# Limit container to 512MB RAM and 1.5 CPU cores
docker run -d --name my-app --memory="512m" --cpus="1.5" nginx
```

---

### Q46: What happens when a container exceeds its memory limit (`--memory`)?
**Answer:**
The Linux kernel OOM Killer terminates the container with **Exit Code 137**.

---

### Q47: Explain common Docker Exit Codes.
**Answer:**
* **Exit Code 0:** Success / Normal exit.
* **Exit Code 1:** General application runtime crash.
* **Exit Code 137:** Terminated by **SIGKILL** or **OOM Killer** (128 + 9).
* **Exit Code 139:** Segmentation fault (128 + 11).
* **Exit Code 143:** Gracefully terminated by **SIGTERM** (128 + 15).

---

### Q48: How do you inspect resource utilization (CPU, RAM, Network) of all containers in real time?
**Answer:**
```bash
docker stats
```

---

### Q49: How do you pause and unpause a running container?
**Answer:**
```bash
docker pause my-container
docker unpause my-container
```
*Uses cgroups freezer to freeze process threads without destroying RAM state.*

---

### Q50: How do you commit changes in a container to a new Image?
**Answer:**
```bash
docker commit my-container my-new-image:v1
```
*(Note: Anti-pattern for production. Always use Dockerfile for reproducibility!)*
