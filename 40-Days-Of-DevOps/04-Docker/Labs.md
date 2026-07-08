# 🧪 Phase 4 Labs: Containerization & Compose Stacks

Hands-on exercises to build production-grade Dockerfiles, configure volumes, and deploy multi-container stacks using Docker Compose.

---

## 🛠️ Lab 1: Multi-Stage Build optimization for Node.js

### Goal
Convert a basic Node.js application Dockerfile into a secure, multi-stage version to reduce image size and hide development packages.

### Step-by-Step Instructions

1. **Review the Unoptimized Dockerfile**:
   A standard single-stage Dockerfile looks like this:
   ```dockerfile
   FROM node:18
   WORKDIR /app
   COPY . .
   RUN npm install
   EXPOSE 3000
   CMD ["npm", "start"]
   ```
   *This image will be large (~1GB) because it contains compilers, build packages, and development dependencies.*

2. **Write the Optimized Multi-Stage Dockerfile (`Dockerfile`)**:
   Create a new file named `Dockerfile`:
   ```dockerfile
   # Stage 1: Install dependencies and compile assets
   FROM node:18-alpine AS builder
   WORKDIR /usr/src/app
   COPY package*.json ./
   RUN npm ci
   COPY . .
   RUN npm run build # If there is a build step
   
   # Stage 2: Create the minimal execution environment
   FROM node:18-alpine
   WORKDIR /usr/src/app
   COPY package*.json ./
   # Install only production dependencies
   RUN npm ci --only=production
   # Copy compiled code from builder stage
   COPY --from=builder /usr/src/app/dist ./dist
   
   # Run application as non-root user
   USER node
   EXPOSE 3000
   ENV NODE_ENV=production
   CMD ["node", "dist/app.js"]
   ```

3. **Build the Image**:
   ```bash
   docker build -t node-app:optimized .
   ```

4. **Compare Image Sizes**:
   ```bash
   docker images | grep node-app
   ```
   *Observe the drastic reduction in size (from ~1GB to <150MB) and note the security improvement by omitting development toolsets.*

---

## 🛠️ Lab 2: Multi-Container Orchestration with Docker Compose

### Goal
Deploy a full-stack web application (Nginx frontend, Node.js API, MongoDB database) configured on a private virtual network.

### Docker Compose Configuration (`docker-compose.yml`)
Create a file named `docker-compose.yml` in your project folder:

```yaml
version: '3.8'

services:
  database:
    image: mongo:6.0-jammy
    container_name: app_database
    restart: unless-stopped
    ports:
      - "27017:27017"
    environment:
      MONGO_INITDB_ROOT_USERNAME: adminuser
      MONGO_INITDB_ROOT_PASSWORD: secretpassword
    volumes:
      - mongo_data:/data/db
    networks:
      - app_network

  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: app_api
    restart: unless-stopped
    depends_on:
      - database
    environment:
      DB_HOST: database
      DB_PORT: 27017
      DB_USER: adminuser
      DB_PASS: secretpassword
    networks:
      - app_network

  web_proxy:
    image: nginx:alpine
    container_name: app_proxy
    restart: unless-stopped
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - api
    networks:
      - app_network

volumes:
  mongo_data:
    driver: local

networks:
  app_network:
    driver: bridge
```

### Steps to Run and Verify the Stack

1. **Launch the Stack**:
   ```bash
   docker compose up -d
   ```

2. **Verify Container Health**:
   ```bash
   docker compose ps
   ```

3. **View Container Logging**:
   ```bash
   docker compose logs -f api
   ```

4. **Shutdown and Clean Volumes**:
   ```bash
   docker compose down -v
   ```

---

## 📝 Assignments

### Assignment 1: Docker Volume Mount Backup
- Run a PostgreSQL database container and persist its data folder in a named volume called `pg_data`. Write a bash command to spin up a temporary container, mount `pg_data`, and export a backup archive file `db_backup.tar.gz` to the host directory.

### Assignment 2: Docker Network Isolation
- Create two networks: `frontend_net` and `backend_net`. Configure a compose file where:
  - Nginx is only on `frontend_net`.
  - Node.js API is on *both* `frontend_net` and `backend_net`.
  - MongoDB database is only on `backend_net`.
- Test that Nginx cannot reach MongoDB directly. Document the compose file.
