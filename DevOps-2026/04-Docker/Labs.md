# 🧪 Chapter 4 Labs: Containerization & Stack Orchestration

Hands-on exercises to build optimized Dockerfiles, configure persistent volumes, and orchestrate multi-container services.

---

## 🛠️ Lab 1: Multi-Stage Build optimization for Node.js Applications

### Goal
Optimize a Node.js application image size by separating compilation from execution, dropping development tooling.

---

### Step-by-Step Instructions

#### Step 1: Create a simple Node.js project
1. Initialize directory:
   ```bash
   mkdir -p /tmp/node-stage-lab
   cd /tmp/node-stage-lab
   ```
2. Create `package.json`:
   ```json
   {
     "name": "node-app",
     "version": "1.0.0",
     "main": "app.js",
     "dependencies": {
       "express": "^4.18.2"
     },
     "devDependencies": {
       "nodemon": "^2.0.22"
     },
     "scripts": {
       "start": "node app.js"
     }
   }
   ```
3. Create `app.js`:
   ```javascript
   const express = require('express');
   const app = express();
   app.get('/', (req, res) => res.send('Hello from Optimized Node Container!'));
   app.listen(3000, () => console.log('Listening on port 3000'));
   ```

#### Step 2: Write the Multi-Stage Dockerfile
Create a file named `Dockerfile`:
```dockerfile
# Stage 1: Dependency builder
FROM node:18-alpine AS dependency-builder
WORKDIR /usr/src/app
COPY package*.json ./
RUN npm ci

# Stage 2: Runtime image
FROM node:18-alpine
WORKDIR /usr/src/app
COPY package*.json ./
# Install only production dependencies
RUN npm ci --only=production
# Copy node_modules and app files
COPY --from=dependency-builder /usr/src/app/node_modules ./node_modules
COPY . .

# Run as non-root user
USER node
EXPOSE 3000
ENV NODE_ENV=production
CMD ["node", "app.js"]
```

#### Step 3: Build and verify size
1. Build the image:
   ```bash
   docker build -t node-app:optimized .
   ```
2. Check the size:
   ```bash
   docker images | grep node-app
   ```
   *Observe that the final image size is minimal (~180MB) and contains no devDependencies.*

---

## 🛠️ Lab 2: Multi-Container Networking with Docker Compose

### Goal
Deploy a web stack (Nginx proxy, Node.js API, MongoDB database) communicating on a private custom network.

---

### Step-by-Step Instructions

#### Step 1: Create the directory layout
```bash
mkdir -p /tmp/compose-lab/nginx
cd /tmp/compose-lab
```

#### Step 2: Configure the Nginx proxy
Create `nginx/nginx.conf`:
```nginx
events { worker_connections 1024; }
http {
    server {
        listen 80;
        location / {
            proxy_pass http://api:3000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```

#### Step 3: Create the Docker Compose YAML file
Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  database:
    image: mongo:6.0
    container_name: compose_db
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: secretpassword
    volumes:
      - db_data:/data/db
    networks:
      - secure_net

  api:
    image: node:18-alpine
    container_name: compose_api
    command: sh -c "npm install express mongodb && node -e \"
      const express = require('express');
      const { MongoClient } = require('mongodb');
      const app = express();
      const url = 'mongodb://admin:secretpassword@database:27017';
      app.get('/', async (req, res) => {
        const client = new MongoClient(url);
        await client.connect();
        res.send('API successfully connected to MongoDB!');
        await client.close();
      });
      app.listen(3000);\" "
    depends_on:
      - database
    networks:
      - secure_net

  proxy:
    image: nginx:alpine
    container_name: compose_proxy
    ports:
      - "8080:80"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - api
    networks:
      - secure_net

volumes:
  db_data:

networks:
  secure_net:
    driver: bridge
```

#### Step 4: Boot and verify the stack
1. Start the stack:
   ```bash
   docker compose up -d
   ```
2. Verify all services are running:
   ```bash
   docker compose ps
   ```
3. Test connectivity:
   ```bash
   curl http://localhost:8080
   # Should print: API successfully connected to MongoDB!
   ```
4. Stop and delete volumes:
   ```bash
   docker compose down -v
   ```
