# ❓ Phase 4 Interview Questions: Docker Mastery (50+ Questions)

This compilation contains 50+ Docker and containerization interview questions and answers, covering internal runtimes, networking, volumes, and optimization.

---

## 📂 Section 1: Core Concepts & Architecture (1–25)

#### 1. What is Docker and how does it differ from a Virtual Machine?
Docker is an open-source platform that automates application deployment inside lightweight, portable containers.
- **Docker**: Shares the host OS kernel and uses Linux namespaces and cgroups to isolate processes. It has virtually no startup delay and minimal performance overhead.
- **VMs**: Include a full guest OS, virtual hardware drivers, and run on a hypervisor. They are heavy, resource-intensive, and take minutes to boot.

#### 2. What is a Docker Image?
A read-only template containing instructions to build a container. It consists of multiple read-only layers stacked on top of each other, defined in a Dockerfile.

#### 3. What is a Docker Container?
A running instance of a Docker image. It is isolated from the host and other containers, and consists of the read-only image layers plus a thin, writable container layer on top.

#### 4. How does the Docker Daemon (`dockerd`) work?
It is a background service running on the host that listens for Docker API requests and manages Docker objects like images, containers, networks, and volumes.

#### 5. What are Linux Namespaces and how does Docker use them?
A Linux kernel feature that provides process isolation. Docker uses namespaces to ensure container processes cannot see or interact with the host or other containers. Key namespaces include:
- `pid` (processes)
- `net` (network interfaces)
- `mnt` (mount points)
- `ipc` (interprocess communications)
- `uts` (hostname)
- `user` (user mappings)

#### 6. What are Control Groups (cgroups) in Docker?
A Linux kernel feature that limits, logs, and isolates the resource usage (CPU, RAM, Disk I/O, Network) of a collection of processes. This prevents a single container from causing host starvation.

#### 7. What is the Union File System (UnionFS)?
A filesystem service that allows files and directories of separate filesystems (known as branches) to be transparently overlaid, creating a single coherent filesystem. Docker uses UnionFS (typically overlay2) to stack image layers.

#### 8. What is the Copy-on-Write (CoW) strategy?
Docker uses CoW to share image files efficiently. If a container needs to modify a file present in the read-only image layer, it copies the file up to the thin writable layer and applies the changes there, leaving the base image layer unchanged.

#### 9. What is a Docker registry?
A storage and distribution system for Docker images (e.g., Docker Hub, Amazon ECR, Sonatype Nexus).

#### 10. Explain the difference between `docker run` and `docker start`.
* `docker run` creates a *new* container from an image and starts it.
* `docker start` boots up an *existing, stopped* container.

#### 11. What is the difference between `docker exec` and `docker run`?
* `docker exec` runs a new command *inside an already running* container.
* `docker run` spins up a *new* container and executes the default startup command.

#### 12. What does the `-p` (or `--publish`) flag do in `docker run`?
Maps a port on the host machine to a port inside the container, allowing external traffic to reach the containerized service (e.g., `-p 8080:80` maps host port 8080 to container port 80).

#### 13. What is the difference between `-p` and `-P`?
* `-p` maps a *specifically designated* host port to a container port.
* `-P` (uppercase) maps *all exposed ports* inside the container to random, high-numbered ports on the host.

#### 14. What does the `-v` (or `--volume`) flag do?
Mounts a storage volume or host folder inside a container to persist data.

#### 15. What is a Docker Volume?
A directory managed by Docker on the host filesystem (usually `/var/lib/docker/volumes/`). It is the preferred way to persist container data as it is isolated from host OS configurations.

#### 16. What is a Bind Mount?
A file or folder located anywhere on the host machine that is mounted into a container. Unlike volumes, any changes made on the host are instantly reflected inside the container, and vice versa.

#### 17. What is a `tmpfs` mount?
A temporary mount that stores data in the host's system memory (RAM) instead of writing it to disk. Data is lost when the container stops.

#### 18. What is the default networking mode for Docker containers?
The **Bridge** network. Docker creates a virtual bridge interface (`docker0` by default) and assigns a private IP to each container launched on it.

#### 19. What is the Docker Host networking mode?
A network configuration where the container shares the host machine's networking namespace directly. The container does not get its own IP address and binds directly to host ports.

#### 20. What is the Overlay network driver in Docker?
A driver that enables communication between containers running on different physical hosts (typically configured in Docker Swarm or Kubernetes clusters) without needing OS-level routing.

#### 21. Explain the "none" network driver.
A driver that disables all network access for a container. The container only has a loopback interface (`127.0.0.1`) and cannot connect to the internet or other containers.

#### 22. What is a Dockerfile?
A text document containing all the sequential command instructions a user can run to assemble a Docker image.

#### 23. What is the purpose of the `.dockerignore` file?
It prevents specified files and directories (like `node_modules`, log files, or `.git`) in the host directory from being sent as build context to the Docker daemon, speeding up builds and preventing security leaks.

#### 24. Explain the difference between `CMD` and `ENTRYPOINT` in a Dockerfile.
* `ENTRYPOINT` defines the executable command that *always* runs when the container starts. It cannot be easily overridden.
* `CMD` defines default arguments passed to the `ENTRYPOINT` or the default command. It *is* easily overridden by passing arguments at the end of the `docker run` command.

#### 25. What is a multi-stage Dockerfile build?
A feature that allows you to use multiple `FROM` instructions in a single Dockerfile. You can compile or build assets in temporary early stages (e.g., with heavy compilers/SDKs) and copy only the final artifacts to a minimal runtime image, reducing image sizes significantly.

---

## 🛠️ Section 2: Best Practices & Troubleshooting (26–50+)

#### 26. Why is it bad practice to run applications as root inside a container?
If an attacker compromises the containerized application and breaks out of the container (container escape), they will gain root permissions on the host system.

#### 27. How do you run a container as a non-root user?
1. Create a user inside the Dockerfile: `RUN adduser -D appuser`
2. Specify the user: `USER appuser`
3. Ensure the user has permissions on required folders.

#### 28. What is container sprawl and how do you prevent it?
The accumulation of stopped, unused containers and dangling images over time, which consumes disk space. Prevent it by running `docker system prune` regularly or running containers with the `--rm` flag to delete them automatically when they exit.

#### 29. What does Exit Code 137 mean?
It indicates the container was terminated by the host system's Out-Of-Memory (OOM) killer because it exceeded RAM limits (SIGKILL was sent to the container process).

#### 30. How do you limit memory and CPU consumption of a container?
Use resource flags in the `docker run` command:
```bash
docker run -d --memory="512m" --cpus="1.5" nginx
```

#### 31. Explain the difference between `docker compose up` and `docker compose start`.
* `docker compose up` builds, creates, and starts containers defined in the `docker-compose.yml` file, applying configuration updates.
* `docker compose start` only boots up *existing, stopped* services.

#### 32. What is the difference between `docker compose down` and `docker compose stop`?
* `docker compose down` stops the containers and *deletes* them, along with associated networks.
* `docker compose stop` only pauses the containers without deleting them.

#### 33. Why should you avoid using `:latest` tags in production?
The `:latest` tag is dynamic. If a registry image updates, redeploying with `:latest` will fetch the new version, leading to unpredictable builds, breaking changes, and lack of reproducibility.

#### 34. What is a dangling image?
An image that has no name or tag, and is not associated with any active container (often displayed as `<none>:<none>` in `docker images`). It is usually created when rebuilding an image with the same name/tag.

#### 35. How do you view logs of a container that exited?
Run `docker logs <container-id>`. As long as the container is not deleted (`docker rm`), its log file remains on the host.

#### 36. What is the difference between `COPY` and `ADD` in a Dockerfile?
* `COPY` is straightforward; it copies files and folders from the local host build context to the container.
* `ADD` does the same but also supports extracting local tar archives automatically and downloading files from remote URLs (not recommended for security/size reasons).

#### 37. What is container orchestration?
The automation of the deployment, scaling, management, networking, and availability of containers across a cluster of nodes (e.g., Kubernetes, Docker Swarm).

#### 38. How does Docker's DNS resolution work inside custom networks?
Docker runs an internal DNS server at `127.0.0.11` for custom networks. Containers can resolve other containers on the same network using their container name or service alias.

#### 39. What is a storage driver in Docker?
A plugin that manages the image and container layers on the host (e.g., `overlay2`, `devicemapper`, `btrfs`). `overlay2` is the modern default for Linux systems.

#### 40. Can you run a GUI application inside a Docker container?
Yes, by sharing the host's X11 socket with the container (mounting `/tmp/.X11-unix` and passing the `DISPLAY` environment variable), though it is not standard practice.

#### 41. What is the difference between a virtual machine hypervisor and a container engine?
* A hypervisor abstracts physical hardware to run a full guest OS.
* A container engine (like Docker) abstracts the host OS kernel to run isolated user-space processes.

#### 42. Explain what `docker inspect` does.
It returns low-level system configuration metadata for a container, image, network, or volume in JSON format.

#### 43. What does `docker stats` show?
A live resource consumption feed for running containers, displaying CPU usage, memory limit/usage, network I/O, and block I/O.

#### 44. How do you pass environment variables to a container at runtime?
Use the `-e` flag in the command line:
```bash
docker run -e DB_HOST=10.0.0.5 -d app-image
```
Or reference an environment file: `--env-file .env`.

#### 45. What is the purpose of the `HEALTHCHECK` instruction in a Dockerfile?
It tells Docker how to test the container to check if it is still working correctly (e.g., curling a health endpoint). If the check fails repeatedly, Docker marks the container status as `unhealthy`.

#### 46. What does `docker commit` do and is it recommended?
It creates a new image from a container's current writable layer changes. It is **not recommended** because it produces untraceable, non-reproducible images. Using a Dockerfile is the standard.

#### 47. Explain Docker Swarm.
Docker's native clustering and orchestration engine that allows you to manage a group of Docker hosts as a single virtual system.

#### 48. How do you expose a range of ports in Docker?
```bash
docker run -p 8000-8010:8000-8010 nginx
```

#### 49. What is a build context in Docker?
The set of files and folders located at the path or URL specified in the `docker build` command. These files are sent to the Docker daemon to build the image.

#### 50. How do you see the history and layer sizes of a Docker image?
Run `docker history <image-id>`.
