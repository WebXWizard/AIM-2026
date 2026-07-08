# 🐳 Phase 4: Docker Mastery (Days 11–15)

This phase covers Docker architecture, containerization mechanics, storage volumes, virtual networking, and writing production-grade Dockerfiles.

---

## 🏗️ Docker Architecture & Isolation

Docker provides operating-system-level virtualization, packaging applications and their dependencies in isolated runtimes called **Containers**.

### Docker Architecture
```mermaid
graph TD
    Client["Docker Client (CLI: docker build/run)"] -->|REST API| Daemon["Docker Daemon (dockerd)"]
    Daemon -->|Manage| Containers["Containers (Running Instances)"]
    Daemon -->|Manage| Images["Images (Read-Only Templates)"]
    Daemon -->|Manage| Networks["Networks (Bridge, Host, Overlay)"]
    Daemon -->|Manage| Volumes["Volumes (Persistent Storage)"]
    Daemon -->|Pull / Push| Registry["Docker Registry (Docker Hub, ECR)"]
    
    style Client fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Daemon fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style Registry fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

### Namespace & Cgroups Isolation
Containers are not Virtual Machines. They do not run a guest kernel. Instead, they share the host kernel and are isolated using two Linux features:
1. **Linux Namespaces**: Provide isolation zones (e.g. `PID` for process list, `NET` for networks, `MNT` for filesystems, `IPC` for shared memory).
2. **Control Groups (cgroups)**: Limit resource consumption (CPU capacity, RAM limits, Disk I/O quotas) to prevent resource exhaustion.

---

## 💾 Storage & Volumes

Containers have an ephemeral storage layer. When a container is deleted, any data written to its writable filesystem layer is lost. Docker offers two ways to persist data:

### Volume vs. Bind Mount
```text
[ Host File System ]
├── /var/lib/docker/volumes/    <─── Managed by Docker (Volumes)
│                                    (Best for databases & persistence)
└── /path/to/my/project/        <─── Controlled by User (Bind Mounts)
                                     (Best for mounting code in development)
```

- **Volumes**: Managed entirely by Docker in `/var/lib/docker/volumes/`. Isolated from host directory configurations.
- **Bind Mounts**: Maps an arbitrary folder on the host machine to a directory inside the container.

---

## 🌐 Virtual Networking Models

Docker creates virtual network interfaces to allow containers to communicate with each other and the host.

* **Bridge (Default)**: Creates a private virtual network. Containers on the same bridge can communicate with each other using IP addresses or container names (via Docker's internal DNS resolver).
* **Host**: Removes isolation between the container and the host. The container shares the host's networking stack directly (e.g., binding to host's port 80).
* **Overlay**: Connects multiple Docker daemons across different hosts, allowing swarm services to communicate with each other securely.
* **None**: Disables all networking for the container.

---

## ⚡ Multi-Stage Dockerfiles

Multi-stage builds allow you to write clean Dockerfiles that produce minimal final images by separating the compilation environment from the execution environment.

```mermaid
graph TD
    subgraph BuildStage ["Stage 1: Build & Compile (Large Image)"]
        SDK["Base: golang:1.20-alpine"]
        Code["App Source Code"]
        Compile["Build Binary"]
        SDK --> Code
        Code --> Compile
    end

    subgraph RunStage ["Stage 2: Execution (Minimal Image)"]
        Minimal["Base: alpine:latest"]
        Bin["Copied Binary Only"]
        Minimal --> Bin
    end

    Compile -->|COPY --from=builder| Bin
```

### Production Example (Go Application)

```dockerfile
# Stage 1: Build the binary
FROM golang:1.20-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -o main .

# Stage 2: Final minimal execution image
FROM alpine:latest
RUN apk --no-cache add ca-certificates
WORKDIR /root/
COPY --from=builder /app/main .
EXPOSE 8080
CMD ["./main"]
```

---

## 📌 Best Practices

1. **Use Specific Tags**: Avoid using `:latest`. Use explicit versions (e.g., `node:18-alpine`) to ensure reproducible builds.
2. **Minimize Layers**: Group commands like `RUN apt-get update && apt-get install -y ...` to reduce the number of image layers.
3. **Use `.dockerignore`**: Exclude local build targets, logs, and development configurations (like `node_modules/` or `.git/`) from the build context.
4. **Run as Non-Root**: Avoid running applications as the root user inside containers. Create a system user and use `USER appuser`.
5. **Use Multi-Stage Builds**: Keep your final production image small and secure by excluding compilers and build dependencies.

---

## 🐞 Docker Troubleshooting

### 1. Identify Resource Exceeded Crashes
**Symptom**: Container exits immediately with Exit Code `137`.
```bash
# Exit Code 137 indicates the Out-Of-Memory (OOM) killer terminated the process.
# 1. Check container details for OOM flag:
docker inspect <container-id> | grep -i OOMKilled

# 2. Review service runtime logs
docker logs <container-id>
```

### 2. DNS Resolution Failures between Containers
**Symptom**: Containers on a network cannot resolve other containers by name.
```bash
# Container name resolution does NOT work on the default bridge network.
# 1. Create a custom network:
docker network create my-app-net

# 2. Launch containers on the custom network:
docker run -d --name db --network my-app-net postgres:alpine
docker run -d --name web --network my-app-net -p 80:80 my-web-app
```
