# Module 4: Docker - 01: Architecture & Containers

This module covers virtualization vs. containerization differences, the Docker Engine architecture, Linux kernel namespaces, cgroups, and container networking and storage.

---

## STEP 1: THEORY

### 1. What is Docker & Containerization?
Containerization is a OS-level virtualization method used to deploy and run applications without needing a guest Operating System (like Virtual Machines require). 
- **Docker**: The platform and tool suite that automates the packaging, creation, and deployment of applications inside lightweight, isolated containers.

### 2. Why Was It Created?
Before Docker, companies deployed applications using Virtual Machines (VMs). Every VM required a full guest OS, consuming gigabytes of RAM and CPU cycles just to run system processes. Booting a VM took minutes. Docker was created in 2013 to package apps without this OS overhead.

### 3. What Problem Does It Solve?
Docker eliminates the "it worked on my machine" problem. By packaging the application code along with its exact dependencies, libraries, configuration, and filesystem bins, the container is guaranteed to execute identically on developer laptops and production servers.

### 4. Real-World Example
Instead of spinning up 5 VMs to host 5 small Node.js microservices (which would require 5 copies of Windows/Ubuntu running), you can host 5 Docker containers on a single host machine, saving thousands of dollars in cloud infrastructure fees.

### 5. Interview Explanation
> *"Virtual Machines virtualize the physical hardware layer, requiring a hypervisor and a full Guest Operating System. Containers virtualize the Operating System kernel instead, sharing the Host OS kernel while using namespaces to isolate processes and cgroups to restrict CPU and memory resource consumption."*

---

## STEP 2: ARCHITECTURE

Here is the internal architecture of the Docker Engine and its interaction with the Linux Kernel:

```text
  +-------------------------------------------------------------+
  |                        Docker Client                        |
  |                        (docker CLI)                         |
  +------------------------------┬------------------------------+
                                 │
                                 │ (REST API over Unix Socket)
                                 ▼
  +-------------------------------------------------------------+
  |                        Docker Host                          |
  |                                                             |
  |   +-----------------------------------------------------+   |
  |   |                Docker Daemon (dockerd)              |   |
  |   |  * Coordinates API, images, volumes, and networks   |   |
  |   +--------------------------┬--------------------------+   |
  |                              │                              |
  |                              ▼                              |
  |   +-----------------------------------------------------+   |
  |   |                     containerd                      |   |
  |   |  * Manages container lifecycles (start, pause, stop)|   |
  |   +--------------------------┬--------------------------+   |
  |                              │                              |
  |                              ▼                              |
  |   +-----------------------------------------------------+   |
  |   |                     runc (OCI)                      |   |
  |   |  * Lightweight tool to spawn containers              |   |
  |   +--------------------------┬--------------------------+   |
  |                              │                              |
  |                              ▼                              |
  |   +-----------------------------------------------------+   |
  |   |                 Linux Kernel Space                  |   |
  |   |   Namespaces (Isolation)   │   Cgroups (Limits)     |   |
  |   +-----------------------------------------------------+   |
  +-------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Run and Inspect Containers

#### Launch an isolated container:
```bash
docker run -d --name test-web -p 8080:80 nginx:alpine
```
* **docker run**: Create and start a container.
* **-d**: Run container in background (detached mode).
* **--name test-web**: Assign a custom name to the container.
* **-p 8080:80**: Map port 8080 on the host to port 80 inside the container.
* **nginx:alpine**: Use Nginx Alpine image.

#### Inspect running containers:
```bash
docker ps
docker inspect test-web
```
* **docker ps**: List running containers.
* **docker inspect**: Dump detailed configuration metadata about the container (network settings, volume maps).

#### Execute commands inside container:
```bash
docker exec -it test-web sh
```
* **docker exec**: Execute a command inside a running container.
* **-it**: Interactive mode (keep stdin open) with a pseudo-TTY.
* **sh**: The target command shell binary.

#### Create and Mount a Named Volume:
```bash
docker volume create my-data
docker run -d --name storage-test -v my-data:/app/data alpine sleep 1000
```
* **docker volume create**: Create a persistent storage volume managed by Docker.
* **-v my-data:/app/data**: Mount the volume `my-data` to the `/app/data` directory inside the container.

---

## STEP 4: DEEP DIVE

### 1. Under the Hood: Namespaces & Cgroups
Docker containers are not actual "things" on the host; they are simply normal Linux processes running with extra isolation layers enforced by the Linux kernel:
- **Namespaces (What a container can *see*)**:
  - `pid`: Process isolation (container process thinks it is PID 1).
  - `net`: Network isolation (private IP loopbacks and interfaces).
  - `mnt`: Mount point isolation (private filesystem root).
  - `ipc`: Inter-process communication isolation.
  - `uts`: Hostname isolation.
- **Control Groups (cgroups) (What a container can *use*)**:
  - Restricts resource allocations. You can specify a container can use a maximum of `512MB` RAM and `0.5` CPU cores, preventing a single container from starving the host resource pool.

### 2. Union File System (UnionFS)
Docker images are built from stacked, read-only layers. When you start a container, Docker adds a thin, writeable "container layer" on top of the image stack. All file writes inside the running container occur in this writeable layer, using **Copy-on-Write (CoW)**.

---

## STEP 5: TROUBLESHOOTING

### 1. Cannot Connect to Docker Daemon
- **Error**: `Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?`
- **Cause**: The docker service is stopped, or your user does not belong to the `docker` group.
- **Fix**: Start the service: `sudo systemctl start docker`. Add your user to the group: `sudo usermod -aG docker $USER` and log back in.

### 2. Container Exits Immediately
- **Error**: Container starts, but stops immediately; running `docker ps -a` shows exit code `0` or `1`.
- **Cause**: A Docker container stays alive only as long as its primary foreground process (PID 1) is running. If the command runs in the background (like starting a service daemon), the container terminates immediately.
- **Fix**: Ensure your CMD keeps a process running in the foreground (e.g. use `nginx -g "daemon off;"`).

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between Virtual Machines and Docker Containers?
  - **A**: VMs virtualize hardware and require a Guest OS. Containers virtualize the OS kernel and share the host kernel, making them lightweight and fast.
- **Q**: How do you delete a container that is currently running?
  - **A**: Run `docker rm -f <container_name>` (sends SIGKILL to stop it first, then deletes it).

### 2. Intermediate Questions
- **Q**: What is the difference between a bind mount and a named volume?
  - **A**: A bind mount maps a specific path on the host machine to the container (good for local dev). A named volume is managed entirely by Docker inside its storage directory (`/var/lib/docker/volumes/`).

### 3. Advanced Questions
- **Q**: Explain how Copy-on-Write (CoW) works in Docker's storage driver.
  - **A**: If a container needs to modify an existing file belonging to a read-only image layer, it copies the file up to the writeable container layer first before performing the edit.

### 4. Scenario-Based Questions
- **Q**: *"A database container crashes, and all data is lost. You find that the team mapped host storage via `/tmp/db` using a bind mount. Why was this data lost, and how do you configure it for production?"*
  - **A**: `/tmp` is wiped on host reboot. For production, map data to a dedicated named volume (`docker volume`) or use a directory outside `/tmp` (e.g. `/var/lib/myapp/data`).

---

## STEP 7: REAL COMPANY USE CASES

### 1. Netflix (Container Deployment Scale)
Netflix runs thousands of batch processing microservices. They containerize each video-encoding task, allowing them to spin up containers in seconds across AWS EC2 instances, execute the encoding, and terminate them instantly, maximizing compute efficiency.

---

## STEP 8: PROJECT

Let's write a script to monitor and report container memory usage:

```bash
#!/bin/bash
# docker_monitor.sh - Monitor container memory stats

echo "=== CONTAINER RESOURCE STATS ==="
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"
echo "================================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Run a container with memory restricted to 256MB using the `-m` flag.
2. Create an isolated Docker bridge network called `dev-net`.
3. Launch two containers in `dev-net` and test if they can ping each other using their container names.
4. Clean up all stopped containers and unused networks using a prune command.
5. Retrieve the raw logs of a stopped container.

### Debugging Tasks (5)
1. **Scenario**: You get `bind: address already in use` when starting a container. *Fix*: Change the host port mapping (left port) to a port that is not in use.
2. **Scenario**: A container fails to start showing `exec format error`. *Fix*: The image CPU architecture (e.g. arm64/Apple Silicon) does not match the host CPU architecture (amd64). Rebuild for the target host architecture.
3. **Scenario**: A mounted volume shows `Permission denied` inside the container when writing files. *Fix*: Verify the host directory has write permissions for the user ID running the container process.
4. **Scenario**: Docker commands return `Permission denied` unless prefixed with `sudo`. *Fix*: Add your user to the `docker` group.
5. **Scenario**: Container logs show `OOM Killed`. *Fix*: Increase container memory limit or optimize the application memory utilization.

---

## STEP 10: REVISION NOTES

### Core Cheat Sheet Commands
- `docker run -d -p <host>:<container> <image>`: Start container in background.
- `docker ps`: List running containers.
- `docker stop <name>`: Stop container.
- `docker rm <name>`: Delete container.
- `docker images`: List downloaded images.
- `docker rmi <id>`: Delete image.
- `docker logs <name>`: View container output logs.
- `docker network ls`: List networks.
- `docker volume ls`: List volumes.
- `docker system prune -a`: Clean up all unused docker resources.
