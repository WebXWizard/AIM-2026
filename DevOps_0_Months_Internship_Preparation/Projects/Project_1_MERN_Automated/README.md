# 🚀 Project 1: Automated MERN Deployment

## Architecture Overview
This project simulates deploying a 3-tier MERN (MongoDB, Express, React, Node.js) application onto an AWS EC2 instance. Jenkins orchestrates the CI/CD pipeline, building Docker containers for the services, pushing images to Docker Hub, and deploying them on EC2 behind an Nginx reverse proxy server.

```
                  +---------------------------+
                  |       GitHub Push         |
                  +-------------+-------------+
                                |
                                v Webhook
                  +-------------+-------------+
                  |          Jenkins          |
                  +-------------+-------------+
                                |
                                v Builds & Pushes
                  +-------------+-------------+
                  |         Docker Hub        |
                  +-------------+-------------+
                                |
                                v Pulls & Runs
                  +-------------+-------------+
                  |          AWS EC2          |
                  |  +---------------------+  |
                  |  |    Nginx Proxy      |  |
                  |  +----------+----------+  |
                  |             |             |
                  |             v             |
                  |  +----------+----------+  |
                  |  |  React Frontend     |  |
                  |  +----------+----------+  |
                  |             |             |
                  |             v             |
                  |  +----------+----------+  |
                  |  |  Node.js API        |  |
                  |  +----------+----------+  |
                  |             |             |
                  |             v             |
                  |  +----------+----------+  |
                  |  |  MongoDB Database   |  |
                  |  +---------------------+  |
                  +---------------------------+
```

---

## Pre-requisites
1. **AWS EC2 Instance**: Running Ubuntu 22.04 LTS.
2. **Tools Installed on Host**: Docker, Docker Compose, Jenkins, Nginx.
3. **Docker Hub Account**: Credentials configured inside Jenkins credentials manager.

---

## Step-by-Step Configuration

### Step 1: Clone and Set Up Jenkins Credentials
1. Under **Manage Jenkins > Credentials**, add:
   * `docker-hub-creds` (Username and Password credentials).
   * `ec2-ssh-key` (SSH private key `.pem` file to connect to EC2).

### Step 2: Nginx Reverse Proxy Setup
Deploy Nginx configurations to redirect user traffic from port 80 to the React application port (running at localhost:3000) and API endpoints to the Express port (running at localhost:5000).
1. Copy [nginx.conf](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_1_MERN_Automated/nginx.conf) to `/etc/nginx/sites-available/mern` on the EC2 host.
2. Link configuration and restart:
   ```bash
   sudo ln -s /etc/nginx/sites-available/mern /etc/nginx/sites-enabled/
   sudo systemctl restart nginx
   ```

### Step 3: Run the Jenkins Pipeline
1. Create a **Pipeline** job in Jenkins.
2. Set script source to "Pipeline script from SCM" pointing to your repository, running the [Jenkinsfile](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_1_MERN_Automated/Jenkinsfile).
