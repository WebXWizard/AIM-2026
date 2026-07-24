# 🐳 Project 03: Dockerized Multi-Container Application Using Docker

Welcome to **Project No. 03**! This project demonstrates how to containerize and orchestrate a multi-container full-stack application using **Docker**, **Docker Compose**, **Nginx**, **Node.js**, and **PostgreSQL**.

---

## 📂 Project Architecture & Components

```text
docker-multi-container-project3/
├── docker-compose.yml     # Orchestrates all 4 containers, network, and storage volumes
├── nginx/
│   └── default.conf      # Reverse Proxy configuration (routes / to frontend, /api to backend)
├── frontend/
│   ├── index.html        # Modern Glassmorphic Web UI
│   ├── style.css         # Styling for UI
│   └── Dockerfile        # Frontend Nginx Docker container
└── backend/
    ├── server.js         # Node.js Express API querying PostgreSQL
    ├── package.json      # Dependencies
    └── Dockerfile        # Backend Node.js Docker container
```

---

## ⚡ How to Run This Project Step-by-Step

### Prerequisites
Make sure **Docker Desktop** is installed and running on your Windows machine.

---

### Step 1: Open Terminal in Project Folder
```bash
cd c:/Users/hp/Desktop/AIM-2026/docker-multi-container-project3
```

### Step 2: Build & Boot All Containers
Run the following command to build images and launch all 4 containers in background mode:
```bash
docker compose up --build -d
```

### Step 3: Verify Running Containers
Check that all 4 containers (`app_proxy`, `app_frontend`, `app_backend`, `app_db`) are running:
```bash
docker compose ps
```

### Step 4: Test in your Browser!
Open your web browser and navigate to:
👉 **`http://localhost`**

Click the button: **"⚡ Test Connection to Database"** to see your Frontend talk to Backend API, and Backend talk to PostgreSQL Database live!

---

### Step 5: Stop and Clean Up
To stop all running containers:
```bash
docker compose down
```

To stop containers **and delete database storage**:
```bash
docker compose down -v
```
