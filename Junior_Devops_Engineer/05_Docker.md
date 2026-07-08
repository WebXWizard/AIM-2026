# DevOps Master Curriculum: Module 05 - Docker Containers

This module provides a production-grade, deep-dive guide to Docker and Containerization for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Docker is an open-source platform that automates the deployment of applications inside lightweight, portable containers. A container packages an application's binary code along with all its runtime dependencies, libraries, and configurations.

### Why is it used?
Before containerization, deploying applications on virtual machines suffered from the "works on my machine" syndrome. Environment drift (different database drivers or Node versions on developer vs staging vs production servers) caused deployment failures. Docker guarantees that the container runs identically in any environment.

### What problem does it solve?
1. **Environment Drift**: Standardizes the environment from development to production.
2. **Resource Efficiency**: Unlike Virtual Machines which require a full guest OS, containers share the host Linux kernel, booting in milliseconds and using minimal memory.
3. **Dependency Conflicts**: Allows running multiple apps requiring different versions of the same dependency (e.g. Python 2 and Python 3) on the same host machine without collisions.

### Real-World Analogy
Think of Docker as the shipping container industry. Before standardized shipping containers, cargo (boxes, barrels, cars) had to be loaded manually onto ships, which was slow and risky. The shipping container standardized the shape and size. Now, shipping ports, cranes, and ships don't care what is *inside* the container; they just move the standard box. Similarly, Docker standardizes software delivery. The cloud provider doesn't care what code is inside; it just runs the standard Docker container.

### Basic Architecture

```text
  [ Client CLI ] ──(REST API)──► [ Docker Daemon (dockerd) ]
                                            │
                  ┌─────────────────────────┼─────────────────────────┐
                  ▼                         ▼                         ▼
            [ Container ]               [ Image ]                [ Registry ]
          (running instance)            (template)             (DockerHub/ECR)
```

---

## 2. Internal Working

### Kernel Namespaces (Isolation)
Containers are not actual physical virtual entities. They are standard Linux processes isolated using kernel features:
* **PID Namespace**: Isolates the process ID tree. The container app believes it is running as Process ID 1.
* **NET Namespace**: Isolates network interfaces, IP addresses, and routing tables.
* **MNT Namespace**: Isolates filesystem mount points.
* **IPC Namespace**: Isolates Inter-Process Communication channels.
* **UTS Namespace**: Isolates hostnames and domain names.
* **USER Namespace**: Isolates user IDs, allowing a user inside a container to have root privileges without being root on the host.

### Control Groups (cgroups - Resource Limits)
cgroups monitor and restrict the resource usage (CPU, memory, disk I/O, network bandwidth) of a process group, preventing a single container from consuming all host RAM and crashing the server (noisy neighbor problem).

### Storage Drivers & OverlayFS (Layers)
Docker images are built as a stack of read-only layers. When you run a container, Docker adds a thin writeable layer (the container layer) on top.
* **Copy-on-Write (CoW)**: If a file in a read-only layer needs to be modified, OverlayFS copies the file up to the writeable container layer first before applying changes.
* **UnionFS**: Merges the separate directory layers into a single unified directory view inside the container.

---

## 3. Production Usage

### Base Image Selection & Optimization
In production, image size directly impacts deployment speed and security vulnerability footprints.
* **Avoid**: Generic bloated base images like `ubuntu:latest` or `node:latest` (often 800MB+).
* **Use**: Alpine Linux bases (`node:22-alpine` ~100MB) or Google's **Distroless** images (which contain only the app and its runtime dependencies, lacking shells or package managers, reducing attack surfaces to a minimum).

### Multi-Stage Builds
Multi-stage builds allow developers to compile source code in a heavy build container (containing compiler tools, SDKs) and copy only the compiled binary outputs into a clean runtime container.

```dockerfile
# Stage 1: Build compilation
FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY . .
RUN go build -o main .

# Stage 2: Runtime image creation
FROM alpine:3.20
WORKDIR /app
COPY --from=builder /app/main .
EXPOSE 8080
CMD ["./main"]
```

---

## 4. Hands-On Labs

### Beginner Lab: Running & Inspecting Containers
1. **Run an Nginx web server**:
   ```bash
   docker run -d -p 8080:80 --name web-server nginx:alpine
   ```
2. **Inspect container parameters**:
   ```bash
   # List running containers
   docker ps
   
   # Inspect container metadata
   docker inspect web-server
   
   # Read real-time stdout logs
   docker logs web-server
   ```
3. **Execute shell commands inside the container**:
   ```bash
   docker exec -it web-server sh
   # Inside: cat /etc/nginx/nginx.conf && exit
   ```
4. **Clean up resources**:
   ```bash
   docker stop web-server
   docker rm web-server
   ```

### Intermediate Lab: Multi-Stage Node.js Application
Create a robust multi-stage Dockerfile for a React/Node application.

Create `Dockerfile`:
```dockerfile
# Stage 1: Build build dependencies
FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Serve static content with Nginx
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```
Build the image:
```bash
docker build -t node-app:v1 .
```

### Advanced Lab: Non-Root Execution & Bridge Networks
Create a custom bridge network, and run a Python app container as a non-root user.

1. **Create custom bridge network**:
   ```bash
   docker network create app-network
   ```
2. **Create Python Dockerfile** with user specifications:
   ```dockerfile
   FROM python:3.12-slim
   
   # Create a low-privilege SRE user
   RUN useradd -u 10001 sreuser && mkdir /app && chown sreuser:sreuser /app
   
   WORKDIR /app
   USER 10001
   
   COPY --chown=sreuser:sreuser app.py .
   
   EXPOSE 5000
   CMD ["python", "app.py"]
   ```
3. **Build and run container on network**:
   ```bash
   docker build -t secure-py:v1 .
   docker run -d --name my-app --network app-network -p 5000:5000 secure-py:v1
   ```

---

## 5. DevOps Perspective

* **CI/CD Pipelines**: Compiles code, runs tests inside container environments, builds target Docker images, and pushes them to cloud registries (Amazon ECR, DockerHub).
* **Kubernetes (K8s)**: Kubernetes orchestrates these Docker images. K8s Pods are wrappers around container runtimes.
* **Infrastructure as Code (Terraform)**: Provisions AWS ECR registries, configures host ECS instances to pull target images, and handles container configurations.

---

## 6. Troubleshooting

### Real-World Incident: Container Crashing on Boot (Exit Code 137)
* **Symptom**: Pod status cycles through `OOMKilled` or container exits immediately with status code `137`.
* **Root Cause**: The application process (often Java JVM or Node garbage collector) exceeded the container's hard memory limit defined in cgroups. The host kernel terminated the process using a `SIGKILL` (status code $128 + 9 = 137$).
* **Recovery & Debugging Steps**:
  1. Inspect container termination logs:
     ```bash
     docker inspect <container-id> --format='{{.State.OOMKilled}}'
     ```
  2. Review memory limits:
     ```bash
     # View system memory allocation on run
     docker run -m 512m my-app
     ```
  3. Set proper application memory runtime constraints (e.g. JVM heap size flags `-Xmx` or Node `--max-old-space-size`).

### Triage Commands Cheat Sheet
* `docker stats`: Stream real-time CPU, RAM, and network I/O usage for all containers.
* `docker system prune -a --volumes`: Reclaim storage by purging unused containers, networks, images, and build caches.
* `docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' <name>`: Get a container's private IP.

---

## 7. Best Practices

* **Use Specific Tags**: Never deploy using `:latest`. Always bind production images to specific semantic versions or Git commit SHAs (e.g. `app:v1.2.0` or `app:8a4d2e7`).
* **Clean Up Package Caches**: Keep layer sizes down. Remove temporary setup caches during the same `RUN` command:
  ```dockerfile
  RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
  ```
* **Read-Only File System**: Run containers with a read-only root filesystem to block hackers from writing malicious scripts to container paths:
  ```bash
  docker run --read-only nginx
  ```

---

## 8. Security

### Vulnerability Scanning (Trivy)
Before pushing containers to registries, integrate automated vulnerability scanning:
```bash
trivy image node-app:v1
```

### Minimizing Attack Surface
* Never run container processes as `root` (UID 0).
* Do not mount `/var/run/docker.sock` inside containers unless absolutely required, as it gives the container full root control over the host Docker daemon.

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the difference between an Image and a Container?**
   - *Answer*: An image is a read-only blueprint template containing the application code and libraries. A container is a running instance of an image on a host.

2. **What does the `EXPOSE` instruction in a Dockerfile do?**
   - *Answer*: It serves as documentation, specifying which ports the application listens on. It does not actually publish the port to the host.

3. **What is the difference between `CMD` and `ENTRYPOINT`?**
   - *Answer*: `ENTRYPOINT` sets the default executable file command for the container. `CMD` provides default arguments passed to the entrypoint, which can be overridden easily from the CLI on container run.

4. **How do you persist container data?**
   - *Answer*: Using Volumes (`docker volume create`) or Bind Mounts (mapping a host path directly to a container path).

5. **What is the difference between a Volume and a Bind Mount?**
   - *Answer*: Volumes are managed entirely by Docker inside the host system directory. Bind Mounts link arbitrary host directories, exposing them directly to the container process.

6. **What does the command `docker ps -a` show?**
   - *Answer*: Lists all containers on the host, including both active running ones and stopped/exited containers.

7. **How do you build a Docker image?**
   - *Answer*: Using the `docker build` command: `docker build -t my-image:v1 .` (where `.` specifies the build context directory).

8. **What is a Dockerfile?**
   - *Answer*: A text document containing all the command instructions a user calls to assemble a Docker image.

9. **What does port mapping `-p 8080:80` accomplish?**
   - *Answer*: Maps port 8080 on the host machine to port 80 inside the container, routing traffic from the host to the container.

10. **How do you check container logs?**
    - *Answer*: Using `docker logs <container-id/name>`.

### Intermediate Questions (10)

11. **Explain the Union File System (UnionFS) in Docker.**
    - *Answer*: A filesystem technology that overlays multiple directories (layers) so they appear as a single unified directory. Docker uses it to stack image layers on top of each other, keeping them read-only while adding a thin writeable layer for the container.

12. **How does layer caching work in Docker builds?**
    - *Answer*: Docker checks if subsequent build instructions have changed since the last build. If an instruction (like `COPY . .`) changes a file, Docker invalidates the cache for that layer and all subsequent layers, rebuilding them.

13. **Explain the difference between `COPY` and `ADD` instructions.**
    - *Answer*: `COPY` is a basic local file copying instruction. `ADD` is more powerful; it can download files from remote URLs and extract tar archives automatically during build.

14. **What is a Docker bridge network?**
    - *Answer*: The default network type created on host boot. Containers attached to the same bridge network receive private IPs and can communicate with each other.

15. **What is container port conflicts? How do you solve them?**
    - *Answer*: Running two containers mapped to the same host port will crash the second container.
    - *Fix*: Map the containers to different host ports: `-p 8081:80` and `-p 8082:80`.

16. **Explain the purpose of Docker Compose.**
    - *Answer*: A tool for defining and running multi-container Docker applications. It uses a single YAML file (`docker-compose.yml`) to orchestrate service links, ports, networks, and volumes.

17. **What is the difference between `docker exec` and `docker attach`?**
    - *Answer*: `docker exec` runs a new separate process inside an existing running container. `docker attach` connects your terminal to the container's active stdout/stderr stream (Process ID 1).

18. **Explain the "Docker context".**
    - *Answer*: The set of files sent from the CLI terminal to the Docker daemon on build. Large, unignored files inside the build context directory slow down compilation significantly.

19. **What is a dangling image?**
    - *Answer*: An image layer that is no longer associated with any tagged image (often displayed as `<none>:<none>`). Created when you rebuild an image with the same tag, replacing the old pointer.

20. **How do you set environment variables in a container?**
    - *Answer*: Using the `-e` flag on run: `docker run -e MY_VAR="value" app`, or declaring them inside a Dockerfile using the `ENV` instruction.

### Advanced Questions (21-30)

21. **How do namespaces and cgroups differ?**
    - *Answer*: Namespaces provide **isolation** (restricting what a container process can *see*). cgroups provide **resource grouping and restriction** (limiting what resources a container process can *use*).

22. **Explain the security risk of mounting `/var/run/docker.sock` inside a container.**
    - *Answer*: The socket is the entrypoint API of the Docker daemon. A process inside the container with write access to the socket can issue instructions to create root-privileged containers on the host, fully compromising the system.

23. **What is a multi-stage Docker build? What problem does it solve?**
    - *Answer*: A build pattern using multiple `FROM` blocks. It separates build-time compilers and code dependencies from runtime dependencies, reducing final image sizes and vulnerability footprints.

24. **How does docker-compose manage dependency launch order?**
    - *Answer*: Using the `depends_on` instruction. It handles sequence order, but does not verify container application readiness. SREs configure `healthcheck` integrations to solve this.

25. **Explain the difference between Host networking and Bridge networking in Docker.**
    - *Answer*: Bridge networking isolates container interfaces inside a virtual subnet. Host networking removes the isolation boundary; the container process binds directly to the host's interfaces and ports (improving throughput).

26. **What is the default container storage engine on modern Linux hosts?**
    - *Answer*: `overlay2` storage driver. It is optimized to use page caches efficiently and reduce inode usage.

27. **How do cgroups prevent a container fork bomb?**
    - *Answer*: By configuring the maximum number of active processes (`pids-limit` / `pids.max` in cgroups) allowed inside a container.

28. **Explain Docker Content Trust (DCT).**
    - *Answer*: A security feature that uses digital signatures to verify the integrity and publisher identity of images pulled from registries before execution.

29. **What is a "Distroless" image?**
    - *Answer*: An image that contains only your application and its minimal runtime dependencies. It lacks package managers, shells, and standard OS utilities, minimizing vulnerability attack vectors.

30. **Explain how standard signal propagation (`SIGTERM`) works in containers.**
    - *Answer*: Sockets run as PID 1. If you run application daemons wrapped inside shell scripts (without `exec`), the shell traps the signal, and does not forward the SIGTERM to the app daemon, preventing clean shut-down.

### Scenario-Based Questions (31-40)

31. **Your container fails to resolve hostnames but internet routing is working. How do you troubleshoot?**
    - *Answer*: DNS resolution issue.
    - *Fix*: Check DNS configurations: `cat /etc/resolv.conf` inside the container. Override resolver configuration parameters using the `--dns` flag during run.

32. **A container crashes immediately on boot with no stdout log output. How do you debug?**
    - *Answer*: The app failed before outputting logs or the logging level is muted.
    - *Fix*: Check exit codes: `docker inspect <id> --format='{{.State.ExitCode}}'`. Run the container interactively with a shell wrapper override: `docker run -it my-app sh`.

33. **You configure cgroups resource limits to 1GB RAM, but your app crashes when utilization crosses 500MB. Why?**
    - *Answer*: The application process (like Java JVM) was configured with internal heap limits that crashed the process internally before host-level cgroup throttling triggered.

34. **How do you share files between two running containers on the same host?**
    - *Answer*: Map both containers to use the same named volume mount.

35. **Your build pipeline takes 15 minutes to run every time, even for 1-line code changes. Why?**
    - *Answer*: Cache invalidation. The `COPY . .` instruction is located before dependency installation (`RUN npm install`), invalidating the cache for package setup on every build.
    - *Fix*: Move package copies and installations before copying the rest of the application code.

36. **A developer ran `docker system prune` and deleted active production databases. How could this happen?**
    - *Answer*: Prune only cleans up *unused* resources. If the database container was stopped, it was flagged as unused and purged.
    - *Fix*: Bind production data directories to host path mounts rather than temporary anonymous volumes.

37. **Your web app running inside a container cannot connect to a database running on the host machine (`127.0.0.1:5432`). Why?**
    - *Answer*: `127.0.0.1` inside the container refers to the container's loopback interface, not the host's interface.
    - *Fix*: Use the host's private IP, or use the special DNS lookup mapping: `host.docker.internal` (on standard desktop engines).

38. **A security scan alerts that your Docker image has 50 critical vulnerabilities. How do you remediate?**
    - *Answer*: The base image is bloated and contains outdated system packages.
    - *Fix*: Migrate to Alpine or Distroless bases, and run `apk update && apk upgrade` during build.

39. **How do you debug a performance issue inside a container that has no shell or package manager installed (Distroless)?**
    - *Answer*: You cannot run exec shells.
    - *Fix*: Use ephemeral debug containers sharing the target container's PID and network namespace namespaces (`docker run --pid=container:<target>`).

40. **How do you copy a file from your local laptop into a running container?**
    - *Answer*: Use the `docker cp` command:
      `docker cp localfile.txt web-server:/usr/share/nginx/html/`

### Real Production Questions (41-50)

41. **How do you tag and push a local image to Amazon ECR?**
    - *Answer*: Authenticate Docker to ECR, tag the image, and push:
      ```bash
      aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <registry-url>
      docker tag my-app:v1 <registry-url>/my-app:v1
      docker push <registry-url>/my-app:v1
      ```

42. **What is the difference between `docker-compose up` and `docker-compose start`?**
    - *Answer*: `up` builds images, creates containers, networks, volumes, and starts them. `start` simply boots up existing containers that were stopped.

43. **How does Docker handle standard output logs in production?**
    - *Answer*: Docker captures stdout/stderr of PID 1 and writes them to JSON log files on the host disk. Configure log rotation drivers in `/etc/docker/daemon.json` to prevent disk saturation.

44. **What is docker-compose --build flag?**
   - *Answer*: Forces compose to rebuild local images before starting containers, ignoring layer caches.

45. **How do you dynamically change the port of a container in compose without editing files?**
    - *Answer*: Declare the port mapping using variables in the compose file:
      `ports: - "${PORT:-80}:80"`
      And set the environment variable on the host command-line before run.

46. **What is Docker socket activation?**
    - *Answer*: A systemd feature that starts the Docker daemon dynamically only when a connection is initiated on `/var/run/docker.sock`.

47. **How do you limit a container's CPU usage to exactly 1.5 cores?**
    - *Answer*: Use the `--cpus` flag:
      `docker run --cpus="1.5" my-app`

48. **What happens to the writeable layer when a container is deleted?**
    - *Answer*: It is destroyed permanently along with the container.

49. **How do you view the build history layers of an image?**
    - *Answer*: Run `docker history <image-id>`.

50. **How do you run a container that restarts automatically if it crashes?**
    - *Answer*: Use restart policies:
      `docker run --restart=always my-app`

---

## 10. Real-World Scenarios

### Playbook: Debugging Container Crash Loops
If a container crashes repeatedly on run:
1. Get container logs: `docker logs <container-id>`.
2. Inspect exit status: `docker inspect <container-id> --format='{{.State.ExitCode}}'`.
3. If code is 137, raise memory allocations. If code is 1 or 127, verify entrypoint execution paths and variable requirements.

---

## 11. Mini Projects

### Project: Production Node.js App Compose Orchestration
Configure a multi-container stack with a Node application behind an Nginx reverse proxy using custom networks and volumes.

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile
    environment:
      - NODE_ENV=production
    networks:
      - app-net
    restart: always

  proxy:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - app
    networks:
      - app-net
    restart: always

networks:
  app-net:
    driver: bridge
```

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `docker rm $(docker ps -aq)`: Force remove all containers.
* `docker exec -it <container> sh`: Get container terminal access.

---

## 13. Documentation & Resources
* [Docker Reference Documentation](https://docs.docker.com/)
* Recommended Book: *Docker Deep Dive* by Nigel Poulton.

---

## 14. Interviewer Mindset
* **Red Flags**: Deploying containers as root, hardcoding passwords in Dockerfiles, using bloated base images, or not understanding namespaces.

---

## 15. Resume Perspective
* **ATS Keywords**: Docker, Containers, Dockerfile, Docker Compose, Multi-Stage Builds, Layer Caching, cgroups, Namespaces, OverlayFS.
* **Resume Bullet Points**:
  - *"Reduced production application Docker image sizes by 85% implementing multi-stage builds and Alpine bases, decreasing container boot times to milliseconds."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic Dockerfile authorship, running containers, and port mapping.
* **Junior DevOps (1 Year)**: Optimizing build layers, configuring compose orchestrations, implementing non-root user executions, and triaging container exits.

---

## 17. Final Assessment

### 25 MCQs
1. **Which Linux kernel namespace isolates the system hostname?**
   - A) PID
   - B) NET
   - C) UTS
   - D) USER
   - *Answer*: C (UTS)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a multi-stage Dockerfile for a Python FastAPI application. Build it using a target compiler builder, copy compiled python dependencies, execute the runtime container as a non-root user (UID 10001), limit container memory utilization to 256MB on run, and configure log limits in the runtime command.
