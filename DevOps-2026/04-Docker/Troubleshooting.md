# 🐞 Docker Troubleshooting Runbook

This document describes common Docker errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Container Force Terminated (Exit Code 137)

### Why the error occurs
The container process exceeded the memory limit defined in cgroups. The kernel Out-Of-Memory (OOM) killer terminated the process immediately (sent `SIGKILL`).

### How to identify it
Check container state details:
```bash
docker inspect <container_id> --format='{{.State.ExitCode}} {{.State.OOMKilled}}'
```
*Output showing `137 true` confirms OOM termination.*

### How to resolve it
1. Increase memory limits in `docker run` or `docker-compose.yml` (e.g. change limit from 256M to 512M).
2. Profile the application for memory leaks.
3. If host RAM is exhausted, add more physical swap space or allocate more RAM to the host.

---

## 2. Docker Daemon Permission Denied ("Permission denied while trying to connect...")

### Why the error occurs
The current user does not have permission to access the Docker socket file (`/var/run/docker.sock`), which is owned by root and group `docker`.

### How to identify it
Running standard docker commands returns:
```text
docker: permission denied while trying to connect to the Docker daemon socket at unix:///var/run/docker.sock
```

### How to resolve it
1. Add the current user to the `docker` group:
   ```bash
   sudo usermod -aG docker $USER
   ```
2. Reload group privileges:
   ```bash
   newgrp docker
   ```
3. Verify connection:
   ```bash
   docker ps
   ```

---

## 3. Port Collision ("port is already allocated")

### Why the error occurs
You are trying to map a host port to a container port, but the host port is already bound by another container or process.

### How to identify it
Booting the container returns:
```text
docker: Error response from daemon: driver failed programming external connectivity on endpoint: Bind for 0.0.0.0:80 failed: port is already allocated.
```

### How to resolve it
1. Identify the process using the port on the host:
   ```bash
   sudo ss -tulpn | grep :80
   ```
2. If it is an active Docker container, stop it:
   ```bash
   docker stop <container_name>
   ```
3. Otherwise, map the new container to a different host port (e.g. `-p 8080:80`).
