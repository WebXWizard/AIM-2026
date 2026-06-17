# 🚀 Project 2: Dockerized MERN Application

## Overview
This project dockerizes a complete 3-tier MERN (MongoDB, Express, React, Node.js) application stack. It orchestrates the React frontend, Node/Express API backend, and MongoDB database using Docker Compose, placing an Nginx reverse proxy in front of the application to route traffic on port 80.

---

## Folder Layout
Ensure your MERN source code folders are mapped alongside this directory:
```
Project_2_Dockerized_MERN/
├── docker-compose.yml       # Docker Compose service definition
├── nginx.conf               # Nginx reverse proxy configuration
├── README.md                # Project documentation
├── frontend/                # React application folder containing Dockerfile
└── backend/                 # Node.js API application folder containing Dockerfile
```

---

## Configuration

### Nginx Routing (nginx.conf)
The [nginx.conf](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_2_Dockerized_MERN/nginx.conf) file maps external web traffic (port 80):
* Requests to `/` route internally to the `frontend` container (port 3000).
* Requests to `/api/` route internally to the `backend` container (port 5000).

---

## Execution Guide

### Start the application stack
```bash
docker-compose up -d --build
```

### Inspect service status
```bash
docker-compose ps
```

### Stream container logs
```bash
docker-compose logs -f
```

### Stop and cleanup
```bash
docker-compose down -v
```
