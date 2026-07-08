# DevOps Intern Study Guide: Core Dockerfiles Mastery

As a DevOps Intern, you should be able to write Dockerfiles for the most common application stacks from memory.

---

## 🏗️ Dockerfile Fundamentals

Every standard Dockerfile follows a simple logical pipeline:

```text
  Base Image (FROM)
        │
        ▼
  Create Workspace (WORKDIR)
        │
        ▼
  Copy Dependency files (COPY package.json / requirements.txt)
        │
        ▼
  Install Dependencies (RUN npm install / pip install)
        │
        ▼
  Copy Application Source Code (COPY . .)
        │
        ▼
  Expose Port (EXPOSE)
        │
        ▼
  Start Application Command (CMD)
```

---

## 📂 Core Dockerfile Templates

### 1. Node.js Dockerfile (Most Asked)

#### Project Structure:
```text
node-app/
├── package.json
├── package-lock.json
├── server.js
└── Dockerfile
```

#### Dockerfile:
```dockerfile
FROM node:22-alpine

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
```

* **FROM node:22-alpine**: Lightweight Node.js base image.
* **WORKDIR /app**: Creates and changes directory to `/app` inside the container.
* **COPY package*.json ./**: Copies dependencies index to utilize layer caching.
* **RUN npm install**: Installs dependencies.
* **COPY . .**: Copies rest of the source code.
* **EXPOSE 3000**: Documents container listening port.
* **CMD ["npm", "start"]**: Default command executed at launch.

#### Build & Run Commands:
```bash
docker build -t node-app .
docker run -p 3000:3000 node-app
```

---

### 2. Python Flask Dockerfile

#### Project Structure:
```text
python-app/
├── app.py
├── requirements.txt
└── Dockerfile
```

#### Dockerfile:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

#### 🎙️ Interview Questions:
* **Why do we copy `requirements.txt` first?**
  - *Answer*: To separate dependency installations from code changes. Since dependencies change less frequently than source code, this ensures Docker reuses the cached layer containing installed packages.
* **Why use the `slim` image?**
  - *Answer*: Slim images contain only the bare minimum files required to run Python, drastically reducing the image footprint compared to the default heavy Debian-based Python images.

---

### 3. Django Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

---

### 4. Java Spring Boot Dockerfile

#### Project Structure:
```text
spring-app/
├── target/
│   └── app.jar
└── Dockerfile
```

#### Dockerfile:
```dockerfile
FROM openjdk:21-jdk-slim

WORKDIR /app

COPY target/*.jar app.jar

EXPOSE 8080

CMD ["java", "-jar", "app.jar"]
```

#### Build & Run Commands:
```bash
# Compile and package jar locally first
mvn clean package

# Containerize
docker build -t spring-app .
docker run -p 8080:8080 spring-app
```

---

### 5. Java Maven Multi-Stage Dockerfile (Interview Favorite)

```dockerfile
# Build Stage
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /app
COPY . .
RUN mvn clean package -DskipTests

# Runtime Stage
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/target/*.jar app.jar
EXPOSE 8080
CMD ["java", "-jar", "app.jar"]
```

#### 💡 Why Multi-Stage?
Without multi-stage, the final image retains the Maven build tool,JDK, compiler packages, and local caches, resulting in an image size of **1GB+**. With multi-stage builds, the compile tools are discarded, leaving only the JRE and the compiled JAR, shrinking the final image to **~200MB**.

---

### 6. React Application Dockerfile (Single-stage vs Nginx Production)

#### Standard Development Build:
```dockerfile
FROM node:22-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

#### Nginx Production Serving Build:
```dockerfile
# Build Stage
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Production Web Server Stage
FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

### 7. Next.js Dockerfile

```dockerfile
FROM node:22-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

---

### 8. Go Dockerfile

```dockerfile
FROM golang:1.24
WORKDIR /app
COPY . .
RUN go build -o app
EXPOSE 8080
CMD ["./app"]
```

---

### 9. Nginx Static Website Dockerfile

```dockerfile
FROM nginx:alpine
COPY . /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

## 🔍 Dockerfile Instructions Reference

* **`FROM`**: Defines the base parent image (e.g. `FROM ubuntu`).
* **`WORKDIR`**: Sets the active working directory path for all subsequent instructions.
* **`COPY`**: Copies local files/folders from the host build context into the container filesystem.
* **`ADD`**: Similar to COPY, but also allows copying remote files via URL and automatically extracts local tar archives.
* **`RUN`**: Executes shell commands *during the image build stage* (creates new layers).
* **`CMD`**: Specifies the default command to execute *when the container launches*. Can be overridden at runtime.
* **`ENTRYPOINT`**: Configures a container to run as an executable. Arguments passed at runtime are appended to the entrypoint.
* **`EXPOSE`**: Acts as documentation indicating which network ports the container intends to listen on.
* **`ENV`**: Sets persistent environment variables inside the container environment.
* **`ARG`**: Defines build-time variables that can be passed to Docker during compilation but do not persist in the final running image.

---

## 🎙️ Expected Interview Questions

### 1. Beginner Level
* **What is a Dockerfile?**
  - *Answer*: A plain text document containing a sequence of instructions used to automate the building of a Docker container image.
* **What is the difference between an Image and a Container?**
  - *Answer*: An Image is a read-only, static template representing your application filesystem. A Container is a live, running instance of that image containing a writable layer on top.
* **What is the default command executor in a Dockerfile?**
  - *Answer*: `CMD` defines the default executable.

### 2. Intermediate Level
* **What is the difference between `CMD` and `ENTRYPOINT`?**
  - *Answer*: `CMD` specifies a default command that can be easily overridden by appending a new command at the end of `docker run`. `ENTRYPOINT` defines a fixed executable that cannot be easily overridden; instead, any arguments passed during `docker run` are appended to the entrypoint command.
* **What is `.dockerignore`?**
  - *Answer*: A configuration file containing pattern globs of files (like `.git`, `/node_modules`, build logs) that should be excluded from the Docker build context to shrink transmission sizes and protect secrets.

### 3. Advanced Level
* **What is a Distroless image?**
  - *Answer*: A minimal image containing only your compiled application and its direct runtime dependencies. It contains no shell, package managers, or standard system utilities, maximizing security and minimizing size.
* **Why should you use a non-root user inside containers?**
  - *Answer*: By default, containers run as root. If an attacker exploits an application vulnerability and escapes the container namespace boundary, they would gain root privileges on the host system. Specifying a non-root user prevents host privilege escalation.
