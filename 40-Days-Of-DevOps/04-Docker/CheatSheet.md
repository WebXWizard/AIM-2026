# 📋 Docker & Docker Compose Cheat Sheet

A comprehensive quick-reference guide for Docker and Docker Compose command-line execution.

---

## 📦 Container Lifecycle
* **`docker run -d -p 80:80 --name web nginx`** - Runs Nginx in detached mode (`-d`), mapping host port 80 to container port 80.
* **`docker ps`** - Lists all running containers.
* **`docker ps -a`** - Lists all containers (running and stopped).
* **`docker stop <id/name>`** - Stops a running container (sends `SIGTERM`).
* **`docker kill <id/name>`** - Force-stops a container (sends `SIGKILL`).
* **`docker start <id/name>`** - Starts a stopped container.
* **`docker restart <id/name>`** - Restarts a container.
* **`docker rm <id/name>`** - Deletes a stopped container (use `-f` to force delete a running container).

---

## 🖼️ Images Management
* **`docker build -t app:v1.0 .`** - Builds a Docker image using the `Dockerfile` in the active directory.
* **`docker images`** - Lists all local Docker images.
* **`docker rmi <image-id>`** - Deletes a local Docker image.
* **`docker pull <image>`** - Downloads an image from Docker Hub / Registry.
* **`docker tag app:v1.0 myregistry.com/app:v1.0`** - Tags an image for a custom registry.
* **`docker push myregistry.com/app:v1.0`** - Pushes tagged image to custom registry.

---

## 🛠️ Diagnostics & Access
* **`docker logs -f <name>`** - Follows/streams container output logs in real time.
* **`docker exec -it <name> sh`** - Opens an interactive shell session inside a running container.
* **`docker inspect <name>`** - Returns detailed JSON metadata configuration of a container/image.
* **`docker port <name>`** - Displays mapped ports of a container.
* **`docker stats`** - Streams live CPU, RAM, and network utilization metrics of active containers.

---

## 🧹 System Cleanup
* **`docker system prune -a`** - Deletes all unused containers, networks, images, and build caches.
* **`docker volume prune`** - Deletes all dangling storage volumes.
* **`docker image prune`** - Deletes all dangling/untagged images.

---

## 🐙 Docker Compose
* **`docker compose up -d`** - Launches a compose stack in the background.
* **`docker compose down`** - Stops and removes containers and networks in the stack.
* **`docker compose down -v`** - Stops stack and deletes associated named volumes.
* **`docker compose ps`** - Lists status of all containers managed by the active compose file.
* **`docker compose logs -f <service>`** - Follows logs for a specific compose service.
* **`docker compose exec <service> sh`** - Accesses container shell for a compose service.
