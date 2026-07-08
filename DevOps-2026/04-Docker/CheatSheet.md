# 📋 Docker Revision Notes & Cheat Sheet

A concise quick-reference resource containing common Docker commands, volume types, and compose lifecycle workflows.

---

## 1. Quick Revision Notes

* **Hypervisor vs Engine**: VMs use hypervisors to virtualize hardware; Docker uses container engines to virtualize the host Linux kernel.
* **Namespaces**: Isolate processes (PID), networks (NET), mount paths (MNT), hostnames (UTS), and users.
* **cgroups**: Enforce hardware resource constraints (Memory limits, CPU shares, I/O rates).
* **Storage Mounts**: `Volumes` are managed by Docker; `Bind Mounts` map arbitrary host paths to the container.
* **Bridge Network**: The default network driver that assigns private IPs to containers on the same host.

---

## 2. Command Quick Reference

### Managing Containers
* `docker run -d -p 80:80 <image>` - Run image in background, mapping port 80.
* `docker ps -a` - List all containers (running and stopped).
* `docker stop <container>` - Send SIGTERM to stop a container.
* `docker rm -f <container>` - Force-delete a running container.
* `docker exec -it <container> sh` - Open an interactive shell inside a container.

### Managing Images
* `docker build -t <tag> .` - Build an image from a Dockerfile.
* `docker images` - List all local images.
* `docker rmi <image>` - Delete a local image.
* `docker history <image>` - Display size and commands of image layers.

### Diagnostics & Volumes
* `docker logs -f --tail 50 <container>` - Stream the last 50 lines of logs.
* `docker stats` - Real-time CPU, RAM, and network usage.
* `docker inspect <container>` - Detailed JSON metadata of container/image.
* `docker volume ls` - List all persistent volumes.
* `docker system prune -a --volumes` - Reclaim disk space by cleaning up unused resources.

### Docker Compose
* `docker compose up -d` - Build and start all services in the background.
* `docker compose ps` - List services managed by compose.
* `docker compose down -v` - Stop services and delete volumes.

---

## 3. Summary

Docker is the foundation of modern cloud-native architectures. By packaging application runtimes into isolated, immutable containers, it ensures that your application runs identically in development, testing, and high-scale production networks.
