# Project 03: Dockerized Multi-Container Application Using Docker
> **Tech Stack:** Docker • Docker Compose • Nginx • Node.js / Express • PostgreSQL • Linux

---

## 📄 Table of Contents
1. [🎈 10-Year-Old Explanation (Simple Concept & Analogy)](#1-10-year-old-explanation-simple-concept--analogy)
2. [💼 Deep Dive Analysis: What, Why & How](#2-deep-dive-analysis-what-why--how)
3. [🛠️ Step-by-Step Implementation Guide](#3-step-by-step-implementation-guide)
   - [Step 1: Frontend Containerization](#step-1-frontend-containerization)
   - [Step 2: Backend Containerization](#step-2-backend-containerization)
   - [Step 3: Database & Persistent Storage Setup](#step-3-database--persistent-storage-setup)
   - [Step 4: Nginx Reverse Proxy Setup](#step-4-nginx-reverse-proxy-setup)
   - [Step 5: Docker Compose Orchestration](#step-5-docker-compose-orchestration)
   - [Step 6: Running & Verifying the Application](#step-6-running--verifying-the-application)
4. [🎯 Interview Preparation & Resume Defense](#4-interview-preparation--resume-defense)

---

## 1. 🎈 10-Year-Old Explanation (Simple Concept & Analogy)

### The School Canteen / Restaurant Analogy 🍕🍟

Imagine you want to open a **Modern Fast-Food Restaurant**. To serve food quickly and cleanly, you hire 4 specialized workers:

1. **The Cashier / Front Desk (Frontend):** Talks to customers, shows them the menu, and takes their orders on a tablet screen.
2. **The Head Chef (Backend API):** Takes order tickets from the cashier, cooks the food, calculates totals, and applies logic.
3. **The Pantry / Storage Room (Database):** A secure locked room where all raw ingredients (data) are stored safely so they don't spoil even when the restaurant closes at night.
4. **The Security Guard / Doorman (Nginx Reverse Proxy):** Stands at the main restaurant door. If a customer wants to see the menu, he points them to the Cashier. If a customer has an order ticket, he points them directly to the Chef!

---

### What is Docker & Docker Compose in this analogy?

* **Without Docker (The Messy Way):**
  You bring all 4 workers into one messy room. They trip over each other's cables, share the same stove, use different secret recipes that clash with each other, and if one worker gets sick, the whole restaurant shuts down!

* **With Docker Containers (The Clean Box Way):**
  Each worker gets their own clean, portable, soundproof **Glass Box (Container)**! Inside their glass box, they have their exact tools (Node.js, Nginx, Postgres) ready to work.

* **With Docker Compose (The Manager Walkie-Talkie):**
  `docker-compose.yml` is the **Restaurant Manager**. With **one single command** (`docker compose up`), the Manager turns on all 4 glass boxes at the exact same time, connects private walkie-talkies (Container Networking) between them, and makes sure the pantry stays locked and safe (Persistent Volumes)!

---

## 2. 💼 Deep Dive Analysis: What, Why & How

### 1. WHAT is this Project?
This project is a multi-tier microservices application running inside isolated **Docker containers**, orchestrated seamlessly using **Docker Compose**. It features:
* **Frontend Web App:** User Interface served via static web server.
* **Backend REST API:** Node.js Express service handling business logic.
* **Database Service:** PostgreSQL relational database.
* **Reverse Proxy:** Nginx entry point routing traffic dynamically based on URL paths (`/` -> Frontend, `/api` -> Backend).
* **Networking & Storage:** Isolated Docker bridge network with Docker named volumes for data persistence.

---

### 2. WHY do we build a Multi-Container Docker App?

| Problem in Monolithic/Traditional Apps | Solution with Docker & Docker Compose |
| :--- | :--- |
| **"It works on my machine" bug:** Code runs on developer's laptop but fails on production server. | **Consistency:** Identical container environment across Dev, Staging, and Production. |
| **Dependency Conflicts:** Backend requires Node v18, but server has Node v14 installed. | **Isolation:** Each container packages its own runtime environment and dependencies. |
| **Manual Setup Overhead:** Installing Database, Node, and Nginx manually takes hours per server. | **Single-Command Startup:** `docker compose up -d` boots all services in seconds. |
| **Data Loss on Crash:** Server restart wipes out local app data. | **Persistent Storage:** Docker Named Volumes persist database files on host storage. |

---

### 3. HOW does it work? (Architecture & Request Flow)

```mermaid
graph TD
    User([User Web Browser]) -->|HTTP Port 80| Proxy[Nginx Reverse Proxy Container]
    
    subgraph Isolated Docker Network: app-network
        Proxy -->|Traffic to /| FE[Frontend Container - Port 80]
        Proxy -->|Traffic to /api| BE[Backend Container - Port 5000]
        BE -->|Database Queries| DB[(PostgreSQL Container - Port 5432)]
    end

    DB <-->|Persist Data| Vol[(Docker Named Volume: db_data)]
```

#### Request Execution Flow:
1. User requests `http://localhost/` -> Hits **Nginx Reverse Proxy** container on Port 80.
2. Nginx routes `/` requests to the **Frontend** container.
3. User clicks "Submit Form" -> Browser calls `http://localhost/api/users`.
4. Nginx routes `/api` requests internally to the **Backend (Node.js)** container on Port 5000.
5. Backend connects internally over the Docker virtual network (`app-network`) to **PostgreSQL** on Port 5432.
6. Database reads/writes data to the persistent **Docker Named Volume** (`db_data`).

---

## 3. 🛠️ Step-by-Step Implementation Guide

### Directory Tree Structure
```text
docker-multi-container-project3/
├── docker-compose.yml
├── nginx/
│   └── default.conf
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── Dockerfile
└── backend/
    ├── server.js
    ├── package.json
    └── Dockerfile
```

---

### Step 1: Frontend Containerization

#### `frontend/index.html`
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Multi-Container Docker App</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>🐳 Multi-Container App</h1>
        <p>Frontend (Nginx) &rarr; Backend (Node.js) &rarr; Database (PostgreSQL)</p>
        <button id="fetchBtn">Fetch Data from Backend API</button>
        <div id="result"></div>
    </div>
    <script>
        document.getElementById('fetchBtn').addEventListener('click', async () => {
            try {
                const res = await fetch('/api/health');
                const data = await res.json();
                document.getElementById('result').innerText = JSON.stringify(data, null, 2);
            } catch (err) {
                document.getElementById('result').innerText = "Error connecting to API!";
            }
        });
    </script>
</body>
</html>
```

#### `frontend/Dockerfile`
```dockerfile
# Multi-stage or direct Nginx image to serve static files
FROM nginx:alpine
COPY index.html /usr/share/nginx/html/index.html
COPY style.css /usr/share/nginx/html/style.css
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

### Step 2: Backend Containerization

#### `backend/package.json`
```json
{
  "name": "docker-backend-api",
  "version": "1.0.0",
  "main": "server.js",
  "dependencies": {
    "express": "^4.18.2",
    "pg": "^8.11.3"
  }
}
```

#### `backend/server.js`
```javascript
const express = require('express');
const { Pool } = require('pg');

const app = express();
const PORT = process.env.PORT || 5000;

// PostgreSQL Connection Pool using environment variables
const pool = new Pool({
  host: process.env.DB_HOST || 'db',
  user: process.env.DB_USER || 'postgres',
  password: process.env.DB_PASSWORD || 'secret123',
  database: process.env.DB_NAME || 'appdb',
  port: 5432,
});

app.get('/api/health', async (req, res) => {
  try {
    const dbRes = await pool.query('SELECT NOW()');
    res.json({
      status: 'UP',
      message: 'Connected to Backend & PostgreSQL Database!',
      timestamp: dbRes.rows[0].now
    });
  } catch (err) {
    res.status(500).json({ status: 'ERROR', error: err.message });
  }
});

app.listen(PORT, () => {
  console.log(`Backend API running on port ${PORT}`);
});
```

#### `backend/Dockerfile`
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 5000
CMD ["node", "server.js"]
```

---

### Step 3: Nginx Reverse Proxy Configuration

#### `nginx/default.conf`
```nginx
server {
    listen 80;

    # Route root traffic to Frontend container
    location / {
        proxy_pass http://frontend:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Route /api traffic to Backend container
    location /api {
        proxy_pass http://backend:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

### Step 4: Docker Compose Orchestration

#### `docker-compose.yml`
```yaml
version: '3.8'

services:
  # 1. Reverse Proxy (Nginx)
  proxy:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      - frontend
      - backend
    networks:
      - app-net

  # 2. Frontend Web Server
  frontend:
    build:
      context: ./frontend
    networks:
      - app-net

  # 3. Backend API
  backend:
    build:
      context: ./backend
    environment:
      - DB_HOST=db
      - DB_USER=postgres
      - DB_PASSWORD=secret123
      - DB_NAME=appdb
    depends_on:
      db:
        condition: service_healthy
    networks:
      - app-net

  # 4. PostgreSQL Database
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: secret123
      POSTGRES_DB: appdb
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - app-net

# Persistent Storage Volume
volumes:
  db_data:

# Custom Isolated Bridge Network
networks:
  app-net:
    driver: bridge
```

---

### Step 5: Execution Commands

```bash
# 1. Build & start all containers in detached background mode
docker compose up --build -d

# 2. Check running container status
docker compose ps

# 3. View live logs from all containers
docker compose logs -f

# 4. Stop and remove containers and network (keep data volume safe)
docker compose down

# 5. Remove containers AND delete volume data (clean wipe)
docker compose down -v
```

---

## 4. 🎯 Interview Preparation & Resume Defense

### STAR Method Explanation

* **Situation:** The application was difficult to deploy consistently due to environment discrepancies across development, staging, and production servers.
* **Task:** Containerize the full-stack microservices architecture (Frontend, Backend API, Database, and Nginx Proxy) to create isolated, portable, and easily deployable services.
* **Action:** Created optimized Dockerfiles for each tier, configured Nginx as a reverse proxy for request routing, established Docker bridge networking for secure inter-container communication, and attached Docker Named Volumes for database persistence.
* **Result:** Achieved 100% environment consistency, reduced onboarding setup time from hours to a single `docker compose up` command, and improved application scalability.

---

### Key Interview Technical Q&A

1. **How do containers communicate with each other in Docker Compose?**
   * **Answer:** Docker Compose automatically creates a shared user-defined bridge network. Services can communicate with each other using their service names defined in `docker-compose.yml` (e.g. `backend:5000` or `db:5432`) as hostnames via built-in Docker DNS resolution.

2. **How do you ensure Database data is not lost when a container is restarted or recreated?**
   * **Answer:** By using **Docker Named Volumes** mapped to `/var/lib/postgresql/data`. Volumes exist independently of the container lifecycle, ensuring database records persist even if the DB container is destroyed or upgraded.

3. **Why use Nginx as a Reverse Proxy in front of Frontend and Backend containers?**
   * **Answer:** Nginx acts as a single point of entry (Port 80), preventing CORS (Cross-Origin Resource Sharing) issues by routing `/api` traffic internally to the backend, while providing security, SSL termination capability, and load balancing.
