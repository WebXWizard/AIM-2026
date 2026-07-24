# 📘 DevOps Interview Bible - Volume 4: Docker (Part 2: Q51 to Q100)

> **Domain:** Docker Networking, Storage Volumes, Docker Compose, Security Hardening & Troubleshooting  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** Questions 51 - 100

---

## 📑 Table of Contents (Part 2)
- [Section 5: Docker Storage, Volumes & Persistence (Q51 - Q62)](#section-5-docker-storage-volumes--persistence-q51---q62)
- [Section 6: Docker Networking Deep Dive (Q63 - Q75)](#section-6-docker-networking-deep-dive-q63---q75)
- [Section 7: Docker Compose Orchestration (Q76 - Q88)](#section-7-docker-compose-orchestration-q76---q88)
- [Section 8: Docker Security & Hardening (Q89 - Q95)](#section-8-docker-security--hardening-q89---q95)
- [Section 9: Production Scenarios & Troubleshooting (Q96 - Q100)](#section-9-production-scenarios--troubleshooting-q96---q100)

---

## Section 5: Docker Storage, Volumes & Persistence (Q51 - Q62)

### Q51: Explain the 3 Storage Mount Types in Docker.
**Answer:**

```text
1. Volumes: Managed by Docker in /var/lib/docker/volumes/ (RECOMMENDED)
2. Bind Mounts: Any arbitrary path on Host OS (e.g. /home/user/app)
3. tmpfs Mounts: Stored ONLY in Host System RAM (Never written to disk)
```

| Feature | Named Volumes | Bind Mounts | tmpfs Mounts |
| :--- | :--- | :--- | :--- |
| **Location** | `/var/lib/docker/volumes/` | Anywhere on Host OS | System Memory (RAM) |
| **Managed By** | Docker Engine | Host User / Developer | Linux Kernel RAM |
| **Performance**| High | Dependent on Host OS | Extreme (RAM speed) |
| **Use Case** | Databases, Production Data | Local dev code hot-reloading | Sensitive secrets, temporary buffers |

---

### Q52: How do you create and attach a Docker Named Volume?
**Answer:**
```bash
# Create volume
docker volume create db_data

# Run container attached to volume
docker run -d --name postgres-db -v db_data:/var/lib/postgresql/data postgres:15
```

---

### Q53: What happens to data in a Docker Volume when the container is deleted?
**Answer:**
Data inside a **Named Volume remains 100% intact on the host storage**. Volumes exist independently of container lifecycles.

---

### Q54: What is `--mount` flag vs `-v` flag?
**Answer:**
* `-v` (Short syntax): `-v /host/path:/container/path:ro`. Creates missing host directory automatically if it doesn't exist (can cause bugs).
* `--mount` (Explicit verbose syntax - RECOMMENDED):
  `--mount type=bind,source=/host/path,target=/container/path,readonly`. Fails explicitly if host path is missing.

---

### Q55: How do you back up and restore a Docker Named Volume?
**Answer:**
```bash
# Backup Volume 'db_data' to host file backup.tar.gz using temporary container
docker run --rm -v db_data:/volume -v $(pwd):/backup alpine tar czf /backup/backup.tar.gz -C /volume .

# Restore backup.tar.gz into Volume 'db_data'
docker run --rm -v db_data:/volume -v $(pwd):/backup alpine tar xzf /backup/backup.tar.gz -C /volume
```

---

### Q56: How do you list and prune unused volumes?
**Answer:**
```bash
# List volumes
docker volume ls

# Delete all anonymous and dangling unused volumes
docker volume prune
```

---

### Q57: What is Read-Only container root filesystem (`--read-only`)?
**Answer:**
Forces the entire container filesystem to be read-only. Prevents malware from modifying binaries inside container layer.
App must mount explicit tmpfs for writable paths (e.g. `/tmp`).

```bash
docker run --read-only --tmpfs /tmp --tmpfs /run nginx
```

---

### Q58: What is Storage Driver in Docker?
**Answer:**
Manages container image layers and read-write container layers. `overlay2` is default on modern Linux.

---

### Q59: What is Volume Sharing (`--volumes-from`)?
**Answer:**
Allows a container to inherit all volume mounts from another existing container.

---

### Q60: Can multiple containers mount the same Docker Volume simultaneously?
**Answer:**
Yes! Multiple containers can write to the same volume concurrently.
*Warning:* Ensure the application level handles file locking to prevent data corruption.

---

### Q61: What is NFS Volume Driver in Docker?
**Answer:**
Allows mounting network storage (like AWS EFS or NFS storage servers) directly into containers.

---

### Q62: How do you inspect which container is using a volume?
**Answer:**
```bash
docker volume inspect db_data
```

---

## Section 6: Docker Networking Deep Dive (Q63 - Q75)

### Q63: Explain the 5 Docker Network Drivers.
**Answer:**

```text
1. Bridge (Default): Private virtual network inside host using NAT.
2. Host: Container shares host network namespace directly (No port mapping needed).
3. None: Disables all networking inside container.
4. Overlay: Multi-host networking across different Docker hosts (Swarm / K8s).
5. Macvlan: Assigns a real MAC address to container, making it look like physical host.
```

---

### Q64: What is the default `bridge` network vs Custom User-Defined Bridge Network?
**Answer:**

| Feature | Default `bridge` Network | Custom User-Defined Bridge |
| :--- | :--- | :--- |
| **DNS Resolution** | **NO built-in DNS** (Must link via IP or legacy `--link`) | **Automatic DNS Resolution** by container service name |
| **Isolation** | All unassigned containers share default bridge | Isolated network boundary |
| **Configuration** | Static | Configurable on the fly |

*Best Practice:* ALWAYS create custom bridge networks for multi-container apps!

---

### Q65: How do 2 containers on the same Custom Bridge network talk to each other?
**Answer:**
They communicate using **Container Names** as hostnames via Docker's embedded DNS server listening at `127.0.0.11`.

```bash
# Create custom network
docker network create my-net

# Launch backend
docker run -d --name backend-api --net my-net my-api

# Launch frontend (Can curl http://backend-api:5000 directly!)
docker run -d --name frontend-ui --net my-net my-ui
```

---

### Q66: How does Docker Port Publishing (`-p 8080:80`) work?
**Answer:**
`-p 8080:80` maps Host Port 8080 to Container Port 80. Docker daemon adds `iptables` Destination NAT (DNAT) rules forwarding incoming packets on host port 8080 to container IP on port 80.

---

### Q67: What is the difference between `-p 8080:80` and `-p 127.0.0.1:8080:80`?
**Answer:**
* `-p 8080:80`: Binds port 8080 to **ALL network interfaces (`0.0.0.0`)**, exposing container to public internet!
* `-p 127.0.0.1:8080:80`: Binds port 8080 ONLY to localhost interface, accessible ONLY from local host.

---

### Q68: What is `host` networking driver and why use it?
**Answer:**
`docker run --net=host nginx` removes network isolation. Container shares host IP and ports directly.
* **Advantage:** Maximum throughput performance (zero NAT overhead).
* **Disadvantage:** Port conflicts on host.

---

### Q69: What is `none` network driver?
**Answer:**
`docker run --net=none` creates container with only `lo` (loopback) interface. Completely isolated from external network. Ideal for secure batch compute jobs.

---

### Q70: How do you inspect network settings of a container?
**Answer:**
```bash
docker network inspect bridge
```

---

### Q71: What is Docker Embedded DNS Server (`127.0.0.11`)?
**Answer:**
An internal DNS resolver managed by Docker engine on user-defined networks. It intercepts DNS queries and resolves container names to current dynamic IP addresses.

---

### Q72: How do you connect a running container to an additional network?
**Answer:**
```bash
docker network connect secondary-net my-container
```

---

### Q73: What is Macvlan network driver used for?
**Answer:**
Used when legacy applications require direct physical network attachment with unique MAC and IP addresses assigned directly by corporate router DHCP.

---

### Q74: Why can't containers on default `bridge` resolve each other by container name?
**Answer:**
To preserve backward compatibility with legacy Docker implementations prior to version 1.9. Automatic DNS is enabled strictly on **User-Defined Bridge Networks**.

---

### Q75: How do you view port mappings of a running container?
**Answer:**
```bash
docker port my-container
```

---

## Section 7: Docker Compose Orchestration (Q76 - Q88)

### Q76: What is Docker Compose?
**Answer:**
A tool for defining and running multi-container Docker applications using a single declarative YAML file (`docker-compose.yml`).

---

### Q77: Explain key sections of a `docker-compose.yml` file.
**Answer:**

```yaml
version: '3.8'

services:
  web:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - api
    networks:
      - app-net

  api:
    build: ./backend
    environment:
      - DB_HOST=db
    depends_on:
      db:
        condition: service_healthy
    networks:
      - app-net

  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_PASSWORD: secret
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
    networks:
      - app-net

volumes:
  db_data:

networks:
  app-net:
    driver: bridge
```

---

### Q78: Difference between `docker-compose` (V1) and `docker compose` (V2)?
**Answer:**
* **V1 (`docker-compose`):** Deprecated Python script tool.
* **V2 (`docker compose`):** Modern Go plugin integrated directly into main Docker CLI (`docker compose`). Faster and natively supported.

---

### Q79: What is `depends_on` in Docker Compose?
**Answer:**
Defines startup dependency order between services.
* *Note:* Standard `depends_on: [db]` waits ONLY until `db` container **starts**, not until DB service is **ready**.
* *Solution:* Combine `depends_on` with `condition: service_healthy`.

---

### Q80: How do you handle environment variables in Docker Compose?
**Answer:**
1. Hardcode in `environment:` section.
2. Reference external `.env` file (Docker Compose automatically reads `.env` in directory):
   ```yaml
   environment:
     - PORT=${APP_PORT}
   ```

---

### Q81: What is `docker compose up -d --build`?
**Answer:**
* `-d`: Run containers in background detached mode.
* `--build`: Force re-building image layers before starting containers.

---

### Q82: What is the difference between `docker compose stop` and `docker compose down`?
**Answer:**
* `docker compose stop`: Pauses/stops running containers without deleting containers or networks.
* `docker compose down`: Stops AND **removes containers, networks, and default volumes**.

---

### Q83: How do you view logs for a specific service in Docker Compose?
**Answer:**
```bash
docker compose logs -f api
```

---

### Q84: How do you scale a service in Docker Compose?
**Answer:**
```bash
docker compose up -d --scale api=3
```
*(Requires port mapping to be dynamic or handled by load balancer).*

---

### Q85: What is Docker Compose Override file (`docker-compose.override.yml`)?
**Answer:**
Docker Compose automatically merges `docker-compose.yml` and `docker-compose.override.yml`.
Used to apply local development changes (like volume bind mounts for hot reloading) without altering production compose file.

---

### Q86: How do you execute commands in a Docker Compose service?
**Answer:**
```bash
docker compose exec api npm run seed
```

---

### Q87: How do you test syntax validity of `docker-compose.yml`?
**Answer:**
```bash
docker compose config
```

---

### Q88: How do you clean up containers AND named volumes in Docker Compose?
**Answer:**
```bash
docker compose down -v
```

---

## Section 8: Docker Security & Hardening (Q89 - Q95)

### Q89: Top 7 Security Best Practices for Container Hardening.
**Answer:**
1. **Never run containers as root:** Enforce non-root user (`USER node`).
2. **Use Minimal Base Images:** Use Alpine, Scratch, or Distroless to minimize attack surface.
3. **Scan Images for Vulnerabilities:** Use `docker scan`, Trivy, or Grype.
4. **Make Root Filesystem Read-Only:** Use `--read-only`.
5. **Set Resource Limits:** Prevent DoS attacks by capping `--memory` and `--cpus`.
6. **Drop Unnecessary Linux Capabilities:** Use `--cap-drop=ALL`.
7. **Never bake secrets into Dockerfiles:** Use Docker Secrets or environment variables injected at runtime.

---

### Q90: What are Linux Capabilities and how do you drop them in Docker?
**Answer:**
Linux breaks root privileges into granular capabilities (e.g. `CAP_NET_ADMIN`, `CAP_SYS_ADMIN`).

```bash
# Drop all capabilities and add back ONLY net_bind_service
docker run --cap-drop=ALL --cap-add=NET_BIND_SERVICE nginx
```

---

### Q91: How do you scan Docker images for vulnerabilities?
**Answer:**
```bash
# Scan using Trivy CLI
trivy image my-app:v1
```

---

### Q92: What is Docker Content Trust (DCT)?
**Answer:**
Ensures digital signatures are verified on remote registry images before Docker engine pulls and runs them (`export DOCKER_CONTENT_TRUST=1`).

---

### Q93: What is Seccomp (Secure Computing Mode) in Docker?
**Answer:**
Seccomp restricts the system calls (syscalls) a container can make to the Linux kernel. Docker's default Seccomp profile blocks ~44 dangerous syscalls (out of ~300).

---

### Q94: How do you securely pass secrets to Docker Build without baking them into layers?
**Answer:**
Use BuildKit secret mounts:

```dockerfile
RUN --mount=type=secret,id=mysecret cat /run/secrets/mysecret
```
```bash
docker build --secret id=mysecret,src=token.txt .
```

---

### Q95: What is No-New-Privileges flag?
**Answer:**
Prevents processes inside container from gaining additional privileges via SUID binaries (`docker run --security-opt=no-new-privileges:true`).

---

## Section 9: Production Scenarios & Troubleshooting (Q96 - Q100)

### Q96: Production Outage 1: Container exits immediately after starting (`Exit Code 0` or `1`). How to debug?
**Answer:**
1. Check container execution logs:
   ```bash
   docker logs <container_id>
   ```
2. Cause 1: Container PID 1 process finished execution (e.g. running `CMD ["echo", "hello"]`).
3. Cause 2: App crashed on startup due to missing environment variable or failed DB connection.
4. Debug interactively by overriding entrypoint:
   ```bash
   docker run -it --entrypoint /bin/sh my-image
   ```

---

### Q97: Production Outage 2: Host runs out of disk space due to Docker log files filling disk.
**Answer:**
Docker JSON logs grow infinitely by default.

**Fix:** Configure log rotation globally in `/etc/docker/daemon.json`:

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

---

### Q98: Production Outage 3: Container network connection timeout when reaching host DB.
**Answer:**
* Cause: `127.0.0.1` inside container refers to the **container itself**, NOT the host OS!
* Solution: Use `host.docker.internal` (Docker Desktop) or connect container to host gateway IP (`172.17.0.1`).

---

### Q99: Production Outage 4: High CPU usage in `dockerd` process.
**Answer:**
* Cause: Heavy logging output or container repeatedly restarting in tight loop (`restart: always`).
* Remedy: Fix failing container and apply log limits.

---

### Q100: Top Docker CLI Cheatsheet.
**Answer:**

```bash
# 1. Build Image with Tag
docker build -t my-app:v1 .

# 2. Run Detached with Port & Limits
docker run -d --name app -p 80:80 --memory=512m my-app:v1

# 3. View Live Stats
docker stats

# 4. View Live Logs
docker logs -f --tail 100 app

# 5. Exec Shell
docker exec -it app /bin/sh

# 6. Clean System
docker system prune -af --volumes

# 7. Compose Start
docker compose up -d --build

# 8. Compose Stop & Clean
docker compose down -v
```
