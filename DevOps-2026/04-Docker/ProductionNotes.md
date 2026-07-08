# 🏭 Production Operations & Best Practices: Docker

This document details how companies manage containers in production, optimize layer caching, secure process boundaries, and avoid common runtime mistakes.

---

## 1. Production Example: Secure Container Lifecycle in CI/CD

In corporate Kubernetes clusters, we enforce security audits on container images at every stage of the pipeline:

```text
 [Developer Commit] ──> [SonarQube Static Scan] ──> [Docker Build] ──> [Trivy Vulnerability Scan] ──> [Push to AWS ECR]
```

1. **Static Analysis**: Lint Dockerfiles (`hadolint`) to enforce best practices (e.g. banning `root` execution).
2. **Build and Tag**: Generate timestamped, immutable tags (avoiding the `latest` tag).
3. **Vulnerability Scanning**: Use scanner tools like **Trivy** or **Clair** to audit image layers for known vulnerabilities (CVEs). If high/critical vulnerabilities are found, the build is blocked.
4. **Push to Private Registry**: Securely store compiled images in registries like AWS Elastic Container Registry (ECR).

---

## 2. Real DevOps Scenario: Optimizing Image Size and Layer Cache

### Problem
A CI/CD build pipeline took 8 minutes to compile and package a simple Java Spring Boot container, consuming excessive network bandwidth because the final image size was 850MB.

### Root Cause
1. **Inefficient Dockerfile**: The developer copied code first, then ran `mvn install`. This invalidated the layer cache for subsequent dependencies whenever a single code character changed.
2. **Unoptimized Base Image**: The image used `openjdk:17` (which is based on Ubuntu/Debian and contains JDK compilers and shell utilities).

### Resolution
1. Rewrote the Dockerfile to leverage multi-stage builds and lighter base images:
   ```dockerfile
   # Stage 1: Build dependency cache
   FROM maven:3.8-openjdk-17-slim AS build
   WORKDIR /app
   COPY pom.xml .
   RUN mvn dependency:go-offline
   COPY src/ ./src/
   RUN mvn package -DskipTests

   # Stage 2: Runtime environment
   FROM eclipse-temurin:17-jre-alpine
   WORKDIR /app
   COPY --from=build /app/target/app.jar app.jar
   USER guest
   EXPOSE 8080
   ENTRYPOINT ["java", "-jar", "app.jar"]
   ```
2. **Result**: Build times dropped from 8 minutes to 45 seconds (due to dependency caching), and the final image size was reduced from 850MB to **145MB**.

---

## 3. Security Best Practices

1. **Never Run as Root**: Force the container process to run as an unprivileged user (`USER node` or `USER 10001`). If a process escapes the container, it will only have unprivileged access on the host.
2. **Make Root Filesystem Read-Only**: Prevent attackers from downloading or installing malicious binaries inside a container at runtime:
   ```bash
   docker run --read-only nginx
   ```
3. **Scan for Vulnerabilities**: Scan images regularly using Trivy:
   ```bash
   trivy image node-app:v1.0
   ```

---

## 4. Performance Optimization

1. **Leverage Docker Layer Cache**: Always copy package lists (`package.json` or `requirements.txt`) and run dependencies installations *before* copying the application source code.
2. **Minimize Image Layers**: Combine multi-line `RUN` commands using `&&` and `\` to prevent generating unnecessary intermediate layers:
   ```dockerfile
   RUN apt-get update && apt-get install -y \
       curl \
       git \
       && rm -rf /var/lib/apt/lists/*
   ```
3. **Use `.dockerignore`**: Prevent copying build modules (`node_modules`), secrets (`.env`), or local git folders (`.git/`) into the build context, reducing build times.

---

## 5. Common Configuration Mistakes

* **Using the `latest` Image Tag**: Deploying containers using the `latest` tag in production. If a base image breaks on the registry, your auto-scaling groups will pull the broken image and crash.
* **Storing Secrets in Dockerfiles**: Hardcoding database passwords or API keys in `ENV` instructions. Anyone with access to the image can view these secrets using `docker inspect`.
* **Not Setting Memory Limits**: Running containers without configuring `--memory` limits. If a process experiences a memory leak, it can consume all host RAM and crash the server.
