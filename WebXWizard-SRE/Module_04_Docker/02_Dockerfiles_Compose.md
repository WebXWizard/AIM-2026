# Module 4: Docker - 02: Dockerfiles & Compose

This module covers Dockerfile syntax, multi-stage build optimization, caching patterns, and multi-container orchestration via Docker Compose.

---

## STEP 1: THEORY

### 1. What are Dockerfiles and Docker Compose?
- **Dockerfile**: A text document containing sequential instructions (commands) that Docker executes to assemble a container image.
- **Docker Compose**: A tool for defining and running multi-container Docker applications using a single YAML configuration file.
- **Multi-Stage Build**: A build pattern using multiple `FROM` instructions, allowing you to build artifacts in temporary stages and copy only the final assets to the release image.

### 2. Why Were They Created?
- Before multi-stage builds, production Docker images were bloated with compiler tools, test libraries, and source code, creating large container sizes and security risks.
- Before Docker Compose, running a web app with a database and cache required writing long, complex shell scripts containing multiple `docker run` commands with custom network links.

### 3. What Problem Do They Solve?
- Multi-stage builds decrease image sizes by 80%+, making them faster to deploy and more secure.
- Docker Compose manages multi-container lifecycles (networks, volumes, variables) with a single command (`docker compose up`).

### 4. Real-World Example
A microservice app has a Java Spring Boot backend, a React frontend, and a PostgreSQL database. With Docker Compose, you declare their links in `docker-compose.yml` and boot the entire stack instantly.

### 5. Interview Explanation
> *"A Dockerfile is a recipe file that builds an image layer-by-layer. To optimize it, we place slow-changing instructions (like installing dependencies) at the top and fast-changing instructions (like copying source code) at the bottom to maximize cache reuse. Multi-stage builds separate compilation from runtime execution to create small, clean production images. Docker Compose coordinates multi-container stacks."*

---

## STEP 2: ARCHITECTURE

Here is the flow of a Multi-Stage Build reducing size by separating Build tools from Runtime environment:

```text
  +--------------------------------------------------------------+
  | STAGE 1: Builder Stage (FROM node:18-alpine AS builder)      |
  |                                                              |
  |  1. Install compilation tools & SDKs                         |
  |  2. Download raw package dependencies                        |
  |  3. Run compiler (npm run build) -> Produces: static assets  |
  +------------------------------┬-------------------------------+
                                 │
                                 │ (Only copy final built assets)
                                 ▼
  +--------------------------------------------------------------+
  | STAGE 2: Production Stage (FROM nginx:alpine)                |
  |                                                              |
  |  1. Start with lightweight clean Nginx image (no build SDKs) |
  |  2. COPY --from=builder /app/dist /usr/share/nginx/html      |
  |  3. Package output: Small, clean container image             |
  +--------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Generate Production-Grade Dockerfiles

Here are four production-grade container recipes:

#### A. Node.js (Multi-Stage)
```dockerfile
# Stage 1: Build source
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Runtime
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY --from=builder /app/dist ./dist
EXPOSE 3000
CMD ["node", "dist/server.js"]
```

#### B. Java Spring Boot (Multi-Stage)
```dockerfile
# Stage 1: Build JAR
FROM maven:3.8-openjdk-17 AS builder
WORKDIR /app
COPY pom.xml .
RUN mvn dependency:go-offline
COPY src ./src
RUN mvn clean package -DskipTests

# Stage 2: Runtime JRE
FROM openjdk:17-jdk-slim
WORKDIR /app
COPY --from=builder /app/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

#### C. Python Flask
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

#### D. Nginx
```dockerfile
FROM nginx:alpine
COPY ./dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### 2. Configure a Multi-Container Stack (Docker Compose)
Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  database:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: mydb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - pg-data:/var/lib/postgresql/data
    networks:
      - app-net

  web-api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DB_HOST=database
      - DB_PORT=5432
    depends_on:
      - database
    networks:
      - app-net

volumes:
  pg-data:

networks:
  app-net:
```

---

## STEP 4: DEEP DIVE

### 1. Docker Build Cache Optimization
Each instruction in a Dockerfile (e.g. `RUN`, `COPY`) creates a read-only intermediate layer. When rebuilding an image, Docker checks if the instruction and target files have changed. If not, it reuses the cached layer.
- **Rule**: Put commands that rarely change (like installing packages) before commands that change frequently (like copying source code).
- **Bad Practice**:
  ```dockerfile
  COPY . .
  RUN npm install  # Running this after copy invalidates cache on every single code change!
  ```
- **Good Practice**:
  ```dockerfile
  COPY package*.json ./
  RUN npm install  # Cached unless package.json itself changes
  COPY . .
  ```

---

## STEP 5: TROUBLESHOOTING

### 1. Docker Compose Startup Dependency Order
- **Problem**: Running `docker compose up` starts containers, but the backend API crashes because the database container takes 10 seconds to bootstrap and accept connections.
- **Cause**: The `depends_on` setting only waits for the database container to *start*, not for it to be *ready* to accept network queries.
- **Solution**: Use `healthcheck` inside the database config and configure the API to wait for it:
  ```yaml
  database:
    image: postgres:15-alpine
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user"]
      interval: 5s
      timeout: 5s
      retries: 5
  web-api:
    depends_on:
      database:
        condition: service_healthy
  ```

### 2. Large Image Sizes
- **Problem**: Built Python image is over 1GB in size.
- **Cause**: Using full developer images (like `python:3.9` instead of `python:3.9-slim` or `alpine`), and leaving pip cache directories inside the image layer.
- **Fix**: Use lightweight base images, exclude build files in `.dockerignore`, and use the `--no-cache-dir` flag during installations.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the purpose of the `.dockerignore` file?
  - **A**: It prevents local directories (like `node_modules/`, `.git`, or build logs) from being copied into the Docker build context, reducing build times and container sizes.
- **Q**: How do you boot a multi-container stack in the background using docker-compose?
  - **A**: Run `docker compose up -d`.

### 2. Intermediate Questions
- **Q**: Explain the difference between `CMD` and `ENTRYPOINT` in a Dockerfile.
  - **A**: `ENTRYPOINT` sets the primary executable that cannot be overridden when running the container. `CMD` provides default arguments for that executable, which can be easily overridden via CLI arguments.
- **Q**: Why should you use `npm ci` instead of `npm install` inside a Node.js Dockerfile?
  - **A**: `npm ci` (clean install) enforces strict installation matching the `package-lock.json` file, ensuring identical builds. It is also faster as it skips resolving dependencies.

### 3. Advanced Questions
- **Q**: What happens internally if you combine multiple `RUN` commands into a single line (using `&&` and `\`)?
  - **A**: It collapses the instructions into a single image layer, minimizing overhead and preventing temporary files created in one command from being committed to the layer history.
- **Q**: How do you configure a docker-compose file to scale a backend service to 3 container instances?
  - **A**: Run `docker compose up --scale web-api=3 -d` (ensure the ports mapping does not conflict, e.g., avoid direct mapping like `"5000:5000"`).

### 4. Scenario-Based Questions
- **Q**: *"We updated our React app, but when we build and run the container, the old code still loads. The developer says they pushed the code change. What is the cause?"*
  - **A**: Docker is likely reusing a cached image layer because the copy path instructions haven't changed, or the browser is caching the static files. Rebuild forcing no cache: `docker compose build --no-cache`.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Shopify (Massive Build Pipelines)
Shopify runs thousands of builds daily. To minimize registry storage costs and network bandwidth, they mandate multi-stage builds and strict layer caching practices, keeping production image sizes under 150MB.

---

## STEP 8: PROJECT

Let's write a `docker-compose.yml` to orchestrate a Flask backend, PostgreSQL database, and Nginx reverse proxy:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: userdb
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: secretpassword
    volumes:
      - db-store:/var/lib/postgresql/data
    networks:
      - app-network

  api:
    build:
      context: ./api
      dockerfile: Dockerfile
    depends_on:
      - db
    networks:
      - app-network

  proxy:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - api
    networks:
      - app-network

volumes:
  db-store:

networks:
  app-network:
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a Dockerfile for a static website hosted on Nginx.
2. Build an image and inspect its layers using `docker history`.
3. Add a `.dockerignore` file to ignore `node_modules/` and `.git/`.
4. Configure an environment variable mapping inside `docker-compose.yml`.
5. Run `docker compose down` and verify that the associated volume is preserved.

### Debugging Tasks (5)
1. **Scenario**: Java container build fails with `mvn: command not found`. *Fix*: Ensure you compile within a Maven stage, then copy the output JAR to a JRE stage.
2. **Scenario**: Python app cannot write logs to `/var/log/app.log`. *Fix*: Ensure the folder permissions allow writing by the non-root user running the container.
3. **Scenario**: `docker compose up` fails with `version is unsupported`. *Fix*: Ensure your Docker Compose CLI tool matches the version declared at the top of the YAML file.
4. **Scenario**: Node app crashes with `Cannot find module 'express'`. *Fix*: Ensure `npm install` runs inside the container and copies `node_modules` correctly.
5. **Scenario**: Nginx container cannot find the upstream service name. *Fix*: Ensure both Nginx and the backend container are connected to the same bridge network in Compose.

---

## STEP 10: REVISION NOTES

### Dockerfile Instructions Cheat Sheet
- `FROM`: Set base image.
- `WORKDIR`: Set current working directory.
- `COPY`: Copy local files to container.
- `RUN`: Execute a build command.
- `EXPOSE`: Document exposed port.
- `ENV`: Set environment variables.
- `CMD`: Run default command (overridable).
- `ENTRYPOINT`: Run mandatory executable.

### Docker Compose Commands
- `docker compose up -d`: Build and start services in background.
- `docker compose down`: Stop and delete services.
- `docker compose logs -f <service>`: Tail service logs.
- `docker compose ps`: List managed services.
