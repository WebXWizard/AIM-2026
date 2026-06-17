# 🐳 Module 04: Docker & Containerization

---

## 1. Concept
Docker is an open-source platform that containerizes applications. A **container** packages code, runtimes, system tools, libraries, and settings into a standardized image that runs on any host machine running the Docker engine. Containers isolate processes in user-space, sharing the underlying host operating system kernel.

---

## 2. Why Companies Use It
* **Consistency:** Solves the "works on my machine" problem. Dev, Staging, and Production environments run identical image configurations.
* **Density & Efficiency:** Containers share the host kernel, booting in seconds and consuming a fraction of the CPU and RAM compared to virtual machines.
* **Scalability:** Very fast startup makes containers ideal for scaling applications up or down dynamically in response to traffic spikes.
* **Microservices Ready:** Facilitates running multiple services (Node, Python, Go) side-by-side on the same host without dependency conflicts.

---

## 3. Real-world Examples
* **API Separation:** Running an Express.js backend API and a PostgreSQL database in isolated containers, communicating via a private virtual network.
* **Lightweight Deployments:** Using a 5MB Alpine Linux base container image to deploy static web files instead of launching a 2GB Ubuntu virtual server.

---

## 4. Important Commands
| Command | Purpose | Example |
| :--- | :--- | :--- |
| `docker build` | Build an image from a Dockerfile | `docker build -t app:v1.0 .` |
| `docker run` | Create and run a new container from an image | `docker run -d -p 8080:80 --name web app:v1` |
| `docker ps` | List active containers (`-a` to show all) | `docker ps -a` |
| `docker logs` | Stream logs from a container | `docker logs -f web` |
| `docker exec` | Execute commands inside a running container | `docker exec -it web sh` |
| `docker inspect` | Output detailed low-level configuration of objects | `docker inspect web` |
| `docker volume` | Create and manage persistent data storage volumes | `docker volume create db_data` |
| `docker network` | Create and manage virtual networks | `docker network create app_net` |
| `docker compose up`| Launch application stack defined in compose YAML | `docker-compose up -d --build` |

---

## 5. Common Interview Questions
### Q1: Virtual Machine (VM) vs Container?
* **VM:** Runs on a Hypervisor. Contains a full Guest OS, virtual driver allocations, and applications. Boots in minutes, consumes gigabytes of memory, and requires hardware emulation.
* **Container:** Runs directly on the Host OS kernel via the Docker Engine. It leverages kernel features (Namespaces for segregation, Cgroups for resource allocation limits). Boots in seconds and consumes megabytes of memory.

### Q2: What is the difference between `CMD` and `ENTRYPOINT`?
* **`ENTRYPOINT`** sets the default command that runs when the container starts. It is not easily overridden.
* **`CMD`** sets default parameters or arguments. If you run the container with extra arguments (e.g. `docker run my-image bash`), those arguments override `CMD` but append to `ENTRYPOINT`.

### Q3: How do Docker Volumes work?
* Containers are ephemeral (stateless). When a container is deleted, any data written inside its writeable layer is lost. **Docker Volumes** map a container directory to a directory on the host managed by Docker (`/var/lib/docker/volumes/`), persisting data independently of the container's lifecycle.

### Q4: Explain Multi-stage Docker Builds.
* It is a Dockerfile configuration using multiple `FROM` instructions. The initial stages are used to download compilers, SDKs, and build dependencies to build/compile the application. The final stage copies *only* the compiled assets into a minimal, lightweight base image (like Alpine), reducing the final image size and reducing security exposure.

---

## 6. Scenario-based Questions
### Scenario 1: A Docker container keeps restarting. How will you troubleshoot?
1. **Find container status:** Run `docker ps -a` to get the Container ID and verify its exit status code.
2. **Read error logs:** Run `docker logs <container-id>` to check stdout/stderr outputs for crash traces.
3. **Examine container configuration:** Run `docker inspect <container-id>` to check environment variables, volume mount permissions, and port bindings.
4. **Override entrypoint to inspect:** Run the container interactively using shell mode to look for missing files:
   ```bash
   docker run -it --entrypoint sh <image_name>
   ```

### Scenario 2: Docker image size is too large. How will you optimize it?
1. **Use lightweight base images:** Avoid full OS distributions; use minimal runtimes like `node:18-alpine` or `python:3.9-slim`.
2. **Leverage Multi-stage builds:** Separate build-time tools from production runtimes.
3. **Minimize layers:** Combine multiple `RUN` steps using `&&` (e.g. `RUN apt update && apt install -y curl && rm -rf /var/lib/apt/lists/*`).
4. **Use `.dockerignore`:** Exclude large local directories (like `node_modules` or `.git`) from being sent to the build context.

---

## 7. Troubleshooting Steps
1. **Verify container lifecycle:** Run `docker ps` to verify the container is active.
2. **Inspect stderr output:** Use `docker logs -f <name>` to trace startup crashes.
3. **Check host resource saturation:** Check if the host is out of memory (inducing OOM-Kills on containers) using `free -m`.
4. **Inspect Port bindings:** Run `ss -tulpn` to check for port conflicts on the host system.

---

## 8. Hands-on Project: Multi-Stage Python Build
Create a minimal Python Flask app using multi-stage builds:
1. Create `app.py`:
   ```python
   from flask import Flask
   app = Flask(__name__)
   @app.route('/')
   def home():
       return "Optimized multi-stage app running!"
   if __name__ == '__main__':
       app.run(host='0.0.0.0', port=5000)
   ```
2. Create `Dockerfile`:
   ```dockerfile
   # Stage 1: Build dependencies
   FROM python:3.9-slim AS builder
   WORKDIR /app
   RUN pip install --user flask==3.0.0

   # Stage 2: Runtime environment
   FROM python:3.9-slim
   WORKDIR /app
   COPY --from=builder /root/.local /root/.local
   COPY app.py .
   ENV PATH=/root/.local/bin:$PATH
   EXPOSE 5000
   CMD ["python", "app.py"]
   ```
3. Build and verify image size is minimal:
   ```bash
   docker build -t python-opt:v1 .
   docker images | grep python-opt
   ```

---

## 9. Resume Points
* "Containerized applications utilizing multi-stage Dockerfiles, decreasing image production footprints by 65%."
* "Configured Docker Compose environments for multi-tier microservices, implementing network isolation and persistent volume directories."

---

## 10. Common Mistakes
* **Running as Root:** Running the application container as root by default, which presents a host security vulnerability if the container is compromised. Always use the `USER` directive.
* **Storing state inside containers:** Storing database files or uploads in standard container paths without volume mounts. This data is permanently lost when the container is deleted or updated.
