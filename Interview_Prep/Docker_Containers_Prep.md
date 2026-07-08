# DevOps Interview Prep: Docker & Containers

This module covers containers virtualization theory, host isolation mechanics, image caching, volume persistent storage, and optimization practices.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is the difference between a VM and a Container?
- **Answer**: 
  - A Virtual Machine (VM) virtualizes physical hardware. It contains a complete guest operating system, virtual disks, and memory, managed by a hypervisor. This makes VMs heavy (GBs) and slow to boot.
  - A Container virtualizes the host operating system. It shares the host's OS kernel and isolates processes using Linux namespaces and cgroups. This makes containers lightweight (MBs) and fast to boot (seconds).

### Q2: What is the difference between a Docker Image and a Docker Container?
- **Answer**: A Docker Image is a read-only template (a snapshot of application code, dependencies, and environment configurations) built from instructions in a Dockerfile. A Docker Container is a running instance of a Docker Image (writable layer added on top).

### Q3: What is the difference between `COPY` and `ADD` inside a Dockerfile?
- **Answer**: 
  - `COPY` only copies local files/directories from the host build context into the container.
  - `ADD` does the same but also allows pulling files from remote URLs and automatically extracts local tar archives directly on copying. (Using `COPY` is generally preferred for predictability).

### Q4: How do you access a running container's shell to debug it?
- **Answer**: You use `docker exec` to start an interactive bash session:
```bash
docker exec -it <container-id-or-name> /bin/bash
```

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q5: How do Linux Namespaces and Control Groups (cgroups) isolate containers?
- **Answer**:
  - **Namespaces**: Provide process isolation. They restrict what a container can see (e.g. `PID` isolates processes, `NET` isolates ports, `MNT` isolates file system mount points).
  - **Control Groups (cgroups)**: Provide resource allocation limits. They restrict how much resource a container can consume (e.g. capping memory utilization, CPU sharing, and disk I/O limits).

### Q6: How does Docker layer caching work, and how can you optimize it?
- **Answer**: Docker executes Dockerfile instructions from top to bottom. Each instruction creates a read-only image layer. If a layer's files haven't changed, Docker reuses the cached layer. To optimize caching, put instructions that change frequently (like `COPY . .` for application code) at the very bottom of the Dockerfile, keeping stable lines (like dependencies install `npm install` or `pip install`) at the top.

### Q7: Explain the difference between Bind Mounts and Named Volumes.
- **Answer**:
  - **Bind Mounts**: Map a specific user-defined path on the host filesystem directly into the container. (Common in local dev environments).
  - **Named Volumes**: Managed entirely by Docker inside its storage directory (usually `/var/lib/docker/volumes/`). They are safer, easily back-upable, and decoupled from the host directory structure.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A node application Docker image is extremely large (1.2GB). How do you shrink it?
- **Answer**:
  1. **Use Multi-Stage Builds**: Compile assets using a build container (with node development packages) and copy only the finalized `/dist` files into a clean runtime image (like `node:alpine` or `nginx:alpine`).
  2. **Choose Alpine/Slim Base Images**: Replace default base images (like `FROM node:latest`) with lightweight variants (like `FROM node:20-alpine`).
  3. **Clean Cache**: Combine RUN actions and clean package manager caches inside the same line:
     `RUN npm ci --only=production && npm cache clean --force`
  4. **Use `.dockerignore`**: Exclude `/node_modules`, `.git`, and tests from being copied into the build context.

### Scenario 2: You run `docker-compose up` but the backend container crashes because the database container isn't ready to receive connections yet. How do you resolve this?
- **Answer**:
  - Simply using `depends_on: - database` only checks that the database container has *started*, not that the database engine inside is ready to accept socket queries.
  - To resolve this:
    1. Write an **entrypoint script** in the backend container that uses tool wrappers (like `wait-for-it.sh` or `netcat`) to poll port 27017/5432 and hold app startup.
    2. Alternatively, write resilient application code that retries the database connection 5 times with exponential backoff before throwing a crash exception.
