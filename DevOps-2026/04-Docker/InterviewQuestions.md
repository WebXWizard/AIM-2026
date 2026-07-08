# ❓ Chapter 4 Interview Questions: Docker Mastery

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. Explain the difference between a Docker Image and a Docker Container.
**Answer**:
* **Docker Image**: An immutable, read-only template defined by a Dockerfile. It consists of multiple read-only layers representing system libraries, dependencies, and code configurations. It has no execution state.
* **Docker Container**: A runnable, isolated instance of a Docker image. It is created by adding a thin, writable "container layer" on top of the image's read-only layers. It executes processes using the host kernel.

#### Q2. What does the `-p` (or `--publish`) flag do in the `docker run` command?
**Answer**: It configures port forwarding by mapping a port on the host machine to a port inside the container (e.g. `-p 8080:80` maps host port 8080 to container port 80), permitting external network requests to reach the containerized application.

---

### B. Intermediate Level

#### Q3. Explain the difference between a Docker Volume and a Bind Mount.
**Answer**:
* **Volume**: Managed entirely by Docker in a designated directory on the host (`/var/lib/docker/volumes/`). It is isolated from direct host filesystem edits and is the preferred way to persist data (especially for databases).
* **Bind Mount**: Maps a file or folder from *anywhere* on the host machine to a path inside the container. Any edits on the host are instantly reflected inside the container, making it ideal for code mounting during local development.

#### Q4. Explain the difference between `CMD` and `ENTRYPOINT` in a Dockerfile.
**Answer**:
* **`ENTRYPOINT`**: Defines the default executable command that runs when the container starts. It cannot be easily overridden by command-line arguments.
* **`CMD`**: Defines default arguments passed to the `ENTRYPOINT` or the default command. It is easily overridden by passing custom arguments at the end of the `docker run` command.

---

### C. Advanced Level

#### Q5. What does Exit Code 137 mean, and how does the kernel trigger it?
**Answer**: Exit Code 137 indicates the container process was force-terminated (received `SIGKILL`) by the operating system kernel.
* **Why**: The process exceeded the memory limit defined in cgroups, triggering the kernel's Out-Of-Memory (OOM) killer. The OOM Killer terminates the process immediately to protect the host's stability.
* **Calculation**: The exit code is `128 + 9 (SIGKILL value) = 137`.

#### Q6. Why are multi-stage builds critical for production containers?
**Answer**: Multi-stage builds are critical for optimization and security:
1. **Reduce Image Size**: By separating the compile environment (using heavy SDKs like Maven or Golang base images) from the runtime environment (using lightweight runtimes like Alpine or distroless), we copy only the final compiled binary, lowering image sizes by up to 90%.
2. **Improve Security**: By omitting compilers, package managers, and development utilities from the final production image, we dramatically lower the attack surface (vulnerabilities list / CVEs) available to potential attackers.

---

### E. HR & Scenario Level

#### Q7. A container crashes immediately on startup. Walk me through your diagnostics workflow.
**Answer**: I follow a structured troubleshooting process:
1. **Check Logs**: Run `docker logs <container-id>` to check the application stdout/stderr outputs for configuration exceptions.
2. **Inspect Exit Code**: Run `docker inspect <container-id> --format='{{.State.ExitCode}}'` to check the exit status.
3. **Run with Interactive Shell**: If logs are empty, override the entrypoint to debug interactively:
   ```bash
   docker run -it --entrypoint sh <image-name>
   ```
4. **Check Resources**: Verify if the process crashed due to OOM (`Exit Code 137`) by inspecting state metadata.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which Linux kernel feature limits CPU and memory usage for a container?
   * A) Namespaces
   * B) Control Groups (cgroups) (Correct)
   * C) SELinux
   * D) Systemd
2. Which namespace isolates network interfaces and port bindings?
   * A) MNT
   * B) PID
   * C) NET (Correct)
   * D) UTS
3. What is the writeable layer of a running container called?
   * A) Image layer
   * B) Container layer (Correct)
   * C) Staging layer
   * D) Mount layer
4. Which directory serves as the default storage root for Docker volumes on Linux?
   * A) `/etc/docker`
   * B) `/var/lib/docker/volumes` (Correct)
   * C) `/opt/docker`
   * D) `/var/run/docker`
5. Which Dockerfile instruction defines the command that always runs and cannot be overridden?
   * A) `CMD`
   * B) `RUN`
   * C) `ENTRYPOINT` (Correct)
   * D) `COPY`
6. What exit code corresponds to an Out-Of-Memory (OOM) killer termination?
   * A) 1
   * B) 137 (Correct)
   * C) 255
   * D) 0
7. What command removes all stopped containers, unused networks, and dangling images?
   * A) `docker rm -f`
   * B) `docker system prune` (Correct)
   * C) `docker rmi`
   * D) `docker compose down`
8. Which Docker network driver shares the host's networking stack directly?
   * A) Bridge
   * B) Host (Correct)
   * C) Overlay
   * D) None
9. What Docker Compose command stops containers and deletes their associated volumes?
   * A) `docker compose stop`
   * B) `docker compose down -v` (Correct)
   * C) `docker compose rm`
   * D) `docker compose down`
10. Which Dockerfile instruction copies files from local host builds but *also* supports URL extraction?
    * A) `COPY`
    * B) `ADD` (Correct)
    * C) `VOLUME`
    * D) `FROM`

### B. 10 Theory Questions
1. Describe how Copy-on-Write (CoW) optimizes storage inside container layers.
2. Explain the monolithic container architecture difference between Virtual Machines and Docker.
3. What is the role of the Container Runtime Interface (CRI) in orchestration platforms?
4. How do namespaces isolate mounting paths in Linux?
5. Describe the lifecycle states of a container.
6. What is the purpose of the `.dockerignore` file and what should be listed inside?
7. Explain the difference between a dangling image and an unused image.
8. How does bridge networking assign IP addresses to containers?
9. Explain what the Docker daemon (`dockerd`) does.
10. How do multi-stage Dockerfiles reduce security vulnerabilities?

### C. 10 Practical Terminal Tasks
1. Run a container named `web` in the background, mapping host port `8080` to container port `80`.
2. Inspect the IP address of a running container using a formatting query.
3. Access the interactive shell `/bin/bash` of a running database container.
4. Mount a local directory `/tmp/dev_html` to `/usr/share/nginx/html` inside a container.
5. Create a named volume `prod_data` using the Docker CLI.
6. View live CPU and memory utilization statistics for all running containers.
7. Tag an image `app:v1.0` for a custom registry at `myregistry.com/app:v1.0`.
8. Create a custom bridge network named `secure_app_net`.
9. Stop all running containers on a host in a single command.
10. Display the history and layer sizes of a target image.

### D. 5 Scenario Questions
1. **Scenario**: A container running a database crashes, and when you restart it, all user data is gone. Why does this happen and how do you prevent it?
2. **Scenario**: Two containers need to resolve each other by container name (e.g. `api` connecting to `db`), but ping fails using names. How do you fix this network resolution issue?
3. **Scenario**: You run a build, and it takes 15 minutes downloading package modules every time you make a code typo. How do you rewrite the Dockerfile to speed up builds using layer caching?
4. **Scenario**: Your host server disk runs out of space. You find `/var/lib/docker/` is consuming 100GB. How do you safely audit and clean up this space without destroying active production containers?
5. **Scenario**: You want to run a script inside a container that modifies the host's system time, but the container returns `Operation not permitted`. How do you resolve this capability constraint?
